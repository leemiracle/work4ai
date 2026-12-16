<!-- source: DeepWiki mcp.deepwiki.com · repo mcp-use/mcp-use · page 6 MCP Protocol Concepts · fetched 2026-11-13 -->

# MCP Protocol Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/chatgpt-apps-flow.mdx](docs/guides/chatgpt-apps-flow.mdx)
- [docs/inspector/debugging-chatgpt-apps.mdx](docs/inspector/debugging-chatgpt-apps.mdx)
- [docs/inspector/index.mdx](docs/inspector/index.mdx)
- [docs/inspector/integration.mdx](docs/inspector/integration.mdx)
- [docs/typescript/api-reference/server/tools.mdx](docs/typescript/api-reference/server/tools.mdx)
- [docs/typescript/getting-started/installation.mdx](docs/typescript/getting-started/installation.mdx)
- [docs/typescript/getting-started/quickstart.mdx](docs/typescript/getting-started/quickstart.mdx)
- [docs/typescript/mcp-apps.mdx](docs/typescript/mcp-apps.mdx)
- [docs/typescript/mcp-apps/apps-sdk-compatibility.mdx](docs/typescript/mcp-apps/apps-sdk-compatibility.mdx)
- [docs/typescript/mcp-apps/quickstart.mdx](docs/typescript/mcp-apps/quickstart.mdx)
- [docs/typescript/mcp-apps/widgets.mdx](docs/typescript/mcp-apps/widgets.mdx)
- [docs/typescript/server/examples.mdx](docs/typescript/server/examples.mdx)
- [docs/typescript/server/index.mdx](docs/typescript/server/index.mdx)
- [libraries/typescript/packages/server/src/config.ts](libraries/typescript/packages/server/src/config.ts)
- [libraries/typescript/packages/server/src/context.ts](libraries/typescript/packages/server/src/context.ts)
- [libraries/typescript/packages/server/src/index.ts](libraries/typescript/packages/server/src/index.ts)
- [libraries/typescript/packages/server/src/logging.ts](libraries/typescript/packages/server/src/logging.ts)
- [libraries/typescript/packages/server/src/server.ts](libraries/typescript/packages/server/src/server.ts)
- [libraries/typescript/packages/server/src/tools.ts](libraries/typescript/packages/server/src/tools.ts)
- [libraries/typescript/packages/server/src/usage.ts](libraries/typescript/packages/server/src/usage.ts)
- [libraries/typescript/packages/server/tests/logging.test.ts](libraries/typescript/packages/server/tests/logging.test.ts)
- [libraries/typescript/packages/server/tests/mcp-server.test.ts](libraries/typescript/packages/server/tests/mcp-server.test.ts)
- [libraries/typescript/packages/server/tests/type-level.test.ts](libraries/typescript/packages/server/tests/type-level.test.ts)
- [libraries/typescript/packages/server/tests/views.test.ts](libraries/typescript/packages/server/tests/views.test.ts)
- [libraries/typescript/packages/server/tsup.config.ts](libraries/typescript/packages/server/tsup.config.ts)

</details>





The Model Context Protocol (MCP) is a standardized protocol for communication between AI applications and context providers. It defines a set of protocol primitives that enable structured, bidirectional communication between clients (typically AI agents) and servers (context/tool providers).

This page provides a conceptual overview of the MCP protocol and its fundamental building blocks. MCP is language-agnostic and the protocol is implemented consistently across both the Python and TypeScript versions of `mcp-use`.

## Core Protocol Primitives

MCP defines five primary primitive types:

- **Tools** - Executable functions with validated schemas that the model decides to call.
- **Resources** - Read-only data sources accessible via URIs (`file://`, `config://`) that the application fetches.
- **Prompts** - Reusable message templates and slash commands for user interactions.
- **Sampling** - Server-initiated LLM requests where a server asks the client to query an LLM.
- **Transport Protocols** - Communication channels including `stdio`, `streamable-http`, `SSE`, and `WebSocket`.

Additionally, the TypeScript implementation extends MCP with:

- **UI Widgets** - Interactive React components (MCP Apps) served alongside MCP tools for interactive UI in hosts like Claude or ChatGPT.

