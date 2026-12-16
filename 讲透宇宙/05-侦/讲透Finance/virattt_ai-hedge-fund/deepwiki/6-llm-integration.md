<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 6 LLM Integration · fetched 2026-11-12 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/utils/__init__.py](src/utils/__init__.py)
- [src/utils/docker.py](src/utils/docker.py)
- [src/utils/llm.py](src/utils/llm.py)
- [src/utils/ollama.py](src/utils/ollama.py)

</details>



## Purpose and Scope

This page provides an overview of the multi-provider LLM integration architecture that powers the AI hedge fund's agent reasoning system. It covers the model provider abstraction layer, configuration management, capability detection, and structured output generation patterns.

For detailed information about specific model providers and the factory pattern, see [Model Provider System](#6.1). For agent-specific LLM usage patterns and prompt engineering, see [Agent LLM Usage](#6.2).

---

## Multi-Provider Architecture

The system supports **14+ LLM providers** through a unified abstraction layer, enabling flexibility in model selection, cost optimization, and redundancy. Each agent can be configured to use any supported model via the frontend UI.

### Supported Providers

| Provider | Enum Value | Models | Key Features |
|----------|-----------|---------|--------------|
| OpenAI | `ModelProvider.OPENAI` | GPT-5.5 | High quality, JSON mode support [src/llm/api_models.json:23-26](), [src/llm/models.py:159-167]() |
| Anthropic | `ModelProvider.ANTHROPIC` | Fable 5, Opus 4.8 | Strong reasoning, reasoning models bypass forced tool use [src/llm/api_models.json:2-11](), [src/llm/models.py:80-82]() |
| DeepSeek | `ModelProvider.DEEPSEEK` | DeepSeek V4 Pro | Cost-effective, prompt-based JSON extraction [src/llm/api_models.json:18-21](), [src/llm/models.py:53-54]() |
| Google | `ModelProvider.GOOGLE` | Gemini 3.1 Pro | Multimodal, prompt-based JSON extraction [src/llm/api_models.json:33-36](), [src/llm/models.py:53-54]() |
| Groq | `ModelProvider.GROQ` | Llama 3, DeepSeek | Fast inference via dedicated hosting [src/llm/models.py:152-158]() |
| xAI | `ModelProvider.XAI` | Grok 4.3 | Latest Grok models [src/llm/api_models.json:13-16]() |
| GigaChat | `ModelProvider.GIGACHAT` | GigaChat-2-Max | Alternative provider support [src/llm/models.py:9](), [src/llm/models.py:31]() |
| Kimi | `ModelProvider.KIMI` | Kimi K2.6 | Large context window (Moonshot) [src/llm/api_models.json:28-31](), [src/llm/models.py:73-74]() |
| OpenRouter | `ModelProvider.OPENROUTER` | GLM-4.5, Qwen 3 | Aggregator for various models [src/llm/models.py:30]() |
| Ollama | `ModelProvider.OLLAMA` | Local models | Privacy, local execution [src/llm/models.py:29](), [src/utils/ollama.py:1-10]() |
| Azure OpenAI | `ModelProvider.AZURE_OPENAI` | Azure-hosted models | Enterprise deployment [src/llm/models.py:32](), [src/llm/models.py:8]() |

**Sources:** [src/llm/models.py:17-33](), [src/llm/api_models.json:1-37](), [src/llm/models.py:51-82]()

---

## Model Configuration System

### Configuration Files

Models are defined in JSON configuration files that are loaded at startup:

- **`src/llm/api_models.json`**: Cloud-hosted API models [src/llm/api_models.json:1-37]().
- **`src/llm/ollama_models.json`**: Local Ollama models [src/llm/models.py:112]().

Each model configuration includes a `display_name`, `model_name`, and `provider` enum mapping [src/llm/models.py:36-41]().

**Sources:** [src/llm/models.py:89-125](), [src/llm/api_models.json:1-37]()

### LLMModel Class

The `LLMModel` class [src/llm/models.py:36-87]() encapsulates model metadata and provides capability detection methods:

```python
class LLMModel(BaseModel):
    display_name: str
    model_name: str
    provider: ModelProvider
    
    def has_json_mode(self) -> bool
    def is_deepseek(self) -> bool
    def is_gemini(self) -> bool
    def is_anthropic_reasoning(self) -> bool
    def is_ollama(self) -> bool
```

These models are loaded into global collections such as `AVAILABLE_MODELS` and `OLLAMA_MODELS` [src/llm/models.py:114-118]().

**Sources:** [src/llm/models.py:36-118]()

---

## Model Provider Factory

### Architecture Diagram

```mermaid
graph TB
    subgraph "Logic Layer"
        Agent["Agent Logic<br/>(e.g., analyst_agents)"]
        CallLLM["call_llm()<br/>src/utils/llm.py"]
        GetModel["get_model()<br/>src/llm/models.py"]
    end
    
    subgraph "Provider Abstraction"
        ModelProvider["ModelProvider Enum"]
        APIKeys["API Keys<br/>(AgentState or .env)"]
    end
    
    subgraph "LangChain Implementations"
        ChatOpenAI["ChatOpenAI"]
        ChatAnthropic["ChatAnthropic"]
        ChatDeepSeek["ChatDeepSeek"]
        ChatGoogle["ChatGoogleGenerativeAI"]
        ChatGroq["ChatGroq"]
        ChatOllama["ChatOllama"]
        GigaChat["GigaChat"]
    end
    
    Agent -->|"call_llm"| CallLLM
    CallLLM -->|"get_model"| GetModel
    GetModel --> ModelProvider
    GetModel --> APIKeys
    
    GetModel -->|"OPENAI"| ChatOpenAI
    GetModel -->|"ANTHROPIC"| ChatAnthropic
    GetModel -->|"DEEPSEEK"| ChatDeepSeek
    GetModel -->|"GOOGLE"| ChatGoogle
    GetModel -->|"GROQ"| ChatGroq
    GetModel -->|"OLLAMA"| ChatOllama
    GetModel -->|"GIGACHAT"| GigaChat
```

**Sources:** [src/llm/models.py:151-239](), [src/utils/llm.py:10-50]()

### get_model Function

The `get_model` factory function [src/llm/models.py:151]() instantiates the appropriate LangChain chat client. It performs API key resolution by checking passed `api_keys` (from the frontend/state) before falling back to environment variables defined in `.env` [src/llm/models.py:153-173]().

**Sources:** [src/llm/models.py:151-239]()

---

## Capability Detection

### JSON Mode Support

Different LLM providers have varying support for native structured output. The `has_json_mode()` method [src/llm/models.py:51-66]() detects this:

```python
def has_json_mode(self) -> bool:
    if self.is_deepseek() or self.is_gemini():
        return False
    if self.is_anthropic_reasoning():
        return False
    if self.is_ollama():
        return "llama3" in self.model_name or "neural-chat" in self.model_name
    if self.provider == ModelProvider.OPENROUTER:
        return True
    return True
```

**Impact on Agents:**
- Models **with** JSON mode: Use `with_structured_output(method="json_mode")` [src/utils/llm.py:52-56]().
- Models **without** JSON mode: Use `extract_json_from_response` to manually parse text blocks or markdown-wrapped JSON [src/utils/llm.py:65-68]().

**Sources:** [src/llm/models.py:51-66](), [src/utils/llm.py:109-169]()

---

## Structured Output Generation

### call_llm Utility

The `call_llm` function [src/utils/llm.py:10]() provides a unified interface for all agents to interact with LLMs. It handles:
1. **Model Configuration**: Extracts `model_name` and `model_provider` from `AgentState` using `get_agent_model_config` [src/utils/llm.py:34-35]().
2. **Retry Logic**: Implements a retry loop (default 3 attempts) for transient failures [src/utils/llm.py:59-82]().
3. **Structured Parsing**: Uses Pydantic models to ensure output schema validity, even for reasoning models like Claude Fable that require manual JSON extraction [src/utils/llm.py:65-68]().
4. **Graceful Degradation**: Provides `create_default_response` if all retries fail, populating fields with safe defaults based on type [src/utils/llm.py:87-106]().

### LLM Response Processing Flow

```mermaid
graph LR
    subgraph "Input"
        Prompt["Prompt Template"]
        Schema["Pydantic Model"]
    end

    subgraph "Processing [src/utils/llm.py]"
        Invoke["llm.invoke()"]
        CheckMode{"has_json_mode?"}
        Native["Native JSON Mode"]
        Manual["extract_json_from_response()"]
    end

    subgraph "Output"
        Final["Pydantic Instance"]
        Default["create_default_response()"]
    end

    Prompt --> Invoke
    Invoke --> CheckMode
    CheckMode -- "Yes" --> Native
    CheckMode -- "No" --> Manual
    Native --> Final
    Manual --> Final
    Invoke -- "Failure" --> Default
```

**Sources:** [src/utils/llm.py:10-106](), [src/llm/models.py:51-66]()

---

## API Key Management

### Resolution Flow

The system resolves API keys in a hierarchical manner:
1. **Request Metadata**: Keys provided via the API/Frontend in `state["metadata"]["request"]` [src/utils/llm.py:43-46]().
2. **Environment Variables**: Keys defined in `.env` (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) [src/llm/models.py:153-173]().

### Frontend Management

The `ApiKeysSettings` component [app/frontend/src/components/settings/api-keys.tsx:85]() allows users to manage keys for providers. These are categorized into Financial APIs (e.g., `FINANCIAL_DATASETS_API_KEY`) and LLM APIs [app/frontend/src/components/settings/api-keys.tsx:16-83](). These are persisted via the `apiKeysService` [app/frontend/src/components/settings/api-keys.tsx:132]().

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:26-150](), [src/llm/models.py:151-175](), [.env.example:1-43]()

---

## Model Selection in Frontend

The frontend retrieves the list of available models via `getModels()` [app/frontend/src/data/models.ts:16](), which caches the response from the backend API. The default model is typically `gpt-4.1` [app/frontend/src/data/models.ts:36]().

**Sources:** [app/frontend/src/data/models.ts:1-42](), [src/llm/models.py:139-149]()

---

## Key Design Patterns

1. **Factory Pattern**: `get_model()` encapsulates provider-specific instantiation logic for various LangChain classes [src/llm/models.py:151]().
2. **Capability Detection**: Runtime checks for JSON mode support enable graceful fallbacks to manual extraction [src/llm/models.py:51]().
3. **Pydantic Validation**: `call_llm` ensures all agent outputs conform to expected schema using Pydantic's `model_fields` [src/utils/llm.py:12, 90]().
4. **Retry Logic**: Robustness against API timeouts or malformed LLM responses with progress updates [src/utils/llm.py:59, 74]().

**Next Steps:**
- See [Model Provider System](#6.1) for detailed provider configurations and capability detection.
- See [Agent LLM Usage](#6.2) for prompt engineering and how agents utilize `call_llm`.

---

