<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 5 LLM Model Integrations · fetched 2026-11-13 -->

# LLM Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/bot.py](models/bot.py)
- [models/bot_factory.py](models/bot_factory.py)
- [models/modelscope/modelscope_bot.py](models/modelscope/modelscope_bot.py)
- [models/openai/open_ai_bot.py](models/openai/open_ai_bot.py)
- [models/openai/open_ai_image.py](models/openai/open_ai_image.py)
- [models/openai/openai_compat.py](models/openai/openai_compat.py)
- [models/openai/openai_http_client.py](models/openai/openai_http_client.py)
- [models/zhipuai/zhipu_ai_image.py](models/zhipuai/zhipu_ai_image.py)
- [models/zhipuai/zhipuai_bot.py](models/zhipuai/zhipuai_bot.py)

</details>



This page provides a high-level overview of the models layer in CowAgent. It explains the core abstractions used to interface with Large Language Models (LLMs), how sessions are managed across different providers, and how the system routes requests to specific implementations.

## Architecture Overview

The LLM integration layer is designed around a unified interface that abstracts away provider-specific API differences (REST vs. SDK, payload formats, etc.). This allows the rest of the system (Channels and Plugins) to interact with any model using a standard request-response pattern.

### The Bot Base Class
Every model integration must inherit from the `Bot` base class. It defines the primary entry point for generating responses.
- **File**: [models/bot.py:9-33]()
- **Method**: `reply(query, context)` is the mandatory method that takes a user string and a `Context` object, returning a `Reply` object. [models/bot.py:26-32]()
- **Optional Interfaces**: Subclasses may implement `call_with_tools` for agent capabilities and `call_vision` for multimodal processing. [models/bot.py:15-24]()

### BotFactory
The `BotFactory` is a creational pattern used by the `Bridge` to instantiate the correct bot based on the `bot_type` code or configuration.
- **File**: [models/bot_factory.py:7-84]()
- **Routing Logic**: It maps constants (e.g., `const.BAIDU`, `const.DEEPSEEK`, `const.ZHIPU_AI`) to their respective class implementations. [models/bot_factory.py:13-82]()
- **Compatibility**: It handles legacy mappings, such as routing `glm-4` to `ZHIPUAIBot` for backward compatibility. [models/bot_factory.py:64-66]()

### Session Management
To maintain conversation state, CowAgent uses a `SessionManager`. This component handles the storage and windowing of message history.
- **Implementation**: Bots initialize a `SessionManager` with a provider-specific session class (e.g., `ZhipuAISession`, `ModelScopeSession`). [models/zhipuai/zhipuai_bot.py:22](), [models/modelscope/modelscope_bot.py:23]()
- **Memory Commands**: Standard bots implement built-in commands like `#清除记忆` or `#清除所有` to reset the `SessionManager` state for a specific user or globally. [models/zhipuai/zhipuai_bot.py:44-50](), [models/modelscope/modelscope_bot.py:50-56]()

### OpenAICompatibleBot Mixin
To reduce code duplication for the many providers that now support the OpenAI API format, CowAgent provides an `OpenAICompatibleBot` mixin.
- **File**: [models/openai_compatible_bot.py:15-15]()
- **Usage**: Classes like `OpenAIBot` inherit from this mixin to gain standardized streaming and tool-calling logic. [models/openai/open_ai_bot.py:28-28]()
- **HTTP Client**: The mixin typically interacts with `OpenAIHTTPClient`, a lightweight `requests`-based client that replaces the heavy official OpenAI SDK. [models/openai/openai_http_client.py:88-110]()

## System to Code Entity Mapping

The following diagrams illustrate how high-level system components map to specific code entities within the `models/` directory.

