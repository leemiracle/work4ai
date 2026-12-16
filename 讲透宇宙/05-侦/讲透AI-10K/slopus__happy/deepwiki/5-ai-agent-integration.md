<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 5 AI Agent Integration · fetched 2026-11-19 -->

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/happy-app/sources/components/tools/ToolView.tsx](packages/happy-app/sources/components/tools/ToolView.tsx)
- [packages/happy-cli/src/agent/acp/AcpBackend.ts](packages/happy-cli/src/agent/acp/AcpBackend.ts)
- [packages/happy-cli/src/agent/acp/runAcp.test.ts](packages/happy-cli/src/agent/acp/runAcp.test.ts)
- [packages/happy-cli/src/agent/acp/runAcp.ts](packages/happy-cli/src/agent/acp/runAcp.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.test.ts)
- [packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts](packages/happy-cli/src/agent/acp/sessionConfigMetadata.ts)
- [packages/happy-cli/src/codex/codex.integration.test.ts](packages/happy-cli/src/codex/codex.integration.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.test.ts](packages/happy-cli/src/codex/codexAppServerClient.test.ts)
- [packages/happy-cli/src/codex/codexAppServerClient.ts](packages/happy-cli/src/codex/codexAppServerClient.ts)
- [packages/happy-cli/src/codex/codexAppServerTypes.ts](packages/happy-cli/src/codex/codexAppServerTypes.ts)
- [packages/happy-cli/src/codex/runCodex.ts](packages/happy-cli/src/codex/runCodex.ts)
- [packages/happy-cli/src/openclaw/openclawAuth.test.ts](packages/happy-cli/src/openclaw/openclawAuth.test.ts)

</details>



This document provides an overview of how `happy-cli` integrates with AI coding agent backends: Claude Code, Codex, Gemini, and generic ACP agents. Each agent uses a different subprocess communication model, but all produce `SessionEnvelope` messages that flow through `ApiSessionClient` to the server.

## Agent Integration Overview

| Agent | Backend Flavor | `ApiSessionClient` Send Method | Mapper |
|-------|---------------|-------------------------------|--------|
| Claude Code | `claude` | `sendClaudeSessionMessage()` | `mapClaudeLogMessageToSessionEnvelopes` |
| Codex | `codex` | `sendSessionProtocolMessage()` directly | `mapCodexMcpMessageToSessionEnvelopes` |
| Gemini | `gemini` | `sendAgentMessage('gemini', ...)` | ACP format, app-side rendering |
| Generic ACP | `acp` | `sendAgentMessage(provider, ...)` | ACP format, app-side rendering |

All agents share session creation via `createSessionMetadata()` in [packages/happy-cli/src/utils/createSessionMetadata.ts:1-96](), producing `BackendFlavor`-tagged `Metadata` and `AgentState` objects for session initialization.

Sources: [packages/happy-cli/src/api/apiSession.ts:352-450](), [packages/happy-cli/src/utils/createSessionMetadata.ts:1-96](), [packages/happy-cli/src/codex/runCodex.ts:66-100](), [packages/happy-cli/src/agent/acp/runAcp.ts:101-115]()

## Integration Architecture

**Agent Integration Data Flow**: How each agent backend maps provider-specific events to the unified `SessionEnvelope` stream.

```mermaid
graph TB
    subgraph "Entry Points (happy-cli)"
        RunClaude["runClaude()\nrunClaude.ts"]
        RunCodex["runCodex()\nrunCodex.ts"]
        RunAcp["runAcp()\nrunAcp.ts"]
    end

    subgraph "Agent Subprocess Communication"
        ClaudeLoop["loop()\nclaude/loop.ts\nClaude SDK stream or JSONL"]
        CodexApp["CodexAppServerClient\ncodex/codexAppServerClient.ts\nJSON-RPC 2.0 over STDIO"]
        AcpBackend["AcpBackend\nagent/acp/AcpBackend.ts\nACP over STDIO"]
    end

    subgraph "Message Mappers"
        ClaudeMapper["mapClaudeLogMessageToSessionEnvelopes()\nclaude/utils/sessionProtocolMapper.ts"]
        CodexMapper["mapCodexMcpMessageToSessionEnvelopes()\ncodex/utils/sessionProtocolMapper.ts"]
        AcpFormat["ACPMessageData format\napiSession.ts"]
    end

    subgraph "ApiSessionClient (api/apiSession.ts)"
        SendClaude["sendClaudeSessionMessage()"]
        SendCodex["sendSessionProtocolMessage()"]
        SendAgent["sendAgentMessage(provider, body)"]
        Envelope["SessionEnvelope\n@slopus/happy-wire"]
    end

    SRV["happy-server\n(stores encrypted SessionEnvelopes)"]

    RunClaude --> ClaudeLoop --> ClaudeMapper --> SendClaude --> Envelope
    RunCodex --> CodexApp --> CodexMapper --> SendCodex --> Envelope
    RunAcp --> AcpBackend --> AcpFormat --> SendAgent --> Envelope
    Envelope --> SRV
```

Sources: [packages/happy-cli/src/api/apiSession.ts:352-450](), [packages/happy-cli/src/codex/runCodex.ts:110-132](), [packages/happy-cli/src/codex/codexAppServerClient.ts:1-14](), [packages/happy-cli/src/agent/acp/runAcp.ts:124-228]()

## Common Entry Point Pattern

All agent entry points follow a consistent initialization pattern:

