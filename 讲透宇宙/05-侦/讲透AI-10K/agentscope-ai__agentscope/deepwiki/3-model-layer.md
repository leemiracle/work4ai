<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/agentscope · page 3 Model Layer · fetched 2026-11-19 -->

# Model Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_examples/minimax_call.py](scripts/model_examples/minimax_call.py)
- [scripts/model_examples/minimax_multiagent.py](scripts/model_examples/minimax_multiagent.py)
- [scripts/model_examples/minimax_multiagent_multimodal.py](scripts/model_examples/minimax_multiagent_multimodal.py)
- [scripts/model_examples/minimax_multimodal.py](scripts/model_examples/minimax_multimodal.py)
- [src/agentscope/_utils/_audio.py](src/agentscope/_utils/_audio.py)
- [src/agentscope/credential/__init__.py](src/agentscope/credential/__init__.py)
- [src/agentscope/credential/_minimax.py](src/agentscope/credential/_minimax.py)
- [src/agentscope/formatter/__init__.py](src/agentscope/formatter/__init__.py)
- [src/agentscope/model/__init__.py](src/agentscope/model/__init__.py)
- [src/agentscope/model/_base.py](src/agentscope/model/_base.py)
- [src/agentscope/model/_model_response.py](src/agentscope/model/_model_response.py)
- [src/agentscope/model/_utils.py](src/agentscope/model/_utils.py)
- [tests/model_base_test.py](tests/model_base_test.py)
- [tests/model_count_tokens_test.py](tests/model_count_tokens_test.py)
- [tests/model_response_test.py](tests/model_response_test.py)
- [tests/service_agent_interrupt_test.py](tests/service_agent_interrupt_test.py)

</details>



The Model Layer in AgentScope provides a unified abstraction for interacting with various Large Language Model (LLM) providers, embedding models, text-to-speech services, typed probabilistic classifiers, and speech recognition services. It handles API communication, streaming response accumulation, retry logic, and credential management, allowing agents to remain model-agnostic.