### Model Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        A["config.json: 'model'"] -- "e.g. 'glm-4'" --> B["Bot Type Detection"]
    end

    subgraph "Code Entity Space (Implementation)"
        B -- "bridge.py:22-77" --> C["bot_factory.create_bot()"]
        C -- "const.ZHIPU_AI" --> D["ZHIPUAIBot"]
        C -- "const.MODELSCOPE" --> E["ModelScopeBot"]
        C -- "const.OPENAI" --> F["ChatGPTBot"]
        
        D -- "Uses" --> G["ZhipuAISession"]
        E -- "Uses" --> H["ModelScopeSession"]
        F -- "Uses" --> I["ChatGPTSession"]
        
        G & H & I -- "Managed by" --> J["SessionManager"]
    end

    classDef code font-family:monospace;
    class C,D,E,F,G,H,I,J code;
```
**Sources**: [models/bot_factory.py:7-84](), [models/zhipuai/zhipuai_bot.py:19-22](), [models/modelscope/modelscope_bot.py:16-23]()

### Message Processing Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Message"] -- "query" --> Bridge["Bridge"]
    end

    subgraph "Code Entity Space"
        Bridge -- "bot.reply()" --> Bot["Bot Implementation"]
        Bot -- "session_query()" --> SM["SessionManager"]
        SM -- "Returns" --> History["List[Message]"]
        Bot -- "OpenAIHTTPClient" --> Provider["External LLM API"]
        Provider -- "JSON Response" --> Bot
        Bot -- "session_reply()" --> SM
        Bot -- "Reply(TEXT, ...)" --> Bridge
    end

    classDef code font-family:monospace;
    class Bot,SM,History,Bridge code;
```
**Sources**: [models/zhipuai/zhipuai_bot.py:37-82](), [models/openai/open_ai_bot.py:69-99](), [models/openai/openai_http_client.py:116-147]()

## Provider Groups

The codebase integrates a wide variety of LLMs, categorized below.

### OpenAI and Azure
Covers the primary implementations for GPT models, including official OpenAI endpoints and Azure OpenAI Service. It utilizes a shared `OpenAIHTTPClient` for both chat and image generation.
*   **Key Classes**: `ChatGPTBot`, `AzureChatGPTBot`, `OpenAIBot`, `OpenAIImage`.
*   **For details, see [OpenAI and Azure](#5.1)**.

### Chinese LLM Providers
Extensive support for domestic Chinese models, including specialized handling for "Thinking" models and vision capabilities.
*   **Key Classes**: `DashscopeBot` (Qwen), `ZHIPUAIBot` (GLM), `MoonshotBot` (Kimi), `DeepSeekBot`, `DoubaoBot`, `BaiduWenxinBot`, `ModelScopeBot`.
*   **For details, see [Chinese LLM Providers](#5.2)**.

### Anthropic Claude and Google Gemini
Integrations for top-tier international models. This includes handling Anthropic's Messages API and Google Gemini's REST API with specific vision and tool-calling formats.
*   **Key Classes**: `ClaudeAPIBot`, `GoogleGeminiBot`.
*   **For details, see [Anthropic Claude and Google Gemini](#5.3)**.

### LinkAI Platform
LinkAI serves as a specialized provider offering agent-mode capabilities, Midjourney integration, and platform-specific features like knowledge base routing.
*   **Key Classes**: `LinkAIBot`.
*   **For details, see [LinkAI Platform](#5.4)**.

## Summary Table of Bot Capabilities

| Bot Class | Base Provider | Session Class | Multimodal Support | Image Generation |
| :--- | :--- | :--- | :--- | :--- |
| `OpenAIBot` | OpenAI | `OpenAISession` | No (Legacy) | Yes (`OpenAIImage`) |
| `ZHIPUAIBot` | ZhipuAI | `ZhipuAISession` | Yes (`call_vision`) | Yes (`ZhipuAIImage`) |
| `ModelScopeBot`| ModelScope | `ModelScopeSession`| Yes (Thinking mode) | Yes (`create_img`) |
| `DeepSeekBot` | DeepSeek | `ChatGPTSession`* | Yes | No |
| `DashscopeBot` | Alibaba | `DashscopeSession` | Yes | Yes |

*\*Note: Some bots reuse compatible session structures or mixins for efficiency.*

**Sources**: [models/bot_factory.py:7-84](), [models/zhipuai/zhipuai_bot.py:19-35](), [models/openai/open_ai_bot.py:28-51](), [models/modelscope/modelscope_bot.py:16-40]()

---

