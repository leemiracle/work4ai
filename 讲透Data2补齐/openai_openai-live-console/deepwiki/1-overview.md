<!-- source: DeepWiki mcp.deepwiki.com · repo openai/openai-live-console · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [shared/types.ts](shared/types.ts)

</details>



The OpenAI Live Console is a local-only voice console targeting `gpt-live-1` with a visible Node backend [README.md:1-6](). It allows users to speak with an assistant about a small fictional backpack catalog, observe delegation and read-only tool activity, and receive synthesized speech responses [README.md:1-3](). Credentials and core configurations remain strictly on the local server [README.md:18]().

Sources: [README.md:1-6]()

## Architecture at a Glance

The application splits responsibilities between a browser-based WebRTC client, a local Node server acting as a secure gateway, and upstream OpenAI backends [README.md:42](). The browser handles audio capture and playback over WebRTC while rendering normalized events [README.md:42](). The local Node server manages API credentials, sideband WebSockets, tool permissions, session limits, and cleanup [README.md:42]().

### System Architecture and Code Mapping

```mermaid
graph TD
    BrowserClient["BrowserClient\nclient/session.ts"] -->|WebRTC & WebSocket| HttpServer["HttpServer\nserver/http.ts"]
    HttpServer -->|Session Orchestration| LiveSession["LiveSession\nserver/session.ts"]
    LiveSession -->|Sideband WS & SDK| OpenAIGateway["OpenAIGateway\nserver/openai.ts"]
    LiveSession -->|Tool Catalog| Catalog["Catalog\nserver/catalog.ts"]
    LiveSession -->|Protocol Framing| Protocol["ProtocolLedger\nserver/protocol.ts"]
```

Sources: [README.md:42](), [CONTRIBUTING.md:15-22]()

## Repository Layout

The codebase is organized into client-side UI/WebRTC modules, server-side orchestration and gateway logic, and shared TypeScript type definitions [CONTRIBUTING.md:13-23]().

- `client/`: Contains the React UI components (`client/App.tsx`, `client/state.ts`) and WebRTC session management (`client/session.ts`) [CONTRIBUTING.md:15-16]().
- `server/`: Houses the local Node server handling HTTP security (`server/http.ts`), session orchestration (`server/session.ts`), tool execution (`server/catalog.ts`), protocol message framing (`server/protocol.ts`), and OpenAI SDK integration (`server/openai.ts`) [CONTRIBUTING.md:17-21]().
- `shared/`: Defines shared types like `ConsoleEvent`, `Phase`, and `Mode` (`shared/types.ts`) [CONTRIBUTING.md:22]().

Sources: [CONTRIBUTING.md:13-23]()

## Delegation Modes and Session Lifecycle

The console operates under two distinct delegation modes—*Managed by Live* and *Managed by app*—which dictate how tool calls and responses are coordinated between the upstream model and the local application [README.md:33-40](). 

For full details on configuration, environment setup, and script execution, see [Getting Started](#1.1). For comprehensive coverage of session lifecycle phases, SDP exchange, tool rounds, and operational limits, see [Delegation Modes and Session Lifecycle](#1.2).

### Delegation and Control Flow

```mermaid
graph TD
    UserVoice["UserVoiceInput"] -->|Audio Stream| BrowserSession["client/session.ts"]
    BrowserSession -->|WebRTC Transport| SessionManager["server/session.ts"]
    SessionManager -->|Managed by Live / App| OpenAISDK["server/openai.ts"]
    SessionManager -->|Strict Tool Execution| ProductCatalog["server/catalog.ts"]
```

Sources: [README.md:33-40](), [CONTRIBUTING.md:15-21]()

---