1. **Session Metadata**: Call `createSessionMetadata({ flavor, machineId, startedBy, sandbox })` in [packages/happy-cli/src/utils/createSessionMetadata.ts:101-106]() to produce typed `Metadata` and `AgentState`.
2. **Session Creation**: Generate `sessionTag` with `randomUUID()`, call `api.getOrCreateSession({ tag, metadata, state })` [packages/happy-cli/src/codex/runCodex.ts:101-107]().
3. **Machine Registration**: Read `machineId` from settings, call `api.getOrCreateMachine()` with `initialMachineMetadata` [packages/happy-cli/src/codex/runCodex.ts:84-95]().
4. **Offline Handling**: Use `setupOfflineReconnection()` to create a stub `ApiSessionClient` if the server is unreachable [packages/happy-cli/src/codex/runCodex.ts:117-130]().
5. **Message Queue**: Create `MessageQueue2<EnhancedMode>` with a mode hash function; used to detect when permission mode or model changes require agent restart [packages/happy-cli/src/codex/runCodex.ts:148-151]().
6. **Happy MCP Server**: Start `startHappyServer(session)` to expose the `happy-mcp` HTTP bridge for MCP tools [packages/happy-cli/src/codex/runCodex.ts:20]().
7. **Permission Handlers**: Instantiate agent-specific permission handler (e.g., `CodexPermissionHandler`) [packages/happy-cli/src/codex/runCodex.ts:113]().
8. **RPC Registration**: Register `abort` and `killSession` RPC handlers on `session.rpcHandlerManager` [packages/happy-cli/src/codex/runCodex.ts:26]().

**Session Initialization Sequence**

```mermaid
sequenceDiagram
    participant Entry as "runX() Entry Point"
    participant CSM as "createSessionMetadata()"
    participant API as "ApiClient"
    participant SRV as "happy-server"
    participant ASC as "ApiSessionClient"
    participant MQ as "MessageQueue2"

    Entry->>CSM: "createSessionMetadata({ flavor, machineId, ... })"
    CSM-->>Entry: "{ state: AgentState, metadata: Metadata }"
    Entry->>API: "getOrCreateSession({ tag, metadata, state })"
    API->>SRV: "POST /v1/sessions"
    SRV-->>API: "session or null (offline)"
    alt "Server Online"
        API-->>Entry: "Session object"
        Entry->>ASC: "api.sessionSyncClient(session)"
    else "Server Offline"
        Entry->>ASC: "createOfflineSessionStub()"
        Note over Entry,ASC: "setupOfflineReconnection() handles hot-swap"
    end
    Entry->>API: "getOrCreateMachine({ machineId, metadata })"
    Entry->>MQ: "new MessageQueue2<EnhancedMode>(hashFn)"
    Entry->>ASC: "session.onUserMessage(callback)"
```

Sources: [packages/happy-cli/src/codex/runCodex.ts:84-132](), [packages/happy-cli/src/agent/acp/runAcp.ts:3-17](), [packages/happy-cli/src/api/apiSession.ts:105-227]()

## Message Queue and Mode Boundaries

All agents use `MessageQueue2<EnhancedMode>` to buffer user messages and enforce mode boundaries. When the hash changes between messages, the queue signals `isolate: true` and the agent restarts its session with updated configuration.

`EnhancedMode` fields tracked per agent:

| Agent | Fields in hash | Restart Behavior |
|-------|---------------|-----------------|
| Claude | `permissionMode`, `model`, `fallbackModel`, `customSystemPrompt`, etc. | Kills `claudeProcess`, spawns new subprocess |
| Codex | `permissionMode`, `model` | Calls `client.reconnectAndResumeThread()`, starts new Codex session |
| ACP/Gemini | `permissionMode`, `model` | Creates new `AcpBackend` instance |

Sources: [packages/happy-cli/src/codex/runCodex.ts:148-151](), [packages/happy-cli/src/agent/acp/runAcp.ts:11-12]()

## Protocol-Specific Integration

### Codex Integration

`runCodex()` ([packages/happy-cli/src/codex/runCodex.ts]()) uses `CodexAppServerClient` ([packages/happy-cli/src/codex/codexAppServerClient.ts]()) to drive Codex via the JSON-RPC 2.0 protocol (`codex app-server`). This replaces legacy MCP-based clients to support interactive approvals and mobile routing for `exec:request`, `patch:request`, and `mcp:call`.

For details, see [Session Protocol Mapping](#5.2).

### ACP and Gemini Integration

Gemini and other ACP-compatible agents run through `runAcp()` ([packages/happy-cli/src/agent/acp/runAcp.ts]()) using the `AcpBackend` class, which provides a universal backend implementation over the official `@agentclientprotocol/sdk`.

**ACP Integration Pipeline**

```mermaid
graph TB
    RA["runAcp()\nacp/runAcp.ts"]
    AB["AcpBackend\nagent/acp/AcpBackend.ts"]
    SDK["@agentclientprotocol/sdk\nClientSideConnection"]
    PROC["Agent Child Process\n(opencode, gemini, etc.)"]
    TH["TransportHandler\nagent/transport/*.ts"]
    ASC["ApiSessionClient\nsendAgentMessage()"]
    
    RA -->|"constructs"| AB
    AB -->|"spawns"| PROC
    AB -->|"creates"| SDK
    SDK <---|"ndJSON over STDIO"| PROC
    AB -->|"delegates to"| TH
    AB -->|"maps to"| ASC
```

For details, see [Agent Communication Protocol (ACP)](#5.1).

## Message Normalization

To ensure consistency across various agent outputs (which may use hyphenated or underscored naming conventions), `happy-cli` applies normalization via Zod schemas. This transforms types like `tool-call` to the canonical `tool_use` form before the messages are stored or transmitted.

For details, see [Message Normalization](#5.3).

Sources: [packages/happy-cli/src/agent/acp/runAcp.ts:124-228](), [packages/happy-cli/src/agent/acp/sessionUpdateHandlers.ts:102-109]()

---