For detailed implementation examples, see the child pages: [Tools](#6.1), [Resources](#6.2), [Prompts](#6.3), [Transport Protocols](#6.4), and [UI Widgets and MCP-UI](#6.5).

Sources: [docs/docs.json:64-71](), [docs/docs.json:149-156]()

## Protocol Architecture

MCP follows a client-server architecture with three primary roles: the **Host** (the AI app), the **Client** (runs inside the host), and the **Server** (exposes capabilities). The protocol uses JSON-RPC 2.0 as its message format.

**MCP Protocol Architecture**
```mermaid
graph TB
    subgraph "Host Application Space"
        MCPAgent["MCPAgent<br/>(orchestrates LLM + tools)"]
        MCPClient["MCPClient<br/>(Python/TypeScript)"]
    end
    
    subgraph "MCP Protocol Layer"
        Initialize["initialize<br/>(handshake)"]
        ListOps["list operations<br/>(tools/resources/prompts)"]
        CallOps["call operations<br/>(tool execution)"]
        ReadOps["read operations<br/>(resource access)"]
        Sampling["sampling/createMessage<br/>(LLM callback)"]
    end
    
    subgraph "Transport Layer"
        Stdio["stdio<br/>StdioConnector"]
        HTTP["streamable-http / SSE<br/>HttpConnector"]
        WebSocket["WebSocket<br/>WebSocketConnector"]
    end
    
    subgraph "Server Space"
        MCPServer["MCPServer<br/>(Python/TypeScript)"]
        ToolHandlers["@server.tool() / server.tool()"]
        ResourceHandlers["@server.resource() / server.resource()"]
        PromptHandlers["@server.prompt() / server.prompt()"]
    end
    
    MCPAgent --> MCPClient
    MCPClient --> Initialize
    MCPClient --> ListOps
    MCPClient --> CallOps
    MCPClient --> ReadOps
    MCPClient --> Sampling
    
    Initialize --> Stdio
    ListOps --> HTTP
    CallOps --> WebSocket
    
    Stdio --> MCPServer
    HTTP --> MCPServer
    WebSocket --> MCPServer
    
    MCPServer --> ToolHandlers
    MCPServer --> ResourceHandlers
    MCPServer --> PromptHandlers
```

Sources: [docs/python/changelog/1_5_0.mdx:22-34](), [libraries/python/pyproject.toml:23-26]()

## MCP Primitive Operations

Each primitive type has associated discovery and execution operations defined by the protocol:

| Primitive | Purpose | Discovery Method | Execution Method | Protocol Messages |
|-----------|---------|------------------|------------------|-------------------|
| **Tools** | Execute functions with validated arguments | `list_tools()` | `call_tool(name, arguments)` | `tools/list`, `tools/call` |
| **Resources** | Access data via URI | `list_resources()` | `read_resource(uri)` | `resources/list`, `resources/read` |
| **Prompts** | Retrieve message templates | `list_prompts()` | `get_prompt(name, arguments)` | `prompts/list`, `prompts/get` |
| **Sampling** | Server requests LLM completion | N/A | `create_message(...)` | `sampling/createMessage` |
| **Notifications**| Real-time one-way updates | N/A | `on_notification` | `notifications/*` |

Sources: [docs/python/changelog/changelog.mdx:17-19](), [docs/python/changelog/1_5_0.mdx:155-161]()

## Protocol Message Flow

MCP uses JSON-RPC 2.0 messages. The protocol defines request-response pairs for operations and notifications for async updates (like list changes). As of version 1.7.0, the Python SDK achieves 100% client conformance.

**Complete Protocol Interaction Sequence**
```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Transport as "Transport<br/>(stdio/HTTP/WS)"
    participant Server as "MCPServer"
    
    Note over Client,Server: 1. Initialization Handshake
    Client->>Transport: initialize request
    Transport->>Server: initialize
    Server-->>Transport: server capabilities & info
    Transport-->>Client: InitializeResult
    
    Note over Client,Server: 2. Capability Discovery
    Client->>Transport: tools/list
    Server-->>Client: tool schemas (Zod/Pydantic)
    
    Note over Client,Server: 3. Tool Execution & Elicitation
    Client->>Transport: tools/call (name, args)
    Server->>Client: elicitation request (needs info)
    Client-->>Server: elicitation result (user input)
    Server-->>Client: CallToolResult
    
    Note over Client,Server: 4. Real-time Notifications
    Server->>Client: notifications/tools/list_changed
    Client->>Server: notifications/roots/list_changed
```

Sources: [docs/python/changelog/changelog.mdx:17-19](), [docs/python/changelog/1_5_0.mdx:158-161]()

## Cross-Language Protocol Implementation

The `mcp-use` framework provides consistent APIs in both Python and TypeScript, abstracting the underlying JSON-RPC communication.

**Python Protocol API (`MCPServer`)**
In Python, primitives are defined using decorators on the `MCPServer` instance, supporting Pydantic for validation.
```python
@server.tool()
def calculate(expression: str) -> float:
    """Evaluate a mathematical expression."""
    return eval(expression)
```
Sources: [docs/python/changelog/1_5_0.mdx:25-40](), [libraries/python/pyproject.toml:27-28]()

**TypeScript Protocol API (`MCPServer`)**
In TypeScript, primitives are defined using configuration objects and Zod schemas. The `MCPServer` class [libraries/typescript/packages/server/src/server.ts:4]() provides methods like `tool()`, `resource()`, and `prompt()` for registration.
```typescript
import { z } from "zod";
import { MCPServer } from "mcp-use"; // [docs/typescript/server/index.mdx:12]()

const server = new MCPServer({
  name: "inventory-server",
  version: "1.0.0",
  description: "Look up products and inventory",
  basePath: "/mcp",
});

export const getTime = server.tool( // [docs/typescript/server/index.mdx:34]()
  {
    name: "get-time",
    description: "Return the current server time",
    inputSchema: z.object({}),
    outputSchema: z.object({ timestamp: z.string() }),
  },
  async () => {
    const data = { timestamp: new Date().toISOString() };
    return {
      content: [{ type: "text", text: data.timestamp }],
      structuredContent: data,
    };
  },
);
```
Sources: [README.md:133-146](), [libraries/typescript/packages/server/README.md:133-146](), [libraries/typescript/packages/server/src/server.ts:4](), [docs/typescript/server/index.mdx:12](), [docs/typescript/server/index.mdx:34]()

## Client Context and Capabilities

The `RequestContext` object [libraries/typescript/packages/server/src/context.ts:147]() provided to tool, resource, and prompt callbacks includes a `client` property [libraries/typescript/packages/server/src/context.ts:184]() that exposes information about the connected client. This includes client capabilities [libraries/typescript/packages/server/src/context.ts:73]() (e.g., `sampling`, `elicitation`, `views`), client info [libraries/typescript/packages/server/src/context.ts:113]() (name, version), and user context [libraries/typescript/packages/server/src/context.ts:128]() (locale, user agent, location). This allows servers to tailor responses based on client features.

For example, a server can check if a client supports UI views using `ctx.client.supportsViews()` [libraries/typescript/packages/server/src/context.ts:143]().

**Client Context and Capabilities**
```mermaid
classDiagram
    direction LR
    class RequestContext {
        +client: RequestClientContext
        +signal: AbortSignal
        +request?: HonoRequestType
        +inputResponses?: ServerContext["mcpReq"]["inputResponses"]
        +requestState: RequestStateAccessor
        +sendNotification(method, params)
    }
    class RequestClientContext {
        +can(capability: string): boolean
        +capabilities(): ClientCapabilities
        +extension(id: string): object | undefined
        +info(): Partial<Implementation>
        +user(): UserContext | undefined
        +supportsViews(): boolean
    }
    class ClientCapabilities {
        +sampling?: object
        +elicitation?: object
        +roots?: object
        +extensions?: object
        +views?: object
    }
    class Implementation {
        +name: string
        +version: string
        +description?: string
    }
    class UserContext {
        +locale?: string
        +userAgent?: string
        +location?: object
        +subject?: string
        +conversationId?: string
        +organizationId?: string
    }

    RequestContext "1" *-- "1" RequestClientContext : has
    RequestClientContext "1" *-- "1" ClientCapabilities : provides
    RequestClientContext "1" *-- "1" Implementation : provides
    RequestClientContext "1" *-- "1" UserContext : provides
```
Sources: [libraries/typescript/packages/server/src/context.ts:147](), [libraries/typescript/packages/server/src/context.ts:184](), [libraries/typescript/packages/server/src/context.ts:73](), [libraries/typescript/packages/server/src/context.ts:113](), [libraries/typescript/packages/server/src/context.ts:128](), [libraries/typescript/packages/server/src/context.ts:143]()

## Sampling: Server-to-Client LLM Requests

Sampling enables MCP tools to request LLM completions during their execution. The `Context` object in the Python SDK provides a `sample()` method to request assistance from the client.

**Sampling Protocol Flow**
```mermaid
sequenceDiagram
    participant Server as "MCPServer"
    participant Client as "MCPClient"
    participant LLM as "LLM (OpenAI/Anthropic)"
    
    Client->>Server: Call tool
    activate Server
    Server->>Client: sampling/createMessage (request completion)
    activate Client
    Client->>LLM: Generate response
    LLM-->>Client: Response text
    Client-->>Server: CreateMessageResult
    deactivate Client
    Server-->>Client: Final tool result
    deactivate Server
```

Sources: [docs/python/changelog/1_5_0.mdx:106-115]()

## Elicitation and User Interaction

Elicitation allows tools to pause execution and request structured information from the user. In the Python SDK, this is handled via `ctx.elicit()`, which supports both Pydantic models and standard dataclasses for schema definition.

Sources: [docs/python/changelog/1_5_0.mdx:118-133]()

## Transport Layer Independence

The protocol is transport-agnostic. `mcp-use` supports several transports:
- **Stdio**: Best for local CLI tools and desktop apps (e.g., Claude Desktop).
- **Streamable HTTP**: The recommended transport for production web services and cloud deployments.
- **SSE (Server-Sent Events)**: Supported for legacy compatibility.
- **WebSocket**: Used for bidirectional communication in high-concurrency environments.

Sources: [docs/python/changelog/1_5_0.mdx:204-229](), [libraries/python/pyproject.toml:25-26]()

## Detailed Primitive Documentation

- **Tools**: Executable actions for the LLM. For details, see [Tools](#6.1).
- **Resources**: Read-only data identified by URIs. For details, see [Resources](#6.2).
- **Prompts**: Structured templates for LLM inputs. For details, see [Prompts](#6.3).
- **Transport Protocols**: Underlying communication channels. For details, see [Transport Protocols](#6.4).
- **UI Widgets**: Interactive React components for MCP Apps. For details, see [UI Widgets and MCP-UI](#6.5).

---

