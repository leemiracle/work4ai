<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 4 LLM Integration · fetched 2026-11-13 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/config.py](os_computer_use/config.py)
- [os_computer_use/llm_provider.py](os_computer_use/llm_provider.py)
- [os_computer_use/providers.py](os_computer_use/providers.py)

</details>



This document explains how the Open Computer Use system integrates with various Large Language Models (LLMs) through a flexible provider system. It covers the architecture of the LLM provider abstraction layer, how different models are configured, and the mechanisms for communicating with external LLM APIs.

For detailed information about specific provider implementations, see [Provider Implementations](#4.2). For guidance on selecting and configuring models, see [Model Selection and Configuration](#4.3).

## LLM Provider Architecture

The system implements a provider abstraction layer that enables seamless integration with multiple LLM services while maintaining a consistent interface. This architecture allows the system to work with various LLM providers without modifying the core application logic.

```mermaid
classDiagram
    class LLMProvider {
        +base_url
        +api_key
        +aliases
        +__init__(model)
        +create_client()
        +create_function_schema()
        +create_function_def()
        +create_tool_call()
        +wrap_block()
        +transform_message()
        +completion()
        +create_image_block()
        +call()
    }
    
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class AnthropicBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class MistralBaseProvider {
        +create_function_def()
        +call()
    }
    
    LLMProvider <|-- OpenAIBaseProvider
    LLMProvider <|-- AnthropicBaseProvider
    OpenAIBaseProvider <|-- MistralBaseProvider
```

The provider hierarchy consists of a base `LLMProvider` class that defines the common interface for all providers. Specialized base classes (`OpenAIBaseProvider`, `AnthropicBaseProvider`, and `MistralBaseProvider`) handle the specifics of different API formats.

The `LLMProvider` class in [os_computer_use/llm_provider.py:27-102]() serves as the foundation for all LLM interactions. It includes:

- Methods for creating function schemas compatible with the provider's API
- Tools for transforming messages between formats
- Support for image inputs (vision models)
- Utility functions for tool calls (function calling)

Each base provider class customizes these methods to match the specific API requirements of their corresponding services.

Sources: [os_computer_use/llm_provider.py:27-102](), [os_computer_use/llm_provider.py:103-173](), [os_computer_use/llm_provider.py:175-227](), [os_computer_use/llm_provider.py:230-246]()

## System Model Architecture

The system uses three specialized models for different aspects of its operation:

```mermaid
graph TD
    subgraph "Models"
        VisionModel["vision_model"]
        ActionModel["action_model"] 
        GroundingModel["grounding_model"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Mistral["MistralProvider"]
        Groq["GroqProvider"]
        Llama["LlamaProvider"]
        OpenRouter["OpenRouterProvider"]
        Fireworks["FireworksProvider"]
        Moonshot["MoonshotProvider"]
        Gemini["GeminiProvider"]
        DeepSeek["DeepSeekProvider"]
        OSAtlas["OSAtlasProvider"]
        ShowUI["ShowUIProvider"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        MistralAPI["Mistral API"]
        GroqAPI["Groq API"]
        LlamaAPI["Llama API"]
        OpenRouterAPI["OpenRouter API"]
        FireworksAPI["Fireworks API"]
        MoonshotAPI["Moonshot API"]
        GeminiAPI["Google Gemini API"]
        DeepSeekAPI["DeepSeek API"]
        OSAtlasAPI["OS Atlas API"]
        ShowUIAPI["ShowUI API"]
    end
    
    VisionModel --> OpenRouter
    ActionModel --> Groq
    GroundingModel --> OSAtlas
    
    OpenAI --> OpenAIAPI
    Anthropic --> AnthropicAPI
    Mistral --> MistralAPI
    Groq --> GroqAPI
    Llama --> LlamaAPI
    OpenRouter --> OpenRouterAPI
    Fireworks --> FireworksAPI
    Moonshot --> MoonshotAPI
    Gemini --> GeminiAPI
    DeepSeek --> DeepSeekAPI
    OSAtlas --> OSAtlasAPI
    ShowUI --> ShowUIAPI
```

Each model in the system has a specific role:

1. **Vision Model**: Analyzes screenshots to understand the visual state of the sandbox
2. **Action Model**: Determines what actions to take based on the current state and goal
3. **Grounding Model**: Locates UI elements for precise interaction

These models are configured in [os_computer_use/config.py](), where each is assigned a specific provider and model. The default configuration (at the time of writing) uses:

- `grounding_model`: OSAtlasProvider
- `vision_model`: OpenRouterProvider with "qwen-2.5-vl"
- `action_model`: GroqProvider with "llama-3.3"

Sources: [os_computer_use/config.py:1-21](), [os_computer_use/providers.py:1-90]()

## Provider Implementation Pattern

The system includes implementations for multiple LLM providers, each following a common pattern:

```mermaid
classDiagram
    class OpenAIBaseProvider {
        +create_client()
        +create_function_def()
        +create_image_block()
        +call()
    }
    
    class OpenAIProvider {
        +base_url
        +api_key
    }
    
    class GroqProvider {
        +base_url
        +api_key
        +aliases
    }
    
    class FireworksProvider {
        +base_url
        +api_key
        +aliases
    }
    
    OpenAIBaseProvider <|-- OpenAIProvider
    OpenAIBaseProvider <|-- GroqProvider
    OpenAIBaseProvider <|-- FireworksProvider
```

Each provider implementation includes:

1. **Base URL**: The endpoint for the LLM API
2. **API Key**: Authentication credential (loaded from environment variables)
3. **Aliases**: Optional mapping of friendly model names to provider-specific model identifiers

For example, the `GroqProvider` in [os_computer_use/providers.py:65-71]() extends `OpenAIBaseProvider` and defines:
- `base_url = "https://api.groq.com/openai/v1"`
- `api_key = os.getenv("GROQ_API_KEY")`
- Aliases for "llama-3.2" and "llama-3.3"

This pattern makes it easy to add new providers that use compatible APIs, particularly those that follow the OpenAI API specification.

Sources: [os_computer_use/providers.py:16-90]()

## Message Handling and Tool Calls

The LLM provider system includes sophisticated handling for different types of messages and tool calls:

```mermaid
sequenceDiagram
    participant SandboxAgent
    participant LLMProvider
    participant ExternalAPI
    
    SandboxAgent->>LLMProvider: call(messages, functions)
    LLMProvider->>LLMProvider: transform_message(messages)
    LLMProvider->>LLMProvider: create_function_schema(functions)
    LLMProvider->>ExternalAPI: completion(messages, tools)
    ExternalAPI-->>LLMProvider: completion response
    LLMProvider->>LLMProvider: extract text and tool calls
    LLMProvider-->>SandboxAgent: content, tool_calls
```

Key aspects of message handling include:

1. **Message Transformation**: The `transform_message` method in [os_computer_use/llm_provider.py:79-85]() converts messages to the format expected by the provider, with special handling for image data.

2. **Function Schema Creation**: The `create_function_schema` method in [os_computer_use/llm_provider.py:46-60]() converts the system's function definitions to the format required by the provider's API.

3. **Tool Call Extraction**: The `call` method (implemented by each provider base class) extracts tool calls from the LLM response, handling variations in how different providers represent function calls.

The system also includes recovery logic to handle cases where tool calls are returned in unexpected formats, such as when a model embeds a function call within the text response instead of using the proper API structure.

Sources: [os_computer_use/llm_provider.py:46-100](), [os_computer_use/llm_provider.py:138-172](), [os_computer_use/llm_provider.py:201-227]()

## Available Providers

The system supports a wide range of LLM providers through the implementations in [os_computer_use/providers.py]:

| Provider Class | Base Class | Notable Models | API Key Variable |
|----------------|------------|----------------|------------------|
| OpenAIProvider | OpenAIBaseProvider | gpt-4o | OPENAI_API_KEY |
| AnthropicProvider | AnthropicBaseProvider | claude-3.5-sonnet, claude-3.5-haiku | ANTHROPIC_API_KEY |
| MistralProvider | MistralBaseProvider | mistral-large, pixtral | MISTRAL_API_KEY |
| GroqProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | GROQ_API_KEY |
| FireworksProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | FIREWORKS_API_KEY |
| LlamaProvider | OpenAIBaseProvider | llama-3.2, llama-3.3 | LLAMA_API_KEY |
| OpenRouterProvider | OpenAIBaseProvider | llama-3.2, qwen-2.5-vl | OPENROUTER_API_KEY |
| MoonshotProvider | OpenAIBaseProvider | moonshot-v1, moonshot-v1-vision | MOONSHOT_API_KEY |
| GeminiProvider | OpenAIBaseProvider | - | GEMINI_API_KEY |
| DeepSeekProvider | OpenAIBaseProvider | - | DEEPSEEK_API_KEY |
| OSAtlasProvider | LLMProvider | - | - |
| ShowUIProvider | LLMProvider | - | - |

Each provider requires its corresponding API key to be set as an environment variable, which is loaded using the `dotenv` package in [os_computer_use/providers.py:11-12]().

Sources: [os_computer_use/providers.py:1-90]()

## Configuration System

The model configuration in [os_computer_use/config.py]() sets up which providers and models are used for each of the system's three specialized tasks:

1. **vision_model**: For analyzing screenshots and visual elements
2. **action_model**: For determining actions to take
3. **grounding_model**: For locating UI elements

Configuration is straightforward - each model is assigned a provider instance with an optional model name. For example:

```python
vision_model = providers.OpenRouterProvider("qwen-2.5-vl")
action_model = providers.GroqProvider("llama-3.3")
grounding_model = providers.OSAtlasProvider()
```

The configuration file includes multiple commented-out options, making it easy to switch between different providers for testing or comparison purposes.

Sources: [os_computer_use/config.py:1-21]()

## Provider Model Aliases

Many providers implement an `aliases` dictionary that maps friendly model names to the provider-specific identifiers. For example, the `GroqProvider` in [os_computer_use/providers.py:65-71]() defines:

```python
aliases = {
    "llama-3.2": "llama-3.2-90b-vision-preview",
    "llama-3.3": "llama-3.3-70b-versatile",
}
```

This allows users to reference models with consistent names across different providers, even when the actual model identifiers vary between services.

Sources: [os_computer_use/providers.py:65-71](), [os_computer_use/llm_provider.py:37-41]()

---

