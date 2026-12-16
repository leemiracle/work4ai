<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 9 Platform Integrations · fetched 2026-11-19 -->

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/discord/app.py](backend/chainlit/discord/app.py)
- [backend/chainlit/slack/app.py](backend/chainlit/slack/app.py)
- [backend/chainlit/teams/app.py](backend/chainlit/teams/app.py)
- [backend/tests/test_teams_adapter.py](backend/tests/test_teams_adapter.py)

</details>



## Purpose and Scope

This document describes how Chainlit integrates with external platforms and protocols to extend conversational AI applications beyond the web UI. Platform integrations enable Chainlit applications to be deployed as bots on messaging platforms (Slack, Discord, Teams) and to connect with external services via the Model Context Protocol (MCP).

For information about authentication with OAuth providers, see [Authentication](#8). For details on the data layer and storage providers, see [Data Layer](#6).

---

## Integration Architecture Overview

Chainlit supports two categories of platform integrations:

| Integration Category | Platforms/Protocols | Deployment Model |
|---------------------|---------------------|------------------|
| **Messaging Platforms** | Slack, Discord, Microsoft Teams | Bot-based, bidirectional messaging |
| **Model Context Protocol** | stdio, SSE, streamable-http transports | Service connection for tool/resource access |

**Sources:** [backend/chainlit/slack/app.py:124-137](), [backend/chainlit/discord/app.py:127-131](), [backend/chainlit/teams/app.py:129-134]()

---

## Platform Integration Lifecycle

The following diagram illustrates how external platform events are bridged into the Chainlit internal execution context.

### Platform Event Flow

```mermaid
graph TB
    subgraph "External Platforms"
        Slack["Slack API / Socket Mode"]
        Discord["Discord Gateway"]
        Teams["Bot Framework"]
    end
    
    subgraph "Platform Emitters (Code Entity Space)"
        SE["SlackEmitter"]
        DE["DiscordEmitter"]
        TE["TeamsEmitter"]
    end

    subgraph "Chainlit Core"
        CC["ChainlitContext"]
        US["user_session"]
        OM["@cl.on_message"]
    end
    
    Slack -->|"AsyncSocketModeHandler"| SE
    Discord -->|"discord.Client"| DE
    Teams -->|"BotFrameworkAdapter"| TE
    
    SE -->|"init_slack_context()"| CC
    DE -->|"init_discord_context()"| CC
    TE -->|"init_teams_context()"| CC
    
    CC -->|"user_session.set()"| US
    US -->|"Trigger"| OM
```

**Sources:** [backend/chainlit/slack/app.py:130-163](), [backend/chainlit/discord/app.py:130-143](), [backend/chainlit/teams/app.py:133-144]()

---

## Messaging Platform Integrations

Chainlit provides built-in support for integrating with popular messaging platforms, allowing Chainlit applications to function as bots. These integrations handle the specifics of each platform's API, message formats, and interactive elements, translating them into Chainlit's internal `Message` and `Step` abstractions. Each platform integration includes a dedicated `Emitter` class responsible for sending Chainlit events back to the respective messaging platform.

For details, see [Messaging Platform Integrations](#9.1).

### Slack Integration

Chainlit uses the `slack_bolt` library to interface with Slack. It provides a `SlackEmitter` [backend/chainlit/slack/app.py:26-40]() that translates Chainlit steps and elements into Slack blocks and files.

*   **Socket Mode:** Uses `AsyncSocketModeHandler` [backend/chainlit/slack/app.py:130-137]() for real-time communication without a public HTTP endpoint.
*   **Feedback:** Supports thumbs up/down via Slack actions [backend/chainlit/slack/app.py:81-110]().
*   **Context:** `init_slack_context` [backend/chainlit/slack/app.py:140-163]() sets up the `ChainlitContext` with the specific `SlackEmitter`.

**Sources:** [backend/chainlit/slack/app.py:9-11](), [backend/chainlit/slack/app.py:147-154]()

### Discord Integration

The Discord integration utilizes `discord.py`. It features a `DiscordEmitter` [backend/chainlit/discord/app.py:59-62]() and a `FeedbackView` [backend/chainlit/discord/app.py:29-57]() for interactive components.

*   **File Handling:** Supports downloading files from Discord [backend/chainlit/discord/app.py:183-203]() and sending elements back as `discord.File` objects [backend/chainlit/discord/app.py:64-94]().
*   **User Mapping:** Maps Discord users to Chainlit `User` objects with a `discord_` prefix [backend/chainlit/discord/app.py:148-171]().

**Sources:** [backend/chainlit/discord/app.py:12-15](), [backend/chainlit/discord/app.py:133-143]()

### Microsoft Teams Integration

Teams integration is built on the `botbuilder` SDK.

*   **Emitter:** `TeamsEmitter` [backend/chainlit/teams/app.py:44-48]() handles message delivery using `TurnContext`.
*   **Interactive Cards:** Uses `HeroCard` and `CardAction` to provide feedback buttons (👍/👎) [backend/chainlit/teams/app.py:98-118]().
*   **File Persistence:** Downloads attachments from Teams and persists them in the Chainlit session [backend/chainlit/teams/app.py:184-210]().
*   **Adapter Settings:** The `BotFrameworkAdapterSettings` [backend/chainlit/teams/app.py:129-133]() can be configured with `TEAMS_APP_ID`, `TEAMS_APP_PASSWORD`, and optionally `TEAMS_APP_TENANT_ID` for multi-tenant applications [backend/tests/test_teams_adapter.py:18-34]().

**Sources:** [backend/chainlit/teams/app.py:16-30](), [backend/chainlit/teams/app.py:136-144](), [backend/tests/test_teams_adapter.py:18-34]()

---

## Model Context Protocol (MCP)

The Model Context Protocol (MCP) allows Chainlit applications to interact with external services that provide tools or resources. This enables Chainlit to extend its capabilities by integrating with custom backend services.

For details, see [Model Context Protocol (MCP)](#9.2).

Chainlit supports three transport types for MCP, defined in `backend/chainlit/mcp.py`:

1.  **stdio:** Facilitates communication with local subprocesses using standard input/output [backend/chainlit/mcp.py:9-14](). Commands are validated against an allowed list configured in `config.features.mcp.stdio.allowed_executables`.
2.  **SSE (Server-Sent Events):** Provides a unidirectional HTTP-based streaming mechanism from the server to the client [backend/chainlit/mcp.py:16-20]().
3.  **streamable-http:** Offers a bidirectional HTTP transport for more complex interactions [backend/chainlit/mcp.py:23-27]().

### MCP Frontend Integration

The frontend provides a UI for managing MCP connections:
*   **AddForm:** `McpAddForm` allows users to input connection details for different protocols.
*   **API Client:** `ExtendedChainlitAPI` includes methods like `connectStreamableHttpMCP` to initiate backend connections.
*   **State:** Connection statuses (connecting, connected, failed) are tracked in the `mcpState` Recoil atom.

### MCP System Diagram

```mermaid
graph LR
    subgraph "Frontend (React)"
        McpButton["McpButton Component"]
        McpAddForm["McpAddForm"]
        API["ExtendedChainlitAPI"]
    end

    subgraph "Backend (Python)"
        MCP_Validator["validate_mcp_command()"]
        StdioConn["StdioMcpConnection"]
        SseConn["SseMcpConnection"]
        HttpConn["HttpMcpConnection"]
    end

    McpButton --> McpAddForm
    McpAddForm --> API
    API -->|"POST /mcp"| MCP_Validator
    MCP_Validator --> StdioConn
    MCP_Validator --> SseConn
    MCP_Validator --> HttpConn
```

**Sources:** [backend/chainlit/mcp.py:9-30]()

---

## Platform Configuration Reference

### Environment Variables

| Variable | Platform | Purpose |
|----------|----------|---------|
| `SLACK_BOT_TOKEN` | Slack | Bot authentication token [backend/chainlit/slack/app.py:125]() |
| `SLACK_WEBSOCKET_TOKEN` | Slack | Token for Socket Mode connections [backend/chainlit/slack/app.py:136]() |
| `DISCORD_BOT_TOKEN` | Discord | Bot authentication token [backend/chainlit/discord/app.py:130]() |
| `TEAMS_APP_ID` | Teams | Microsoft Teams application ID [backend/chainlit/teams/app.py:130]() |
| `TEAMS_APP_PASSWORD` | Teams | Microsoft Teams application password [backend/chainlit/teams/app.py:131]() |
| `TEAMS_APP_TENANT_ID` | Teams | Optional: Tenant ID for single-tenant Teams applications [backend/chainlit/teams/app.py:132]() |

### MCP Connection Schema

```mermaid
classDiagram
    class McpConnection {
        <<Union>>
    }
    class StdioMcpConnection {
        +str name
        +str command
        +list[str] args
        +Literal clientType = "stdio"
    }
    class SseMcpConnection {
        +str name
        +str url
        +dict headers
        +Literal clientType = "sse"
    }
    class HttpMcpConnection {
        +str name
        +str url
        +dict headers
        +Literal clientType = "streamable-http"
    }
    McpConnection <|-- StdioMcpConnection
    McpConnection <|-- SseMcpConnection
    McpConnection <|-- HttpMcpConnection
```

**Sources:** [backend/chainlit/mcp.py:9-30]()

---

