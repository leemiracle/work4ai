<!-- source: DeepWiki mcp.deepwiki.com · repo marimo-team/marimo · page 5 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marimo/_server/ai/config.py](marimo/_server/ai/config.py)
- [marimo/_server/ai/providers.py](marimo/_server/ai/providers.py)
- [marimo/_server/api/endpoints/ai.py](marimo/_server/api/endpoints/ai.py)
- [marimo/_server/models/completion.py](marimo/_server/models/completion.py)
- [tests/_server/ai/test_ai_config.py](tests/_server/ai/test_ai_config.py)
- [tests/_server/ai/test_providers.py](tests/_server/ai/test_providers.py)
- [tests/_server/api/endpoints/test_ai.py](tests/_server/api/endpoints/test_ai.py)

</details>



## Purpose and Scope

This document provides a high-level overview of marimo’s AI capabilities, which unify multiple large language model (LLM) providers through a common abstraction layer. marimo supports OpenAI, Anthropic, Google, Bedrock, custom providers, and more. Key features include interactive chat, code generation and refactoring, inline completions, agent-driven workflows, and AI-powered tool invocation. The architecture enables streaming responses using the Vercel AI SDK format and integrates AI processing seamlessly across backend and frontend layers.

This page is a parent overview linking to detailed child pages that cover providers and streaming (#5.1), chat interface and tools (#5.2), the MCP server (#5.3), and model metadata with AI configuration UI (#5.4).

---

## System Architecture

marimo’s AI integration system consists of several interconnected layers:

- **Configuration Layer**: Contains user and session AI configuration (`AiConfig`), normalized provider config (`AnyProviderConfig`), and model identification (`AiModelId`).
- **API Layer**: HTTP endpoints handle AI completion, chat, inline completions, tool invocation, and Model Context Protocol (MCP) status.
- **Provider Abstraction**: `PydanticProvider` is a generic abstract base class wrapping underlying AI providers (e.g., OpenAIProvider, AnthropicProvider).
- **Message Conversion**: Converts from marimo’s internal message format into provider-specific request formats supporting streaming.
- **Tool System**: Manages AI tools and their invocation across backend, frontend, and MCP tools.
- **Frontend Components**: React components that provide chat UI, AI completion editors, and inline completions integrated into notebook UI.

```mermaid
graph TB
    subgraph "Configuration Layer"
        AiConfig["AiConfig<br/>(from marimo.toml)"]
        AnyProviderConfig["AnyProviderConfig<br/>(Normalizes per-provider config)"]
        ModelId["AiModelId<br/>(provider:model)"]
    end
    
    subgraph "API Layer"
        CompletionEndpoint["/api/ai/completion<br/>ai_completion()"]
        ChatEndpoint["/api/ai/chat<br/>ai_chat()"]
        InlineEndpoint["/api/ai/inline_completion<br/>ai_inline_completion()"]
        ToolEndpoint["/api/ai/invoke_tool<br/>invoke_ai_tool()"]
        MCPStatus["/api/ai/mcp/status<br/>mcp_status()"]
    end
    
    subgraph "Provider Abstraction"
        Factory["get_completion_provider()"]
        BaseProvider["PydanticProvider[ProviderT]<br/>(Abstract Base)"]
        OpenAI["OpenAIProvider"]
        Anthropic["AnthropicProvider"]
        Google["GoogleProvider"]
        Bedrock["BedrockProvider"]
        Custom["CustomProvider"]
    end
    
    subgraph "Message Conversion"
        ConvertAI["convert_to_ai_sdk_messages()"]
        ConvertOpenAI["convert_to_openai_messages()"]
        ConvertAnthropic["convert_to_anthropic_messages()"]
        ConvertGoogle["convert_to_google_messages()"]
    end
    
    subgraph "Tool System"
        ToolManager["ToolManager<br/>get_tool_manager()"]
        ToolDefinition["ToolDefinition"]
        FormToolsets["form_toolsets()"]
        InvokeTool["invoke_ai_tool()"]
    end
    
    AiConfig --> AnyProviderConfig
    AnyProviderConfig --> Factory
    
    CompletionEndpoint --> Factory
    ChatEndpoint --> Factory
    InlineEndpoint --> Factory
    ToolEndpoint --> ToolManager
    
    Factory --> BaseProvider
    BaseProvider --> OpenAI
    BaseProvider --> Anthropic
    BaseProvider --> Google
    BaseProvider --> Bedrock
    BaseProvider --> Custom
    
    OpenAI --> ConvertOpenAI
    Anthropic --> ConvertAnthropic
    Google --> ConvertGoogle
    
    BaseProvider --> FormToolsets
    FormToolsets --> ToolDefinition
    ToolManager --> InvokeTool
    
    CompletionEndpoint -.streaming.-> ConvertAI
    ChatEndpoint -.streaming.-> ConvertAI
```

**Sources:** [marimo/_server/ai/providers.py:1-112](), [marimo/_server/api/endpoints/ai.py:110-222](), [marimo/_ai/_convert.py:10-190](), [marimo/_server/ai/tools/tool_manager.py:30-100]()

---

## Provider Abstraction Layer

marimo abstracts AI providers via a generic abstract base class `PydanticProvider[ProviderT]` that wraps different backend SDKs, allowing consistent interfaces for tasks like completions, chat, and creating agents.

### Provider Class Hierarchy

```mermaid
graph TB
    ABC["ABC + Generic[ProviderT]"]
    PydanticProvider["PydanticProvider[ProviderT]<br/>create_provider()<br/>create_model()<br/>create_agent()<br/>stream_completion()"]
    
    OpenAIProvider["OpenAIProvider<br/>PydanticProvider[PydanticOpenAI]"]
    
    AzureOpenAIProvider["AzureOpenAIProvider<br/>extends OpenAIProvider"]
    
    AnthropicProvider["AnthropicProvider<br/>PydanticProvider[PydanticAnthropic]"]
    
    GoogleProvider["GoogleProvider<br/>PydanticProvider[PydanticGoogle]"]
    
    BedrockProvider["BedrockProvider<br/>PydanticProvider[PydanticBedrock]"]
    
    CustomProvider["CustomProvider<br/>PydanticProvider[Provider[Any]]"]
    
    ABC --> PydanticProvider
    PydanticProvider --> OpenAIProvider
    PydanticProvider --> AnthropicProvider
    PydanticProvider --> GoogleProvider
    PydanticProvider --> BedrockProvider
    PydanticProvider --> CustomProvider
    
    OpenAIProvider --> AzureOpenAIProvider
```

Each provider subclass implements provider-specific message conversions and API calls while exposing a uniform interface.

**Sources:** [marimo/_server/ai/providers.py:130-210, 700-800]()

### Provider Factory and Model Selection

The function `get_completion_provider()` selects the appropriate provider based on the `AiModelId`. Model name prefixes or patterns dictate which provider is instantiated.

| Model Pattern       | Provider Class         |
|---------------------|-----------------------|
| `gpt-*`, `o1-*`     | `OpenAIProvider`      |
| `azure/*`           | `AzureOpenAIProvider` |
| `claude-*`          | `AnthropicProvider`   |
| `gemini-*`          | `GoogleProvider`      |
| `bedrock/*`         | `BedrockProvider`     |
| `<custom>/*`        | `CustomProvider`      |

**Sources:** [marimo/_server/ai/providers.py:700-799](), [marimo/_server/ai/ids.py:1-32]()

---

## Configuration System

AI integration configuration is layered and extensible:

- `AiConfig`: Holds AI-specific config within `marimo.toml`, including global parameters, model selections, and rules.
- `AnyProviderConfig`: Normalizes per-provider config such as API keys, base URLs, SSL verification, client certificates, headers, and available tool declarations.
- Secret resolution can extract values from environment variables or `.env` files.

### Configuration Structure Diagram

```mermaid
graph TB
    MarimoConfig["MarimoConfig"]
    AiConfig["AiConfig<br/>rules: str<br/>max_tokens: int<br/>models: AiModelConfig"]
    
    AiModelConfig["AiModelConfig<br/>chat_model: str<br/>edit_model: str"]
    
    ProviderConfigs["Provider Configs"]
    OpenAiConfig["open_ai: OpenAiConfig"]
    AnthropicConfig["anthropic: AnthropicConfig"]
    
    MarimoConfig --> AiConfig
    AiConfig --> AiModelConfig
    AiConfig --> ProviderConfigs
    ProviderConfigs --> OpenAiConfig
    ProviderConfigs --> AnthropicConfig
```

The config also supports various AI providers like Azure, Ollama, WandB, OpenRouter, and custom gateways, each handled in `AnyProviderConfig` with appropriate secret resolution and fallback.

**Sources:** [marimo/_server/ai/config.py:10-200](), [marimo/_server/api/endpoints/ai.py:94-109]()

---

## API Endpoints

marimo exposes AI capabilities via authenticated HTTP endpoints under `/api/ai/`:

| Endpoint                  | Handler Function         | Description                                  |
|---------------------------|--------------------------|----------------------------------------------|
| `/api/ai/completion`       | `ai_completion()`        | Code generation, insertion, and refactoring |
| `/api/ai/chat`             | `ai_chat()`              | Conversational AI chat interface             |
| `/api/ai/inline_completion`| `ai_inline_completion()` | Inline AI code completion                     |
| `/api/ai/invoke_tool`      | `invoke_ai_tool()`        | Invocation of AI tools                        |
| `/api/ai/mcp/status`       | `mcp_status()`           | Status reporting for MCP server               |

Each endpoint parses request payloads (such as `AiCompletionRequest`, `ChatRequest`), validates session and config, constructs system prompts, resolves provider and model, and streams responses through the provider.

**Sources:** [marimo/_server/api/endpoints/ai.py:110-357]()

---

## Message Conversion System

marimo internally represents chat and completion messages as generic `UIMessage` structures. However, distinct LLM providers expect different message formats in API requests:

- **OpenAI**: Transforms to OpenAI chat completion message format.
- **Anthropic**: Transforms to Claude-like message format.
- **Google**: Converts to Google's chat message format.
- **AI SDK**: Converts streaming data to Vercel AI SDK event streams with partial JSON updates suitable for frontend consumption.

Conversion functions ensure message compatibility for each provider while supporting streaming partial tokens, error fragments, and structured outputs.

---

## Tool Invocation System

marimo integrates an extensible AI tool system including:

- **Backend tools**: Python functions callable from AI requests.
- **Frontend tools**: React/TypeScript components invoked by AI agents.
- **MCP tools**: Notebook-exposed tools accessible over the Model Context Protocol.

The `ToolManager` manages registration and lookup of available tools described by `ToolDefinition` metadata. The AI agent's toolsets enable invocation within prompts or workflow agents.

```mermaid
graph TB
    subgraph "Tool Invocation"
        Agent["PydanticAI Agent"]
        Toolset["FunctionToolset"]
        ToolManager["ToolManager (get_tool_manager())"]
        
        BackendTools["Backend Tools"]
        FrontendTools["Frontend Tools"]
        MCPTools["MCP Tools"]
    end
    
    Agent --> Toolset
    Toolset --> ToolManager
    ToolManager --> BackendTools
    ToolManager --> FrontendTools
    ToolManager --> MCPTools
```

**Sources:** [marimo/_server/ai/tools/tool_manager.py:30-100](), [marimo/_ai/_pydantic_ai_utils.py:120-160]()

---

## System Prompt Construction

Special system prompts steer model behavior for notebook tasks:

- **Notebook cell refactor/insert prompts:** Used in code completions requesting detailed refactoring or insertion with support for custom lint rules.
- **Chat system prompts:** Provide context and persona for conversational AI workflows.
- **Inline completion prompts:** Employ Fill-In-Middle (FIM) tagging to insert code inline between prefix and suffix.

These prompts embed domain knowledge and conventions critical for notebook-aware AI assistance.

**Sources:** [marimo/_server/ai/prompts.py:20-60](), [marimo/_server/ai/prompts.py:100-150](), [marimo/_server/ai/prompts.py:220-260]()

---

## Frontend Integration

AI features are exposed in the notebook frontend via React components and hooks from `@ai-sdk/react` and custom marimo extensions:

| Component             | Description                                                             | Source File and Lines                         |
|-----------------------|-------------------------------------------------------------------------|----------------------------------------------|
| **ChatPanel**         | Chat interface managing message streaming, conversation state           | `frontend/src/components/chat/chat-panel.tsx:1-150` |
| **AiCompletionEditor**| AI-powered code editor supporting staged cells and refactoring view     | `frontend/src/components/editor/ai/ai-completion-editor.tsx:1-150` |
| **AddCellWithAI**     | UI for adding new AI-generated notebook cells with prompt & attachments | `frontend/src/components/editor/ai/add-cell-with-ai.tsx:1-215` |

These components interact with the backend AI API, render streamed partial responses, and manage integration into the reactive notebook state.

---

## Bridging Natural Language Space to Code Entity Space

This diagram illustrates how user input and system architecture bridge from natural language concepts to concrete code entities inside marimo:

```mermaid
graph LR
    NL["Natural Language Space"]
    ProviderFactory["get_completion_provider()"]
    PydanticProvider["PydanticProvider<br/>(ProviderT)"]
    APIEndpoints["API Endpoints<br/>(ai_completion, ai_chat, invoke_ai_tool)"]
    MessageConversion["Message Conversion System<br/>(convert_to_*_messages)"]
    ToolSystem["ToolManager & Tools"]
    FrontendUI["Frontend Components<br/>(ChatPanel, AiCompletionEditor)"]

    NL --> ProviderFactory
    ProviderFactory --> PydanticProvider
    PydanticProvider --> APIEndpoints
    APIEndpoints --> MessageConversion
    APIEndpoints --> ToolSystem
    APIEndpoints --> FrontendUI
```

This view shows natural language inputs entering provider selection, mapped to API endpoints that convert messages, invoke tools, and present AI-generated results in the UI.

---

## Summary

marimo’s AI integration platform features:

- **Unified provider abstraction** supporting multiple AI providers through `PydanticProvider` and a provider factory.
- **Extensible configuration** normalized via `AnyProviderConfig` with environment secret resolution.
- **Robust API endpoints** enabling completions, chat, inline editing, and AI tool invocation.
- **Flexible message conversion** for cross-provider compatibility and streaming support.
- **Agent and tool systems** for powerful extensions and interaction within notebooks.
- **Rich frontend UI integrations** delivering chat, code generation, and AI-assisted editing.
- **The Model Context Protocol (MCP)** allowing external AI clients to interface with notebook tools.

For detailed documentation, visit the specific child pages:

- [AI Providers and Streaming](#5.1)
- [Chat Interface, Agents, and Tool System](#5.2)
- [MCP Server](#5.3)
- [Model Metadata and AI Configuration UI](#5.4)

---

**Sources:**  
[marimo/_server/ai/providers.py:1-140, 700-800](),  
[marimo/_server/api/endpoints/ai.py:110-357](),  
[marimo/_server/ai/config.py:10-200](),  
[marimo/_ai/_convert.py:10-190](),  
[marimo/_server/ai/tools/tool_manager.py:30-100](),  
[marimo/_server/ai/prompts.py:20-60, 100-150, 220-260](),  
[frontend/src/components/chat/chat-panel.tsx:1-150](),  
[frontend/src/components/editor/ai/ai-completion-editor.tsx:1-150](),  
[frontend/src/components/editor/ai/add-cell-with-ai.tsx:1-215]()

---

