<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 3 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/index.html](public/index.html)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)
- [src/prompt-converters.js](src/prompt-converters.js)

</details>



## Purpose and Scope

This document provides an overview of how SillyTavern integrates with 30+ Large Language Model (LLM) providers. It covers the two primary integration paradigms (Chat Completion and Text Completion), the provider abstraction layer, authentication mechanisms, and request routing architecture. For detailed information on specific subsystems, see:

- Prompt construction and management: [Prompt Assembly Pipeline](#3.3)
- Tokenization strategies: [Tokenization and Token Management](#3.4)
- Function calling capabilities: [Tool Calling and Function Execution](#3.5)
- Generation parameter management: [Preset and Sampler Management](#3.7)
- Extraction of model thoughts: [Reasoning Display System](#3.8)

---

## Two Integration Paradigms

SillyTavern supports LLM integration through two distinct API paradigms:

### Chat Completion Paradigm

Used by modern conversational models that accept structured message arrays with role-based formatting (system, user, assistant). This is the primary paradigm for commercial APIs.

**Key characteristics:**
- Messages structured as `Message` objects with `role` and `content` [public/scripts/openai.js:94-95]().
- Native support for system prompts, tool calling, and multimodal inputs [public/scripts/openai.js:79-81]().
- Standardized around OpenAI's Chat Completion format.
- Automatic format conversion for provider-specific requirements via `prompt-converters.js`.

### Text Completion Paradigm

Used by self-hosted inference servers and legacy models that accept raw text strings. The prompt must be pre-formatted with any special tokens or sequences.

**Key characteristics:**
- Single concatenated string input.
- Requires manual application of instruct templates and formatting [public/scripts/textgen-settings.js:17-19]().
- Common for local inference (KoboldAI, Oobabooga, llama.cpp) [public/scripts/textgen-settings.js:31-47]().
- Direct control over exact tokenization and formatting.

Sources: [public/scripts/openai.js:175-202](), [src/endpoints/backends/chat-completions.js:11-23](), [public/scripts/textgen-settings.js:31-47]()

---

## Supported Providers

### Chat Completion Providers

The system defines chat completion sources in `chat_completion_sources` [public/scripts/openai.js:175-202]():

| Provider | Constant | API Key Required | Notes |
|----------|----------|------------------|-------|
| OpenAI | `OPENAI` | Yes | GPT-4, GPT-3.5, o1, o3 models |
| Claude | `CLAUDE` | Yes | Anthropic Claude models |
| Google AI Studio | `MAKERSUITE` | Yes | Gemini models |
| Google Vertex AI | `VERTEXAI` | Yes | Vertex-hosted Gemini |
| OpenRouter | `OPENROUTER` | Yes | Aggregator for 100+ models |
| Mistral AI | `MISTRALAI` | Yes | Mistral family |
| Cohere | `COHERE` | Yes | Command models |
| Perplexity | `PERPLEXITY` | Yes | Sonar models |
| Groq | `GROQ` | Yes | Fast inference |
| DeepSeek | `DEEPSEEK` | Yes | DeepSeek Chat / Coder |
| xAI | `XAI` | Yes | Grok models |
| Pollinations | `POLLINATIONS` | No | Free inference aggregator |
| AI/ML API | `AIMLAPI` | Yes | Generic OpenAI-compatible API |
| Electron Hub | `ELECTRONHUB` | Yes | OpenAI-compatible API |
| Chutes | `CHUTES` | Yes | OpenAI-compatible API |
| NanoGPT | `NANOGPT` | Yes | Aggregator for various providers |
| Moonshot | `MOONSHOT` | Yes | Kimi Chat models |
| Fireworks | `FIREWORKS` | Yes | OpenAI-compatible API |
| CometAPI | `COMETAPI` | Yes | OpenAI-compatible API |
| Azure OpenAI | `AZURE_OPENAI` | Yes | Microsoft Azure OpenAI Service |
| Z.AI | `ZAI` | Yes | GLM models |

Sources: [public/scripts/openai.js:175-202](), [src/endpoints/backends/chat-completions.js:12-25]()

### Text Completion Providers

Defined in `textgen_types` [public/scripts/textgen-settings.js:31-47]():

| Provider | Constant | Type | API Key Required |
|----------|----------|------|------------------|
| Oobabooga | `OOBA` | Self-hosted | Optional |
| KoboldCpp | `KOBOLDCPP` | Self-hosted | Optional |
| llama.cpp | `LLAMACPP` | Self-hosted | Optional |
| Ollama | `OLLAMA` | Self-hosted | No |
| TabbyAPI | `TABBY` | Self-hosted | Optional |
| vLLM | `VLLM` | Self-hosted | Optional |
| Aphrodite | `APHRODITE` | Self-hosted | Optional |
| Mancer | `MANCER` | Commercial | Yes |
| TogetherAI | `TOGETHERAI` | Commercial | Yes |
| OpenRouter | `OPENROUTER` | Commercial | Yes |
| DreamGen | `DREAMGEN` | Commercial | Yes |
| Featherless | `FEATHERLESS` | Commercial | Yes |
| HuggingFace | `HUGGINGFACE` | Commercial | Yes |
| Generic | `GENERIC` | Self-hosted | Optional |

Sources: [public/scripts/textgen-settings.js:31-47]()

---

## System Architecture

### High-Level Request Flow

```mermaid
graph TB
    subgraph Frontend["Frontend (public/scripts/)"]
        Generate["Generate()<br/>script.js"]
        sendOpenAIRequest["sendOpenAIRequest()<br/>openai.js"]
        PromptManager["PromptManager<br/>PromptManager.js"]
        oai_settings["oai_settings<br/>openai.js"]
        textgen_settings["textgenerationwebui_settings<br/>textgen-settings.js"]
        countTokensOpenAI["countTokensOpenAIAsync()<br/>tokenizers.js"]
    end
    
    subgraph Backend["Backend (src/endpoints/backends/)"]
        ChatCompRouter["chat-completions.js"]
        TextCompRouter["text-completions.js"]
        convertClaudeMessages["convertClaudeMessages()<br/>prompt-converters.js"]
        convertGooglePrompt["convertGooglePrompt()<br/>prompt-converters.js"]
        readSecret["readSecret()<br/>src/endpoints/secrets.js"]
    end
    
    subgraph External["External APIs"]
        OpenAIAPI["api.openai.com/v1"]
        ClaudeAPI["api.anthropic.com/v1"]
        GoogleAPI["generativelanguage.googleapis.com"]
        LocalServers["localhost:* (KoboldCpp/Ooba/llama.cpp)"]
    end
    
    Generate --> PromptManager
    Generate --> countTokensOpenAI
    PromptManager --> sendOpenAIRequest
    sendOpenAIRequest --> oai_settings
    
    oai_settings --> ChatCompRouter
    textgen_settings --> TextCompRouter
    
    ChatCompRouter --> readSecret
    ChatCompRouter --> convertClaudeMessages
    ChatCompRouter --> convertGooglePrompt
    
    convertClaudeMessages --> ClaudeAPI
    convertGooglePrompt --> GoogleAPI
    ChatCompRouter --> OpenAIAPI
    TextCompRouter --> LocalServers
```

**Diagram: Core AI Integration Request Flow with Code Entities**

The system uses a three-tier architecture where the frontend manages UI and prompt construction, while the backend handles authentication and format conversion.

Sources: [public/scripts/openai.js:91-96](), [src/endpoints/backends/chat-completions.js:213-215](), [public/scripts/textgen-settings.js:31-47]()

---

## API Connection Management

### Connection Configuration

The system uses specific settings objects to manage API state:

```mermaid
graph TB
    subgraph GlobalState["Global State (script.js)"]
        main_api["main_api<br/>'openai'|'textgenerationwebui'"]
    end
    
    subgraph OAISettings["oai_settings (openai.js)"]
        chat_completion_source["chat_completion_source<br/>chat_completion_sources.OPENAI"]
    end
    
    subgraph TextGenSettings["textgenerationwebui_settings (textgen-settings.js)"]
        type["type<br/>textgen_types.OOBA"]
    end
    
    subgraph UIElements["index.html"]
        ai_config_button["#ai-config-button"]
        settings_preset["#settings_preset"]
        textgen_type_select["#textgen_type"]
    end
    
    main_api --> OAISettings
    main_api --> TextGenSettings
    
    OAISettings --> settings_preset
    TextGenSettings --> textgen_type_select
```

**Diagram: API Connection Configuration with Code Symbols**

Settings are synchronized across the UI using the `PresetManager` [public/scripts/preset-manager.js:111-115]() and specific settings selectors in the DOM [public/index.html:110]().

Sources: [public/scripts/preset-manager.js:111-115](), [public/index.html:110]()

### Authentication and Secrets

API keys are managed through the Secrets system:

| Storage Location | Purpose |
|------------------|---------|
| `secrets.json` (server) | Encrypted storage of API keys. |
| `SECRET_KEYS` enum | Standardized key identifiers [public/scripts/openai.js:46]() [public/scripts/textgen-settings.js:24](). |
| `secret_state` (client) | Boolean flags for key existence [public/scripts/openai.js:46]() [public/scripts/nai-settings.js:22](). |
| `readSecret()` (server) | Secure key retrieval [src/endpoints/backends/chat-completions.js:57](). |

Sources: [public/scripts/openai.js:46](), [public/scripts/textgen-settings.js:24](), [public/scripts/nai-settings.js:22](), [src/endpoints/backends/chat-completions.js:57]()

---

## Request Routing and Format Conversion

### Chat Completion Request Flow

The `sendOpenAIRequest` function [public/scripts/openai.js:92]() initiates the process, which is then handled by `src/endpoints/backends/chat-completions.js`.

**Provider-Specific Format Conversion** [src/prompt-converters.js]():
- `convertClaudeMessages()`: Translates to Anthropic's block format [src/endpoints/backends/chat-completions.js:36]().
- `convertGooglePrompt()`: Translates to Gemini's format [src/endpoints/backends/chat-completions.js:37]().
- `convertCohereMessages()`: Translates to Cohere's format [src/endpoints/backends/chat-completions.js:39]().
- `convertMistralMessages()`: Translates to Mistral's format [src/endpoints/backends/chat-completions.js:40]().
- `convertAI21Messages()`: Translates to AI21's format [src/endpoints/backends/chat-completions.js:41]().
- `convertXAIMessages()`: Translates to xAI's format [src/endpoints/backends/chat-completions.js:42]().

**Post-processing via `postProcessPrompt()`** [src/prompt-converters.js:85-105]():
- `MERGE`: Combines consecutive messages with the same role [src/prompt-converters.js:87-89]().
- `STRICT`: Ensures alternating roles with placeholders [src/prompt-converters.js:96-97]().
- `SINGLE`: Flattens all history into a single message [src/prompt-converters.js:100-101]().

Sources: [src/prompt-converters.js:15-26](), [src/prompt-converters.js:85-105](), [src/endpoints/backends/chat-completions.js:34-55]()

---

## Text Completion Integration

### Sampler Configuration

Text completion backends expose fine-grained sampler control. Different backends have different default execution orders:

- **Oobabooga Order** [public/scripts/textgen-settings.js:79-101](): `repetition_penalty`, `presence_penalty`, `frequency_penalty`, `dry`, `temperature`, etc.
- **llama.cpp Order** [public/scripts/textgen-settings.js:67-78](): `penalties`, `dry`, `top_n_sigma`, `top_k`, `typ_p`, `top_p`, `min_p`, `xtc`, `temperature`.
- **Aphrodite Order** [public/scripts/textgen-settings.js:102-117](): `dry`, `penalties`, `no_repeat_ngram`, `temperature`, etc.
- **KoboldCpp Order** [public/scripts/textgen-settings.js:220](): `sampler_order` defines the order of samplers.

Sources: [public/scripts/textgen-settings.js:67-117](), [public/scripts/textgen-settings.js:220]()

---

## Streaming and Reasoning

### Streaming Response Handling

SillyTavern uses Server-Sent Events (SSE) for real-time generation. 
- Frontend: `getEventSourceStream` [public/scripts/openai.js:49]() [public/scripts/textgen-settings.js:25]() [public/scripts/nai-settings.js:15]() manages the connection.
- Backend: `forwardFetchResponse` [src/endpoints/backends/chat-completions.js:28]() proxies the stream. For Ollama, `parseOllamaStream` [src/endpoints/backends/text-completions.js:29-72]() handles its specific streaming format.

Sources: [public/scripts/openai.js:49](), [public/scripts/textgen-settings.js:25](), [public/scripts/nai-settings.js:15](), [src/endpoints/backends/chat-completions.js:28](), [src/endpoints/backends/text-completions.js:29-72]()

### Reasoning Display System

Modern models (DeepSeek R1, OpenAI o1, Claude 3.7) provide a "thinking" or "reasoning" block. 

**Supported Reasoning Sources:**
- `DEEPSEEK`: `reasoning_content` [public/scripts/reasoning.js:114]().
- `OPENROUTER`: Supports prompt cache and reasoning signatures [src/endpoints/backends/chat-completions.js:53-54]().
- `OLLAMA`: `thinking` field in the response [public/scripts/reasoning.js:105]().

Sources: [public/scripts/reasoning.js:93-148](), [src/endpoints/backends/chat-completions.js:53-55]()

---

## Summary

SillyTavern's AI integration system provides a unified abstraction over diverse LLM providers. By separating the frontend prompt management from backend API proxying, it maintains compatibility with dozens of APIs while providing a consistent user experience for sampling, streaming, and tool usage.

For implementation details, refer to:
- [Chat Completion System](#3.1)
- [Text Generation System](#3.2)
- [Prompt Assembly Pipeline](#3.3)
- [Streaming and Response Processing](#3.6)

---