For details on provider-specific implementations, see [LLM Provider Adapters](#3.1). For message translation rules, see [Message Formatters](#3.2). For embeddings, TTS, classifiers, and ASR, see [Embedding Models](#3.3), [Text-to-Speech (TTS) Models](#3.4), [Classifier Models](#3.5), and [Speech Recognition (ASR) Models](#3.6).

### Core Abstraction: `ChatModelBase`

The foundation of the chat model layer is the `ChatModelBase` class [src/agentscope/model/_base.py:37-38](). It defines the standard interface for all chat-based models, including support for streaming [src/agentscope/model/_base.py:50-51](), retry policies [src/agentscope/model/_base.py:53-57](), and context size management for compression [src/agentscope/model/_base.py:59-60]().

When an agent calls a model via the `__call__` method [src/agentscope/model/_base.py:184-190](), execution is wrapped in a retry loop based on `max_retries`, retrying only on exceptions defined in `_get_retryable_exceptions` [src/agentscope/model/_base.py:101-109](). Streaming responses are accumulated using specialized accumulator blocks (`_StreamAccumulator`), and cancellations via `asyncio.CancelledError` are caught and translated into a `ChatResponse` with `FinishedReason.INTERRUPTED` [src/agentscope/model/_model_response.py:24-25]().

Sources: [src/agentscope/model/_base.py:37-190](), [src/agentscope/model/_model_response.py:21-25]()

---

### Model Entity Architecture

The following diagram illustrates how internal code entities bridge the gap between abstract user prompts and provider-specific model classes.

**Model Layer Architecture**
```mermaid
---
title: "Model Layer Architecture"
---
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt & Tools"]
        LLMOutput["LLM Response (Text/Tools/Thinking)"]
    end

    subgraph "CodeEntitySpace"
        Msg["Msg Object"]
        Base["ChatModelBase"]
        Response["ChatResponse"]
        Accumulator["_StreamAccumulator"]
        
        subgraph "Providers"
            OpenAI["OpenAIChatModel"]
            Anthropic["AnthropicChatModel"]
            Moonshot["MoonshotChatModel"]
            DeepSeek["DeepSeekChatModel"]
            DashScope["DashScopeChatModel"]
            Ollama["OllamaChatModel"]
            xAI["XAIChatModel"]
            Volcengine["VolcengineChatModel"]
            Gemini["GeminiChatModel"]
            MiniMax["MiniMaxChatModel"]
        end
    end

    UserPrompt --> Msg
    Msg --> Base
    Base --> OpenAI
    Base --> Anthropic
    Base --> Moonshot
    Base --> DeepSeek
    Base --> DashScope
    Base --> Ollama
    Base --> xAI
    Base --> Volcengine
    Base --> Gemini
    Base --> MiniMax
    
    OpenAI -->|"deltas"| Accumulator
    Accumulator --> Response
    Response --> LLMOutput
```
Sources: [src/agentscope/model/_base.py:37-98]()

---

### Model Cards and Configuration

AgentScope uses **Model Cards** to manage model metadata and parameters via YAML definitions [src/agentscope/model/_base.py:135-154](). Each subclass of `ChatModelBase` can list candidate models using `list_models` [src/agentscope/model/_base.py:135-182]().

*   **`ModelCard`**: A data structure storing metadata like `name`, `label`, `input_types`, `output_types`, and `context_size` [src/agentscope/model/_model_card.py:11-63]().
*   **Parameter Management**: Each model class defines an inner `Parameters` class using Pydantic [src/agentscope/model/_base.py:40-42]() to validate configuration options.
*   **Credential Management**: API keys and secrets are encapsulated via subclasses of `CredentialBase` [src/agentscope/model/_base.py:19]() and managed through unified factory and credentials wiring.

Sources: [src/agentscope/model/_base.py:19](), [src/agentscope/model/_base.py:40-42](), [src/agentscope/model/_base.py:135-182]()

---

### Standardized Responses and Usage

All chat models return a `ChatResponse` object [src/agentscope/model/_base.py:14](), which standardizes outputs across different provider APIs:
*   **`content`**: A list containing blocks such as `TextBlock`, `ToolCallBlock`, `ThinkingBlock`, and `DataBlock` [src/agentscope/model/_base.py:21-30]().
*   **`finished_reason`**: A `FinishedReason` enum value (`COMPLETED` or `INTERRUPTED`) indicating why execution stopped [src/agentscope/model/_model_response.py:21-29]().
*   **`usage`**: A `ChatUsage` object tracking token consumption and execution metrics [src/agentscope/model/_model_response.py:54]().

Sources: [src/agentscope/model/_base.py:21-30](), [src/agentscope/model/_model_response.py:21-65]()

---

### Data Transformation Pipeline

The following diagram details the data flow from internal messages to external API payloads and back into structured responses, bridging natural language interaction spaces with concrete formatting and execution entities.

**Model Data Pipeline**
```mermaid
---
title: "Model Data Pipeline"
---
graph LR
    subgraph "NaturalLanguageSpace"
        InputMsg["User Msg (Internal)"]
        OutputResp["ChatResponse (Internal)"]
    end

    subgraph "CodeEntitySpace"
        Formatter["FormatterBase.format()"]
        Adapter["ChatModelBase.__call__()"]
    end

    subgraph "ExternalAPI"
        Payload["JSON Payload / gRPC Proto"]
        RawResp["API Response / Stream"]
    end

    InputMsg --> Formatter
    Formatter --> Payload
    Payload --> Adapter
    Adapter --> RawResp
    RawResp --> OutputResp
```
Sources: [src/agentscope/model/_base.py:184-190]()

---

### Detailed Sub-topics

For in-depth information on specific components of the Model Layer, refer to the following child pages:

*   **[LLM Provider Adapters](#3.1)** — Detailed coverage of each provider adapter: OpenAI (Chat & Responses API), Anthropic, Gemini, DashScope, DeepSeek, Moonshot, Ollama, xAI, Volcengine, MiniMax. Covers `_call_api`, streaming, thinking modes, tool calling, multimodal, schema sanitization.
*   **[Message Formatters](#3.2)** — How internal `Msg` objects are translated to provider-specific API payloads: `FormatterBase`, provider formatters, multi-agent flattening, tool result grouping, multimodal promotion, and JSON repair.
*   **[Embedding Models](#3.3)** — Embedding model infrastructure: `EmbeddingBase`, provider implementations, `EmbeddingResponse`, caching, and RAG integration.
*   **[Text-to-Speech (TTS) Models](#3.4)** — TTS model infrastructure: `TTSBase`, provider implementations (OpenAI, DashScope CosyVoice, Gemini), streaming audio, `TTSMiddleware` integration, and model YAML cards.
*   **[Classifier Models](#3.5)** — The typed probabilistic classifier subsystem: `ClassifierModelBase`, question types, answer/response models, `ClassifierUsage`, and model router integration.
*   **[Speech Recognition (ASR) Models](#3.6)** — The ASR subsystem in `src/agentscope/asr`: `ASRModelBase`, `ASRResponse`, ASR model cards, and OpenAI `gpt-4o-transcribe` implementations plus credential wiring.

---

