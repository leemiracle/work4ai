<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 7 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/extension/llm/aiSdkClient.ts](packages/extension/llm/aiSdkClient.ts)
- [packages/extension/llm/boundFetch.ts](packages/extension/llm/boundFetch.ts)
- [packages/extension/llm/gatewayClient.ts](packages/extension/llm/gatewayClient.ts)
- [packages/extension/tests/ai-sdk-client.test.ts](packages/extension/tests/ai-sdk-client.test.ts)
- [packages/extension/tests/gateway-client.test.ts](packages/extension/tests/gateway-client.test.ts)
- [packages/extension/tests/model-resolution.test.ts](packages/extension/tests/model-resolution.test.ts)

</details>



This page describes Stagehand's LLM (Large Language Model) integration layer, which serves as the core intelligence engine for translating natural language instructions into structured browser operations across `act()`, `extract()`, and `observe()` primitives. 

**Scope:**  
This parent page provides a high-level architectural overview of the LLM integration subsystem in Stagehand v4, covering the `LLMProvider` abstraction, direct provider connections via the Vercel AI SDK, and managed routing through the Browserbase Model Gateway. For granular technical details, API usage, and configuration parameters, please consult the child pages linked below.

---

## Overview

Stagehand provides a modular LLM integration layer that abstracts model interactions behind `LLMProvider` and `AISdkClient` [packages/extension/llm/aiSdkClient.ts:132-174](). This allows developers to either connect directly to upstream model providers using explicit API keys or leverage the Browserbase Model Gateway for centralized credentials and automatic model routing.

- **Unified Client Abstraction:** All language model generation calls flow through standard parameter schemas (`LLMGenerateParams`) and result handlers handled by `AISdkClient` and helper utilities in `aiSdkClient.ts` [packages/extension/llm/aiSdkClient.ts:132-198]().
- **Browserbase Model Gateway:** When initialized with a Browserbase session and API key, Stagehand can route requests through `buildGatewayContext()` and `createGatewayLanguageModel()` to the managed gateway endpoint (`/llm`) [packages/extension/llm/gatewayClient.ts:13-65](). Setting the model name to `"auto"` triggers automatic model selection [packages/extension/tests/gateway-client.test.ts:89-100]().
- **Multi-Provider Support:** Stagehand natively supports OpenAI, Anthropic, Google, Groq, and Cerebras through the underlying Vercel AI SDK wrappers, handling special provider requirements such as browser-origin headers (`anthropic-dangerous-direct-browser-access`) automatically [packages/extension/llm/aiSdkClient.ts:1-174]().

---

## Architecture

The following diagram illustrates how natural language prompts and structured schemas flow from the Natural Language Space into the LLM integration code entities (`AISdkClient`, `createGatewayLanguageModel`) and outward to providers or the Browserbase Model Gateway.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["Natural Language Prompt / Instruction"]
        Zod_Schema["Zod Schema / Structured Extraction"]
    end

    subgraph "CodeEntitySpace: LLM Integration"
        AI_SDK_Client["createAiSdkLanguageModel (packages/extension/llm/aiSdkClient.ts)"]
        Gateway_Client["createGatewayLanguageModel (packages/extension/llm/gatewayClient.ts)"]
    end

    subgraph "ModelProviders"
        Browserbase_Gateway["Browserbase Model Gateway Endpoint"]
        Upstream_Providers["Upstream Providers (OpenAI, Anthropic, Google, Groq, Cerebras)"]
    end

    NL_Prompt --> AI_SDK_Client
    NL_Prompt --> Gateway_Client
    Zod_Schema --> AI_SDK_Client
    Gateway_Client --> Browserbase_Gateway
    AI_SDK_Client --> Upstream_Providers
```

Sources: [packages/extension/llm/aiSdkClient.ts:132-174](), [packages/extension/llm/gatewayClient.ts:13-65]()

### LLM Request and Transport Flow

LLM requests are processed through parameter validation, bound fetch interception (`boundFetch`), and execution via `generateWithAiSdk` or gateway routing wrappers.

```mermaid
graph LR
    subgraph "LLMPipeline"
        Input_Params["LLMGenerateParams (packages/extension/llm/aiSdkClient.ts)"]
        Bound_Fetch["boundFetch (packages/extension/llm/boundFetch.ts)"]
        AI_SDK_Gen["generateWithAiSdk (ai)"]
        Gateway_Route["fetchWithoutModel (packages/extension/llm/gatewayClient.ts)"]
    end

    Input_Params --> Bound_Fetch
    Bound_Fetch --> AI_SDK_Gen
    AI_SDK_Gen --> Gateway_Route
```

Sources: [packages/extension/llm/aiSdkClient.ts:177-198](), [packages/extension/llm/boundFetch.ts:1-6](), [packages/extension/llm/gatewayClient.ts:25-44]()

---

## Child Pages

For detailed information on specific sub-topics, refer to the following child pages:

- <a id="7.1"></a>**Model Gateway and Automatic Selection** — Covers Browserbase Model Gateway automatic model selection, credential context building via `buildGatewayContext()`, and `"auto"` routing behavior.
- <a id="7.2"></a>**Supported Providers and Models** — Details supported providers and models, provider/model-name string formatting rules, API key requirements, and `AISdkClient` usage.
- <a id="7.3"></a>**Model Configuration and Selection** — Explains model config validation (`ModelConfigSchema`), key management, `baseURL` overrides, per-operation overrides, and custom LLM clients.

---

Sources:
[packages/extension/tests/gateway-client.test.ts:1-198](),
[packages/extension/llm/aiSdkClient.ts:1-198](),
[packages/extension/tests/model-resolution.test.ts:1-188](),
[packages/extension/llm/boundFetch.ts:1-6](),
[packages/extension/llm/gatewayClient.ts:1-65]()

---

