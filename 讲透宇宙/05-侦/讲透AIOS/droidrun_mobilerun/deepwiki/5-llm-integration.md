<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 5 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/pyproject.toml](compat/pyproject.toml)
- [mobilerun/agent/usage.py](mobilerun/agent/usage.py)
- [mobilerun/agent/utils/llm_picker.py](mobilerun/agent/utils/llm_picker.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The `mobilerun` framework provides a unified interface for interacting with various Large Language Model (LLM) providers. It leverages `llama-index` as the underlying integration layer while providing specialized factory methods, OAuth authentication flows, and token usage tracking tailored for mobile automation tasks.

## LLM Provider Support

`mobilerun` supports a wide array of LLM providers through a centralized factory pattern. This allows the system to switch between providers like OpenAI, Anthropic, and Google Gemini with minimal configuration changes.

The system supports both standard API-key-based providers and modern OAuth-based enterprise integrations. Legacy shims are included to route providers like DeepSeek and MiniMax through the `OpenAILike` interface with pre-configured endpoints.

### Supported Providers and Mapping

| Provider Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAIResponses` | [mobilerun/agent/utils/llm_picker.py:70-71]() |
| **Anthropic** | `Anthropic` | [mobilerun/agent/utils/llm_picker.py:84-86]() |
| **Google Gemini** | `GoogleGenAI` | [mobilerun/agent/utils/llm_picker.py:78-80]() |
| **Ollama** | `Ollama` | [mobilerun/agent/utils/llm_picker.py:81-83]() |
| **OpenAI-Like** | `OpenAILike` | [mobilerun/agent/utils/llm_picker.py:72-74]() |
| **DeepSeek** | `OpenAILike` (Shim) | [mobilerun/agent/utils/llm_picker.py:57-66]() |

For detailed setup instructions for each provider, see [LLM Provider Setup and load_llm Factory](#5.1).

**Sources:** [mobilerun/agent/utils/llm_picker.py:15-18](), [mobilerun/agent/utils/llm_picker.py:49-94](), [pyproject.toml:20-24]()

---

## LLM Initialization Logic

The initialization of LLMs is handled by the `load_llm` factory function. This function acts as a dispatcher that maps string identifiers to `llama-index` LLM classes. For complex multi-agent setups (e.g., separating reasoning and execution), `load_llms_from_profiles` allows bulk loading of LLMs from a `MobileConfig` object.

### LLM Factory Flow

This diagram illustrates how the `load_llm` function bridges the high-level configuration names to the concrete LLM implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["provider_name: 'Anthropic'"]
        B["provider_name: 'DeepSeek'"]
        C["provider_name: 'openai_oauth'"]
    end

    subgraph "Code Entity Space (mobilerun/agent/utils/llm_picker.py)"
        D["load_llm()"]
        E["OpenAILike (with DeepSeek api_base)"]
        F["Anthropic (llama-index)"]
        G["OpenAIOAuth"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    D --> E
    D --> G
```

**Sources:** [mobilerun/agent/utils/llm_picker.py:21-31](), [mobilerun/agent/utils/llm_picker.py:101-105](), [mobilerun/agent/utils/llm_picker.py:156-159]()

---

## OAuth Authentication Flows

For enterprise environments and specific cloud providers (Google Gemini Code Assist, OpenAI, Anthropic), `mobilerun` implements OAuth 2.0 with PKCE. This removes the need for long-lived API keys and supports headless environment detection with manual code fallbacks.

These flows are encapsulated in specialized LLM classes:
- `OpenAIOAuth` [mobilerun/agent/utils/llm_picker.py:40-41]()
- `AnthropicOAuthLLM` [mobilerun/agent/utils/llm_picker.py:43-44]()
- `GeminiOAuthCodeAssistLLM` [mobilerun/agent/utils/llm_picker.py:46-47]()

For implementation details on token refresh and credential persistence, see [OAuth Authentication for LLM Providers](#5.2).

**Sources:** [mobilerun/agent/utils/llm_picker.py:38-47]()

---

## Token Usage Tracking

`mobilerun` provides built-in observability for token consumption across different providers. Because providers use varying nomenclature for tokens (e.g., `promptTokenCount` vs `input_tokens`), the `UsageResult` model and `TokenCountingHandler` normalize these metrics.

### Token Normalization Architecture

The system uses a callback mechanism to intercept LLM responses and extract usage data into a standard format.

```mermaid
graph LR
    subgraph "Provider Response (Natural Language Space)"
        PR1["Google: promptTokenCount"]
        PR2["OpenAI: input_tokens"]
        PR3["Ollama: prompt_eval_count"]
    end

    subgraph "Code Entity Space (mobilerun/agent/usage.py)"
        GU["get_usage_from_response()"]
        TCH["TokenCountingHandler"]
        UR["UsageResult (Data Model)"]
    end

    PR1 --> GU
    PR2 --> GU
    PR3 --> GU
    GU --> TCH
    TCH --> UR
```

### Key Usage Metrics
- **`request_tokens`**: Input tokens sent to the model.
- **`response_tokens`**: Tokens generated by the model.
- **`total_tokens`**: Sum of input and output.
- **`requests`**: Total count of API calls.

For details on integrating with external observability platforms, see [Token Usage Tracking and Observability](#5.3).

**Sources:** [mobilerun/agent/usage.py:28-32](), [mobilerun/agent/usage.py:53-54](), [mobilerun/agent/usage.py:115-118](), [mobilerun/agent/usage.py:202-207]()

---

