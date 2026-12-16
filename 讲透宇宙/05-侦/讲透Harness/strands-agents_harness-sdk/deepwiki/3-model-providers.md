<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 3 Model Providers · fetched 2026-11-13 -->

# Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/models/anthropic.py](strands-py/src/strands/models/anthropic.py)
- [strands-py/src/strands/models/bedrock.py](strands-py/src/strands/models/bedrock.py)
- [strands-py/src/strands/models/model.py](strands-py/src/strands/models/model.py)
- [strands-py/tests/strands/models/test_anthropic.py](strands-py/tests/strands/models/test_anthropic.py)
- [strands-py/tests/strands/models/test_bedrock.py](strands-py/tests/strands/models/test_bedrock.py)
- [strands-py/tests/strands/models/test_model.py](strands-py/tests/strands/models/test_model.py)
- [strands-py/tests_integ/models/test_model_bedrock.py](strands-py/tests_integ/models/test_model_bedrock.py)
- [strands-ts/src/models/__tests__/anthropic.test.ts](strands-ts/src/models/__tests__/anthropic.test.ts)
- [strands-ts/src/models/__tests__/bedrock.test.ts](strands-ts/src/models/__tests__/bedrock.test.ts)
- [strands-ts/src/models/__tests__/google.test.ts](strands-ts/src/models/__tests__/google.test.ts)
- [strands-ts/src/models/__tests__/model.test.ts](strands-ts/src/models/__tests__/model.test.ts)
- [strands-ts/src/models/anthropic.ts](strands-ts/src/models/anthropic.ts)
- [strands-ts/src/models/bedrock.ts](strands-ts/src/models/bedrock.ts)
- [strands-ts/src/models/google/model.ts](strands-ts/src/models/google/model.ts)
- [strands-ts/src/models/google/types.ts](strands-ts/src/models/google/types.ts)
- [strands-ts/src/models/model.ts](strands-ts/src/models/model.ts)

</details>



The Strands SDK provides a unified multi-provider model abstraction across both SDKs (`strands-py` and `strands-ts`), enabling seamless interaction with Large Language Models (LLMs) from providers including AWS Bedrock, Anthropic, OpenAI, Google, and others [strands-ts/src/models/model.ts:178-203](), [strands-py/src/strands/models/model.py:1-12](). This parent page gives an overview of the base `Model` abstraction, configuration handling, prompt caching, and error normalization, while linking out to provider-specific and routing child pages.

For deeper technical details on TypeScript providers, see [TypeScript Model Providers](#3.1).
For Python providers, see [Python Model Providers](#3.2).
For model routing strategies, fallbacks, and retry behaviors, see [Model Routing & Retry Strategies](#3.3).

---

## The Base Model Abstraction

The foundation of provider integration is the abstract `Model` class (TypeScript) [strands-ts/src/models/model.ts:178-203]() or base `Model` class (Python) [strands-py/src/strands/models/model.py:1-12](). These classes establish a consistent contract for streaming responses, token counting, configuration updates, and request formatting.

### Model Abstraction Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP_Prompt["User Request & Instructions"]
        NLP_Stream["Incremental Text Tokens"]
        NLP_Count["Token Budget & Limits"]
    end

    subgraph "Code Entity Space"
        M["Model Class [strands-ts/src/models/model.ts:178-203]"]
        BMC["BaseModelConfig [strands-ts/src/models/model.ts:178-192]"]
        SE["StreamEvent [strands-py/src/strands/types/streaming.py:16-16]"]
        TC["countTokens() [strands-ts/src/models/model.ts:253-253]"]
    end

    NLP_Prompt --> BMC
    BMC --> M
    M -->|"stream()"| SE
    SE --> NLP_Stream
    TC --> NLP_Count
```

Sources: [strands-ts/src/models/model.ts:178-203](), [strands-ts/src/models/model.ts:253-253](), [strands-py/src/strands/types/streaming.py:16-16]()

---

## Configuration & Prompt Caching

Model behavior is controlled through provider-specific configuration schemas extending `BaseModelConfig` [strands-ts/src/models/model.ts:178-192](), [strands-py/src/strands/models/model.py:124-133](). Across supported providers, caching is managed via a unified `CacheConfig` structure that handles prompt checkpoints, TTL durations, and cache keys [strands-ts/src/models/model.ts:73-129](), [strands-py/src/strands/models/model.py:136-171]().

### Configuration and Caching Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Prompt["System Prompt & Tool Definitions"]
        NL_Cache["Cached Prompt Prefix"]
    end

    subgraph "Code Entity Space"
        CCfg["CacheConfig [strands-ts/src/models/model.ts:73-129]"]
        BModel["BedrockModel [strands-py/src/strands/models/bedrock.py:144-155]"]
        AModel["AnthropicModel [strands-ts/src/models/anthropic.ts:142-150]"]
    end

    NL_Prompt --> CCfg
    CCfg --> BModel
    CCfg --> AModel
    BModel --> NL_Cache
    AModel --> NL_Cache
```

Sources: [strands-ts/src/models/model.ts:73-129](), [strands-py/src/strands/models/model.py:136-171](), [strands-py/src/strands/models/bedrock.py:144-155](), [strands-ts/src/models/anthropic.ts:142-150]()

---

## Child Pages & Further Reading

- **[TypeScript Model Providers](#3.1)**: Detailed coverage of `BedrockModel`, `AnthropicModel`, OpenAI adapters, `GoogleModel`, Vercel AI SDK integration, and error mapping [strands-ts/src/models/bedrock.ts:1](), [strands-ts/src/models/anthropic.ts:1]().
- **[Python Model Providers](#3.2)**: Comprehensive overview of Python providers including Bedrock, Anthropic, Gemini, Ollama, LiteLLM, and validation/defaults utilities [strands-py/src/strands/models/bedrock.py:1](), [strands-py/src/strands/models/anthropic.py:1]().
- **[Model Routing & Retry Strategies](#3.3)**: Details on classifier-based routing, fallback chains, retry backoff behaviors, and handling throttling or context window overflow exceptions [strands-py/src/strands/types/exceptions.py:30-33]().

---

