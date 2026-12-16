<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 7 LLM Integration · fetched 2026-11-13 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



This document describes Dexter's multi-provider LLM integration system, which provides a unified abstraction layer over multiple language model providers including OpenAI, Anthropic, Google, xAI (Grok), Moonshot, DeepSeek, OpenRouter, and Ollama. The system enables seamless switching between providers, intelligent model selection, and cost optimization through fast model variants.

For detailed information about specific aspects:
- Multi-provider support and provider-specific configurations: see [Multi-Provider Support](#7.1)
- Model selection, fast models, and configuration: see [Model Configuration](#7.2)
- API key management and validation: see [API Key Management](#7.3)

## System Architecture

The LLM integration layer consists of a central provider registry in `src/providers.ts`, a factory system in `src/model/llm.ts` that instantiates provider-specific chat models using prefix-based matching, and a unified interface that handles prompts, tools, and structured outputs.

**Architecture Diagram: LLM Integration Components**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        ["Agent (src/agent/index.ts)"]
        ["Evaluator (src/evals/run.ts)"]
    end
    
    subgraph "AbstractionLayer [src/model/llm.ts]"
        ["getChatModel() Factory"]
        ["getFastModel() Optimization"]
        ["withRetry() Helper"]
    end
    
    subgraph "MODEL_FACTORIES"
        ["ChatAnthropic"]
        ["ChatGoogleGenerativeAI"]
        ["ChatOpenAI (xai, moonshot, deepseek)"]
        ["ChatOpenAI (openrouter)"]
        ["ChatOllama"]
        ["DEFAULT_FACTORY (openai)"]
    end
    
    subgraph "ConfigurationSystem"
        ["src/utils/env.ts API Management"]
        ["src/providers.ts ProviderDef Registry"]
        [".env file"]
    end
    
    ["Agent (src/agent/index.ts)"] --> ["getChatModel() Factory"]
    ["Evaluator (src/evals/run.ts)"] --> ["getChatModel() Factory"]
    
    ["getChatModel() Factory"] --> ["ChatAnthropic"]
    ["getChatModel() Factory"] --> ["ChatGoogleGenerativeAI"]
    ["getChatModel() Factory"] --> ["ChatOpenAI (xai, moonshot, deepseek)"]
    ["getChatModel() Factory"] --> ["ChatOpenAI (openrouter)"]
    ["getChatModel() Factory"] --> ["ChatOllama"]
    ["getChatModel() Factory"] --> ["DEFAULT_FACTORY (openai)"]
    
    ["src/providers.ts ProviderDef Registry"] --> ["getChatModel() Factory"]
    ["src/utils/env.ts API Management"] --> [".env file"]
    [".env file"] --> ["getChatModel() Factory"]
```

Sources: [src/model/llm.ts:68-152](), [src/providers.ts:1-91](), [src/utils/env.ts:1-47]()

## Provider Detection and Model Instantiation

The system uses a canonical registry in `src/providers.ts` to define provider metadata, including model prefixes used for routing. The `getChatModel` factory function uses `resolveProvider` to determine the correct factory based on the model name prefix [src/model/llm.ts:153-161]().

**Model Name Resolution Flow**

```mermaid
flowchart TD
    ["getChatModel(modelName)"] --> ["resolveProvider(modelName)"]
    ["resolveProvider(modelName)"] --> ["Match modelPrefix in PROVIDERS"]
    
    ["Match modelPrefix in PROVIDERS"] -- "claude-" --> ["anthropic"]
    ["Match modelPrefix in PROVIDERS"] -- "gemini-" --> ["google"]
    ["Match modelPrefix in PROVIDERS"] -- "grok-" --> ["xai"]
    ["Match modelPrefix in PROVIDERS"] -- "ollama:" --> ["ollama"]
    ["Match modelPrefix in PROVIDERS"] -- "No Match" --> ["openai (default)"]
    
    ["anthropic"] --> ["getApiKey('ANTHROPIC_API_KEY')"]
    ["google"] --> ["getApiKey('GOOGLE_API_KEY')"]
    ["openai (default)"] --> ["getApiKey('OPENAI_API_KEY')"]
    
    ["getApiKey(...)"] --> ["process.env Check"]
    ["process.env Check"] --> ["Instantiate LangChain Chat Model"]
```

Sources: [src/providers.ts:21-91](), [src/providers.ts:99-104](), [src/model/llm.ts:153-161]()

### Provider Registry

The `PROVIDERS` array in `src/providers.ts` is the single source of truth for all supported LLM backends [src/providers.ts:21-91]().

| Provider ID | Display Name | Model Prefix | API Key Env Var | Fast Model |
|-------------|--------------|--------------|-----------------|------------|
| `openai` | OpenAI | (empty) | `OPENAI_API_KEY` | `gpt-5.4-mini` |
| `anthropic` | Anthropic | `claude-` | `ANTHROPIC_API_KEY` | `claude-haiku-4-5` |
| `google` | Google | `gemini-` | `GOOGLE_API_KEY` | `gemini-3-flash-preview` |
| `xai` | xAI | `grok-` | `XAI_API_KEY` | `grok-4-1-fast-reasoning` |
| `deepseek` | DeepSeek | `deepseek-` | `DEEPSEEK_API_KEY` | `deepseek-v4-flash` |
| `ollama` | Ollama | `ollama:` | None | None |

Sources: [src/providers.ts:21-91]()

## Unified Call Capabilities

While Dexter uses LangChain primitives, it adds several layers of robustness and optimization:

- **Retry Logic**: The `withRetry` helper implements exponential backoff for transient API errors, filtering out non-retryable errors via `isNonRetryableError` [src/model/llm.ts:30-50]().
- **Anthropic Caching**: The system is designed to handle `cache_control` on system prompts for Anthropic models, significantly reducing input token costs for iterative agent loops [src/model/llm.ts:204-220]().
- **Thinking Models**: Specialized support for DeepSeek's "thinking" mode (`deepseek-v4-pro` and `deepseek-v4-flash`), which enables `reasoning_effort: 'high'` and extra body parameters [src/model/llm.ts:108-127]().
- **Token Tracking**: The `extractUsage` utility normalizes token usage metadata from different provider formats into a unified `TokenUsage` interface [src/model/llm.ts:176-202]().

Sources: [src/model/llm.ts:30-220]()

## Fast Model Optimization

Dexter optimizes performance and cost by using "fast models" for lightweight tasks. The `getFastModel` function retrieves the optimized variant for a given provider defined in the registry [src/model/llm.ts:25-27]().

| Provider | Fast Model Variant | Context Window |
|----------|--------------------|----------------|
| OpenAI | `gpt-5.4-mini` | 1,047,576 |
| Anthropic| `claude-haiku-4-5` | 200,000 |
| Google | `gemini-3-flash-preview` | 1,000,000 |
| xAI | `grok-4-1-fast-reasoning` | 131,072 |

Sources: [src/providers.ts:21-91](), [src/model/llm.ts:25-27]()

## API Key Management

Dexter manages API keys through the `.env` file and `process.env`. The system includes utilities to check for key existence and save keys entered via the UI.

- **Validation**: `checkApiKeyExistsForProvider` verifies if a key is present in the environment or `.env` file and is not a placeholder [src/utils/env.ts:16-47]().
- **Persistence**: `saveApiKeyForProvider` updates the `.env` file with new credentials and reloads the environment [src/utils/env.ts:49-101]().
- **Mapping**: `getApiKeyNameForProvider` retrieves the correct env var name (e.g., `ANTHROPIC_API_KEY`) for a given provider ID [src/utils/env.ts:8-10]().

Sources: [src/utils/env.ts:1-101]()

---

