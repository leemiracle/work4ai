<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/validate-model/route.ts](app/api/validate-model/route.ts)
- [components/chat-message-display.tsx](components/chat-message-display.tsx)
- [components/model-config-dialog.tsx](components/model-config-dialog.tsx)
- [components/model-selector.tsx](components/model-selector.tsx)
- [docs/shape-libraries/material_design.md](docs/shape-libraries/material_design.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)
- [lib/cached-responses.ts](lib/cached-responses.ts)
- [lib/system-prompts.ts](lib/system-prompts.ts)
- [lib/types/model-config.ts](lib/types/model-config.ts)
- [lib/utils.ts](lib/utils.ts)
- [packages/mcp-server/package.json](packages/mcp-server/package.json)
- [packages/mcp-server/src/history.ts](packages/mcp-server/src/history.ts)
- [packages/mcp-server/src/http-server.ts](packages/mcp-server/src/http-server.ts)
- [packages/mcp-server/src/index.ts](packages/mcp-server/src/index.ts)
- [packages/mcp-server/tsconfig.json](packages/mcp-server/tsconfig.json)
- [tests/unit/ai-providers.test.ts](tests/unit/ai-providers.test.ts)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural patterns used within the `next-ai-draw-io` codebase.

## Diagram & mxGraph Terms

Concepts related to the underlying Draw.io (mxGraph) XML schema and its manipulation.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **mxfile** | The root XML element of a Draw.io file, containing metadata and one or more `diagram` elements. | [packages/mcp-server/src/http-server.ts:57-57]() |
| **mxGraphModel** | The model representing the graph structure, containing a `root` element with all cells. | [packages/mcp-server/src/http-server.ts:57-57]() |
| **mxCell** | The fundamental unit in mxGraph, representing either a vertex (node) or an edge (connector). | [lib/utils.ts:42-49](), [lib/utils.ts:100-114]() |
| **mxGeometry** | An element within an `mxCell` defining its position (x, y) and dimensions (width, height). | [lib/utils.ts:101-114]() |
| **Real Diagram** | A heuristic check to distinguish a diagram with actual content from an empty template based on XML length. | [lib/utils.ts:20-29]() |
| **Minimal Style** | A generation mode that omits colors and complex styling to increase LLM speed and reliability. | [lib/i18n/dictionaries/en.json:48-50](), [lib/i18n/dictionaries/zh.json:48-50]() |

### Diagram State Flow
The following diagram shows how the application transitions between raw XML and a rendered Draw.io state.

**Diagram State Transition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / File Upload"]
    end

    subgraph "Code Entity Space"
        ChatAPI["app/api/chat/route.ts"]
        LLM["AI Provider (e.g., Anthropic/OpenAI)"]
        DiagramContext["contexts/diagram-context.tsx"]
        DrawIO["react-drawio (Embed)"]
        ValidationPipeline["lib/utils.ts (validateAndFixXml)"]

        UserPrompt --> ChatAPI
        ChatAPI --> LLM
        LLM -- "Streaming mxCell XML" --> ChatAPI
        ChatAPI -- "Tool Call: display_diagram" --> DiagramContext
        DiagramContext --> ValidationPipeline
        ValidationPipeline -- "Fixed XML" --> DrawIO
    end
```
Sources: [app/api/chat/route.ts:1-100](), [lib/utils.ts:44-45](), [components/chat-message-display.tsx:191-192]()

## AI SDK & Provider Concepts

Terms related to the Vercel AI SDK integration and multi-provider orchestration.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **AI Provider** | A service (OpenAI, Anthropic, DeepSeek, etc.) that serves LLM requests. | [lib/ai-providers.ts:96-119](), [lib/types/model-config.ts:3-25]() |
| **Client Overrides** | User-provided API keys or Base URLs stored in the browser to bypass server quotas. | [lib/ai-providers.ts:75-93](), [lib/ai-providers.ts:145-157]() |
| **Tool Call** | A structured request from the LLM to execute a specific function (e.g., `display_diagram`). | [components/chat-message-display.tsx:31-31](), [components/chat-message-display.tsx:195-198]() |
| **System Prompt** | The base instructions provided to the AI to define its persona and output constraints. | [lib/system-prompts.ts:1-1]() |
| **Prompt Caching** | Optimization for providers like Anthropic/DeepSeek to reduce latency on repeated prefixes. | [lib/ai-providers.ts:28-35]() |
| **Reasoning Display** | Visualization of "thinking" tokens for models like Claude 3.7 or Gemini 2.5. | [components/chat-message-display.tsx:25-28](), [env.example:18-20]() |
| **ModelConfig** | An interface defining the structure for configuring an AI model, including its ID, provider, and optional settings. | [lib/ai-providers.ts:19-25](), [lib/types/model-config.ts:30-35]() |
| **ProviderConfig** | An interface defining the configuration for an AI provider, including its name, API key, base URL, and associated models. | [lib/types/model-config.ts:38-54]() |
| **FlattenedModel** | A simplified model configuration object used for display in the UI, combining provider and model details. | [lib/types/model-config.ts:65-89]() |

Sources: [lib/ai-providers.ts:1-119](), [lib/types/model-config.ts:120-203](), [lib/ai-providers.ts:19-25](), [lib/types/model-config.ts:30-35](), [lib/types/model-config.ts:38-54](), [lib/types/model-config.ts:65-89]()

## Quota & Security Terms

Concepts related to usage limits and access control.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Access Code** | A shared secret required to use the application, configured via `ACCESS_CODE_LIST`. | [env.example:124-125](), [lib/i18n/dictionaries/en.json:86-88]() |
| **TPM** | Tokens Per Minute; a rate-limiting metric tracked in the quota system. | [lib/i18n/dictionaries/zh.json:193-195](), [lib/i18n/dictionaries/ja.json:193-195]() |
| **SSRF Protection** | Security measures to prevent the server from making requests to internal/private networks via custom base URLs. | [app/api/validate-model/route.ts:59-64](), [lib/ssrf-protection.ts:1-1]() |
| **Daily Request Limit** | The maximum number of chat requests or tokens a single user can use per 24 hours. | [lib/i18n/dictionaries/zh.json:191-192]() |

Sources: [app/api/validate-model/route.ts:59-64](), [env.example:124-125]()

## MCP Protocol Terms

Terms specific to the Model Context Protocol server implementation.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **MCP Server** | A service that exposes diagramming tools to external AI clients like Claude Desktop. | [packages/mcp-server/package.json:1-9]() |
| **Stdio Transport** | The primary communication channel for MCP clients to send JSON-RPC commands to the server. | [packages/mcp-server/src/index.ts:1-1]() |
| **State Store** | An in-memory Map in the MCP server tracking active diagram sessions by `sessionId`. | [packages/mcp-server/src/http-server.ts:100-100]() |
| **Embedded HTTP Server** | A local server used to host the browser preview and handle state synchronization. | [packages/mcp-server/src/http-server.ts:1-6]() |
| **Page Selector** | A mechanism to target a specific page within a multi-page diagram using `page_id`, `page_name`, or `page_index`. | [packages/mcp-server/src/index.ts:106-132]() |

### MCP Communication Architecture
This diagram bridges the MCP Protocol concepts to the specific server implementation files.

**MCP Server Entity Mapping**
```mermaid
graph LR
    subgraph "External Client"
        Claude["Claude Desktop / Cursor"]
    end

    subgraph "MCP Server Package"
        Transport["packages/mcp-server/src/index.ts (Stdio)"]
        HTTP["packages/mcp-server/src/http-server.ts (Port 6002+)"]
        History["packages/mcp-server/src/history.ts"]
        State["stateStore (Map)"]
    end

    subgraph "Browser Space"
        Embed["Localhost Browser Preview"]
    end

    Claude -- "JSON-RPC" --> Transport
    Transport -- "Update State" --> State
    State -- "Poll / GET" --> HTTP
    HTTP -- "Render Diagram" --> Embed
    Embed -- "Push State" --> HTTP
    HTTP -- "Append Version" --> History
```
Sources: [packages/mcp-server/src/index.ts:1-1](), [packages/mcp-server/src/http-server.ts:100-151](), [packages/mcp-server/src/history.ts:1-1]()

## Application Patterns

Specific implementation patterns used throughout the React frontend.

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **Diagram Operation** | A structured update (add/update/delete) applied to specific `cell_id`s in a diagram. | [components/chat-message-display.tsx:48-61](), [lib/utils.ts:4-6]() |
| **Flattened Model** | A unified model configuration object used for the UI dropdown, merging user and server models. | [lib/types/model-config.ts:63-87]() |
| **Validation Card** | A UI component that displays the status of the XML auto-fix or VLM validation pipeline. | [components/chat-message-display.tsx:34-34]() |
| **Dictionary (i18n)** | The localization system using JSON files for multi-language support. | [lib/i18n/dictionaries/en.json:1-1](), [components/chat-message-display.tsx:37-37]() |
| **Model Selector** | A UI component allowing users to choose between different AI models and providers, including server-configured and user-defined options. | [components/model-selector.tsx:69-76]() |
| **Model Config Dialog** | A dialog for managing AI provider and model configurations, including API keys, base URLs, and validation. | [components/model-config-dialog.tsx:108-112]() |

Sources: [components/chat-message-display.tsx:48-61](), [lib/types/model-config.ts:63-87](), [lib/utils.ts:4-6](), [components/model-selector.tsx:69-76](), [components/model-config-dialog.tsx:108-112]()