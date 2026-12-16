# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.nvmrc](.nvmrc)
- [README.md](README.md)
- [package.json](package.json)
- [scripts/doctor.ts](scripts/doctor.ts)

</details>



## Purpose and Scope
This page details the local installation, Node.js version pinning, environment variable configuration, npm script executions, and diagnostic validation required to run the `openai-live-console`. It bridges the user's initial setup actions to the underlying code entities (`scripts/doctor.ts`, `server/config.ts`, `server/index.ts`, and Vite build configuration) that enforce these settings.

Sources: [README.md:1-82](), [package.json:1-39]()

---

## 1. Node.js Version Pinning and Environment Installation
The application mandates Node.js version `24.15.0`. This constraint is enforced both in the repository root configuration and within package metadata.

* `.nvmrc` specifies the exact runtime version [file:.nvmrc:1-1]().
* `package.json` declares the engine compatibility range `">=24.15.0 <25"` [file:package.json:7-9]().

To install dependencies and prepare the environment locally:
```sh
nvm install
nvm use
npm ci
cp .env.example .env
```
`npm ci` ensures a deterministic install from `package-lock.json`, while copying `.env.example` sets up the template for local environment variables.

### Diagram: Installation and Runtime Bootstrapping Flow
```mermaid
graph TD
  A["UserEnvironment"] -->|"nvm use"| B[".nvmrc"]
  B -->|"Validates Node v24.15.0"| C["package.json"]
  C -->|"npm ci"| D["node_modules"]
  D -->|"npm run dev"| E["server/index.ts"]
  
  subgraph "Code Entities"
    B
    C
    E
  end
```
Sources: [README.md:9-16](), [.nvmrc:1-1](), [package.json:1-39]()

---

## 2. Environment Configuration
The backend requires configuration through environment variables. The server reads these via `server/config.ts` using Node's built-in `--env-file-if-exists=.env` flag [file:package.json:11](). Never prefix any configuration key with `VITE_`, as these variables must remain strictly server-side [README.md:18]().

| Setting | Default | Scope | Description |
| :--- | :--- | :--- | :--- |
| `OPENAI_API_KEY` | Empty | Server environment only | OpenAI API credentials [README.md:46-48]() |
| `OPENAI_BACKEND_MODEL` | `gpt-5.4-mini` | Responses backend | Responses-compatible model enabled for project [README.md:46-49]() |
| `MAX_SESSION_SECONDS` | `180` | Session guard | Integer range from 30 to 600 seconds [README.md:46-50]() |
| `PORT` | `3000` | Loopback network | Loopback binding port; host is locked to `127.0.0.1` [README.md:46-51]() |

The `.env.example` file defines these parameters with empty defaults [file:.env.example:1-12]().

Sources: [README.md:44-52](), [.env.example:1-11](), [package.json:10-13]()

---

## 3. NPM Scripts and Build Tooling
The `package.json` file defines standard lifecycle scripts for development, type-checking, building, and diagnostics [file:package.json:10-19]().

```json
  "scripts": {
    "dev": "node --use-env-proxy --env-file-if-exists=.env server/index.ts",
    "build": "vite build",
    "start": "node --use-env-proxy --env-file-if-exists=.env server/index.ts --production",
    "typecheck": "tsc --noEmit",
    "check": "npm run format:check && npm run typecheck && npm run build",
    "doctor": "node --use-env-proxy --env-file-if-exists=.env scripts/doctor.ts",
    "format": "prettier --write .",
    "format:check": "prettier --check ."
  }
```

* `npm run dev`: Boots the development server (`server/index.ts`) with hot module reloading and environment variables loaded from `.env`.
* `npm run build`: Compiles the React frontend via Vite (`vite build`) into production static assets.
* `npm start`: Runs the server in production mode (`--production`), serving the prebuilt frontend assets from disk.
* `npm run typecheck`: Runs the TypeScript compiler (`tsc --noEmit`) to verify type safety without outputting compiled files.
* `npm run check`: Executes formatting checks, type checking, and a full production build sequence without invoking any external API calls [README.md:62]().
* `npm run doctor`: Executes `scripts/doctor.ts` to validate API key connectivity and model metadata accessibility.

Sources: [package.json:10-19](), [README.md:61-66]()

---

## 4. First-Run Walkthrough and Diagnostics (`npm run doctor`)
Before launching the server for interactive sessions, run the diagnostic script to verify environment connectivity [README.md:21]().

```sh
npm run doctor
```

### Diagnostic Execution Flow
The diagnostic script `scripts/doctor.ts` performs the following checks:
1. Loads settings via `settingsFromEnv()` [file:scripts/doctor.ts:1-6](), verifying that `OPENAI_API_KEY` is populated [file:scripts/doctor.ts:7-10]().
2. Instantiates an OpenAI SDK client wrapper using `createGateway(settings)` [file:scripts/doctor.ts:2-11]().
3. Iterates through the models (`MODEL` and `settings.backendModel`) and queries `client.models.retrieve(model)` [file:scripts/doctor.ts:12-14]().
4. If any call fails, it wraps the exception using `publicError(error)` and logs the failure action before exiting with code `1` [file:scripts/doctor.ts:16-20]().

*Note*: `npm run doctor` only reads model metadata. It does *not* create a live WebRTC session, perform audio tests, or test sideband transport [README.md:31](), [scripts/doctor.ts:22-24]().

### Diagram: Diagnostic Verification Architecture
```mermaid
graph TD
  A["scripts/doctor.ts"] -->|"Calls settingsFromEnv"| B["server/config.ts"]
  B -->|"Provides API Key & Model"| C["scripts/doctor.ts"]
  C -->|"Calls createGateway"| D["server/openai.ts"]
  D -->|"Retrieves MODEL metadata"| E["OpenAI API Client"]
  E -->|"Success / Error"| F["publicError() in server/errors.ts"]
  F -->|"Console Output & Exit Code"| G["Terminal Output"]

  subgraph "Code Entities"
    B
    D
    F
  end
```
Sources: [scripts/doctor.ts:1-25](), [README.md:31]()

---

## 5. Launching the Local Console
Once diagnostics pass, start the local development server:

```sh
npm run dev
```

1. Navigate to **`http://127.0.0.1:3000`** in a modern desktop browser [README.md:25](). The host must strictly be loopback (`127.0.0.1`); alternate hosts or cross-origin requests are rejected by the server's security middleware [README.md:25]().
2. Click **Start conversation** and allow microphone permissions in the browser [README.md:25]().
3. Speak or test a prompt such as:
   > "Find me a backpack for a weekend trip under 120 dollars." [README.md:27]()
4. Verify that the tool invocation returns the fictional **Sample Backpack B** priced at **$95** [README.md:29]().
5. Click **End conversation** when finished, and wait for a confirmed socket closure before closing the browser tab [README.md:29]().

Sources: [README.md:20-30]()

---

# Page: Delegation Modes and Session Lifecycle

# Delegation Modes and Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/session.ts](client/session.ts)
- [server/session.ts](server/session.ts)

</details>



## Purpose and Scope

This page provides an end-to-end technical breakdown of session orchestration, delegation modes, and lifecycle management within the OpenAI Live Console. It details how the browser client (`client/session.ts`) and the local Node backend (`server/session.ts`) coordinate to establish WebRTC connections, exchange SDP offers and answers, bind sideband WebSocket adapters, execute tool rounds, and enforce operational limits.

Sources: [`README.md:1-83`(), `client/session.ts:1-173`(), `server/session.ts:1-189`()]

---

## 1. Delegation Modes Architecture

The application supports two distinct delegation modes determining how context and tool execution are partitioned between the OpenAI Live backend and the local application backend (`server/session.ts`).

| Mode | Live Owns | This Application Owns |
| :--- | :--- | :--- |
| **Managed by Live** | Supplies context directly to the configured Responses backend | Validates and executes read-only tool calls (`server/catalog.ts`), then submits results back |
| **Managed by app** | Requests a backend handoff via the sideband channel | Builds context, calls Responses backend, runs the bounded tool loop, and returns the final result |

Both modes operate over the same three-product fictional catalog and apply identical read-only permission boundaries. Neither mode permits shell command execution, order placement, or customer account modifications.

### Delegation Data Flow and Code Mapping

The following diagram bridges natural language concepts to the concrete code entities handling session establishment, sideband communication, and tool execution.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5_1["User Speech / Intent"] --> sub5_2["WebRTC Audio Stream"]

    sub6["Code Entity Space"]
    sub6_1["Browser Client"] -->| "client/session.ts:BrowserSession.start()" | sub6_2["Local Node Server"]
    sub6_2 -->| "server/session.ts:LiveSession.start()" | sub6_3["OpenAI Gateway OpenAI SDK"]
    sub6_3 -->| "gateway.create()" | sub6_4["Live Backend gpt-live-1"]
    sub6_4 -->| "gateway.attach()" | sub6_5["Sideband WebSocket Adapter"]
    sub6_5 -->| "receive()" | sub6_6["TranscriptLedger & Tool Loop"]
    sub6_6 -->| "server/catalog.ts:executeTool()" | sub6_7["Fictional Sample Catalog"]
```

Sources: [`README.md:33-41`(), `client/session.ts:52-110`(), `server/session.ts:27-146`(), `server/catalog.ts:1-50`()]

---

## 2. Session Initialization and SDP Exchange

A conversation begins when the user triggers the start action in the browser UI, initializing an instance of `BrowserSession` [client/session.ts:52-110]() which coordinates with the backend API route.

```mermaid
graph TD
    A["Browser Start Action"] -->| "POST /api/session" | B["Server HTTP Layer server/http.ts"]
    B -->| "Instantiates LiveSession" | C["LiveSession server/session.ts"]
    C -->| "sessionConfiguration()" | D["OpenAI Gateway server/openai.ts"]
    D -->| "SDK Create Call" | E["Upstream Live API gpt-live-1"]
    E -->| "Returns SDP Answer & Upstream ID" | C
    C -->| "gateway.attach()" | F["Sideband WebSocket Connected"]
    F -->| "Emits 'ready' event" | G["BrowserSession activates WebRTC tracks"]
```

### Key Initialization Steps

1. **SDP Generation & Offer**: The browser creates an `RTCPeerConnection`, establishes an `oai-events` data channel (`client/session.ts:116`), gathers ICE candidates (`client/session.ts:17-34`), and sends the local SDP offer to the backend.
2. **Gateway Session Creation**: `LiveSession.start(sdp)` (`server/session.ts:84-146`) constructs session configuration payloads via `sessionConfiguration()` (`server/protocol.ts`) and invokes `gateway.create()` (`server/openai.ts`).
3. **Sideband Attachment**: Once the upstream session ID is acquired, `gateway.attach()` binds a WebSocket adapter (`server/openai.ts`) to receive out-of-band events and tool calls.
4. **Readiness and Activation**: The server emits a `ready` event (`server/session.ts:114-119`), allowing `BrowserSession` to enable audio tracks and transition the UI phase to `live` (`client/session.ts:87-93`).

Sources: [`client/session.ts:17-173`(), `server/session.ts:84-146`(), `server/protocol.ts:1-50`()]

---

## 3. Sideband Attachment and Protocol Framing

The sideband connection acts as the primary out-of-band communication channel between the OpenAI Live backend and the local Node server.

* **WebSocket Adapter**: Managed via `server/openai.ts`, the sideband handles asynchronous control events, tool invocation payloads, and session telemetry.
* **Event Deduplication & Routing**: `LiveSession` tracks seen events using an internal `Set<string>` and updates the `TranscriptLedger` (`server/session.ts:39-40`). Incoming wire events (`WireEvent`) are framed and processed through bound function outputs and commentary appends (`server/protocol.ts:1-50`).
* **Error Propagation**: Disconnections or malformed frames on the sideband trigger immediate termination routines to prevent orphaned billing or dangling WebSocket connections (`server/session.ts:99-105`).

Sources: [`server/session.ts:34-105`(), `server/protocol.ts:1-50`(), `server/openai.ts:1-100`()]

---

## 4. Delegation, Tool Rounds, and Execution Lifecycle

When the model triggers a function call (e.g., searching the fictional product catalog), the request is intercepted by the server backend and validated against strict permission constraints.

```mermaid
graph TD
    A["Sideband Tool Call Event"] -->| "server/session.ts receive()" | B["Validate Tool Permission"]
    B -->| "Read-only Check" | C["server/catalog.ts executeTool()"]
    C -->| "search_catalog / get_product" | D["Bounded Function Output"]
    D -->| "Check Round & Call Limits" | E{{"Within Limits?"}}
    E -->| "Yes" | F["Submit Result to Responses Backend"]
    E -->| "No" | G["Abort Tool Round / Emit Error"]
```

### Operational Guardrails & Limits

To prevent infinite loops, excessive API consumption, and runaway execution costs, `LiveSession` enforces strict constants defined in `server/session.ts:19-21`:

* `MAX_DELEGATIONS = 8`: Maximum number of delegations permitted per session.
* `MAX_TOOL_CALLS = 24`: Cumulative ceiling for unique tool executions.
* `MAX_TOOL_ROUNDS = 3`: Maximum recursive tool-call rounds per delegation.

Tool execution is delegated strictly to the read-only functions defined in `server/catalog.ts`, ensuring that inputs are validated and payloads remain bounded.

Sources: [`server/session.ts:19-21`(), `server/session.ts:27-189`(), `server/catalog.ts:1-60`()]

---

## 5. Session Finalization, Teardown, and Cleanup

The session lifecycle terminates via explicit user action, time-limit expiration, or connection loss.

```mermaid
graph TD
    A["Termination Trigger"] -->| "User Stop / Timeout / Socket Loss" | B["LiveSession.stop() / finish()"]
    B -->| "Clear Timers & Intervals" | C["lifetime & heartbeat cleared"]
    C -->| "Gateway Hangup" | D["gateway.hangup(upstreamId)"]
    D -->| "Close Sideband Socket" | E["sideband.close()"]
    E -->| "Resolve Terminal Promise" | F["Emit 'closed' Event with Usage Stats"]
```

### Teardown and Cleanup Implementation

1. **Timer Expiration**: The session lifetime timer (`MAX_SESSION_SECONDS`) and the heartbeat interval monitor connection health (`server/session.ts:120-127`). If connection heartbeats fail for over 15 seconds, `stop()` is invoked automatically.
2. **Upstream Hangup**: `gateway.hangup()` ensures the remote OpenAI Live session is explicitly terminated, halting billing and resource allocation (`server/session.ts:139`).
3. **Usage Accounting**: Final usage statistics (`seconds`, `inputTokens`, `outputTokens`) are gathered, published, and resolved via the `done` promise in `LiveSession` (`server/session.ts:64-66`, `182-188`).

Sources: [`server/session.ts:54-146`(), `server/session.ts:182-188`(), `client/session.ts:130-170`()]

---

# Page: Server Backend

# Server Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [server/config.ts](server/config.ts)
- [server/index.ts](server/index.ts)

</details>



The server backend is a local-only Node.js service running on loopback (`127.0.0.1`), responsible for hosting the frontend application, managing secure WebRTC and WebSocket signaling with OpenAI's `gpt-live-1` and Responses backends, enforcing local ownership constraints, and orchestrating tool execution and session lifecycles.

For details on configuration loading, environment validation, and default settings, see [OpenAI Gateway and Sideband](#2.3).

```mermaid
graph TD
    Client["Browser Client"] -->|"HTTP/WS Requests"| HttpApp["createHttpApp() in server/http.ts"]
    HttpApp -->|"Config & Settings"| Config["settingsFromEnv() in server/config.ts"]
    HttpApp -->|"Session Lifecycle"| LiveSession["LiveSession in server/session.ts"]
    LiveSession -->|"Protocol Framing"| Protocol["TranscriptLedger in server/protocol.ts"]
    LiveSession -->|"Tool Catalog"| Catalog["search_catalog() in server/catalog.ts"]
    LiveSession -->|"OpenAI SDK / WebRTC"| Gateway["createGateway() in server/openai.ts"]
```
Sources: [server/index.ts:6-17](), [server/config.ts:9-31](), [server/http.ts](), [server/session.ts](), [server/openai.ts]()

---

## HTTP/WebSocket Layer and Local Security

The HTTP and WebSocket entrypoints handle local routing, loopback binding restrictions, strict Host and Origin validation, session cookies, CSRF protection, and body size limits. The server binds exclusively to `127.0.0.1` to prevent external network exposure.

For detailed documentation on route handlers, session ownership models, body size limits, rate limiting, and graceful shutdown behavior, see [HTTP/WebSocket Layer and Local Security](#2.1).

Sources: [server/index.ts:8-103](), [server/config.ts:21-22]()

---

## Session Orchestration

Active sessions are managed through the `LiveSession` state container, which handles event deduplication, tool-call bookkeeping, heartbeats, lifetime timeout guards, and usage accounting. It enforces strict limits such as `MAX_DELEGATIONS`, `MAX_TOOL_CALLS`, and `MAX_TOOL_ROUNDS`.

For comprehensive details on session state fields, stop/finish paths, and operational limits, see [Session Orchestration (server/session.ts)](#2.2).

### Protocol and Event Wire Format

Protocol message construction, session configuration payloads, `BACKEND_INSTRUCTIONS`, the `TranscriptLedger`, bounded function outputs, and commentary appends are handled by protocol framing utilities.

For implementation details on wire event formatting and record helpers, see [Protocol and Event Wire Format](#2.2.1).

Sources: [server/session.ts](), [server/protocol.ts]()

### Catalog and Tool Execution

The server implements a fictional product catalog containing read-only tools (`search_catalog`, `get_product`). It enforces strict argument validation, payload size limits, and a read-only permission model.

For full descriptions of tool definitions and argument validation logic, see [Catalog and Tool Execution](#2.2.2).

Sources: [server/catalog.ts]()

```mermaid
graph TD
    Session["LiveSession in server/session.ts"] -->|"Builds Payload"| Protocol["TranscriptLedger in server/protocol.ts"]
    Protocol -->|"Validates Arguments"| Catalog["search_catalog() in server/catalog.ts"]
    Catalog -->|"Returns Bounded Result"| Session
```
Sources: [server/session.ts](), [server/protocol.ts](), [server/catalog.ts]()

---

## OpenAI Gateway and Sideband

The OpenAI gateway encapsulates the official SDK wrappers, Live session creation and termination, sideband WebSocket adapters, and Responses backend calls configured with `store:false`.

For deep dives into SDK wrapping, sideband communication, and settings validation via `settingsFromEnv()`, see [OpenAI Gateway and Sideband](#2.3).

Sources: [server/openai.ts:1-35](), [server/config.ts:1-31]()

---

# Page: HTTP/WebSocket Layer and Local Security

# HTTP/WebSocket Layer and Local Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/errors.ts](server/errors.ts)
- [server/http.ts](server/http.ts)
- [server/index.ts](server/index.ts)

</details>



The purpose and scope of this page is to detail the implementation of the local Node server HTTP and WebSocket transport layer (`server/http.ts` and `server/index.ts`), security enforcement mechanisms (loopback binding, Host and Origin validation, session cookies, CSRF tokens, request body size limits), owner/session ownership models, and the graceful shutdown lifecycle.

---

## Server Initialization and Binding

The local server initializes via `server/index.ts`, loading runtime environment variables through `settingsFromEnv()` and instantiating the gateway and HTTP application [server/index.ts:6-17](). 

To ensure strict local-only exposure, the HTTP server binds explicitly to the loopback interface (`127.0.0.1`) rather than `0.0.0.0` [server/index.ts:82](). Depending on whether `--production` is passed, the server either configures Vite in middleware mode for local development or serves pre-built static assets from the `dist` directory [server/index.ts:29-81]().

```mermaid
title "Server Initialization and Transport Setup"
graph TD
    A["Environment Settings\nsettingsFromEnv()"] --> B["Create Gateway\ncreateGateway()"]
    B --> C["Create HTTP App\ncreateHttpApp()"]
    C --> D{{"Production Mode?"}}
    D -->|No| E["Vite Dev Middleware\ncreateViteServer()"]
    D -->|Yes| F["Static File Server\ndist/index.html"]
    E --> G["Server Listen\nserver.listen(port, 127.0.0.1)"]
    F --> G
```
Sources: `server/index.ts`

---

## Local Security Enforcement: Host and Origin Validation

The `guard` function inside `server/http.ts` enforces strict local-only execution constraints to prevent DNS rebinding and cross-site request forgery attacks from external domains [server/http.ts:90-103](). 

Every incoming request is validated against:
1. **Expected Host Header**: Must match the host derived from `settings.origin` [server/http.ts:92]().
2. **Loopback Remote Address**: `req.socket.remoteAddress` must be explicitly equal to `127.0.0.1` or `::ffff:127.0.0.1` [server/http.ts:93-94]().
3. **Origin Check**: If an `Origin` header is present, or if the request is a state mutation (`mutation = true`), the origin must precisely match `settings.origin` [server/http.ts:96-101]().
4. **Fetch Site Policy**: Rejects requests where `sec-fetch-site` is set to `cross-site` [server/http.ts:100]().

Violations throw a `SampleError` with status codes `421` (`local_only`) or `403` (`origin_rejected`) [server/http.ts:95,102]().

```mermaid
title "Security Guard Validation Pipeline"
graph TD
    A["Incoming Request\nhttp.IncomingMessage"] --> B{{"Host Header == Expected Host?"}}
    B -->|No| C["Throw SampleError 421\nlocal_only"]
    B -->|Yes| D{{"Remote Address == 127.0.0.1?"}}
    D -->|No| C
    D -->|Yes| E{{"Origin matches settings.origin\nor Sec-Fetch-Site is cross-site?"}}
    E -->|Yes| F["Throw SampleError 403\norigin_rejected"]
    E -->|No| G["Pass Security Validation"]
```
Sources: `server/http.ts`

---

## Session Cookies and CSRF Protection

The server implements a stateful ownership model using cryptographically secure cookies and custom request headers. 

- **Session Cookie (`live_console`)**: When a client requests `/api/config`, a unique 32-byte hex ID is generated and set as an `HttpOnly`, `SameSite=Strict`, `Path=/api` cookie with a 30-minute max-age [server/http.ts:135-153]().
- **Owner Record**: The server maintains an in-memory `owners` map tracking active sessions, associated CSRF tokens, expiration timestamps, and active operation sets [server/http.ts:10-15,80]().
- **CSRF Token (`x-console-csrf`)**: For all mutating `POST` requests, the client must provide the `x-console-csrf` header matching the owner's stored token [server/http.ts:163-173](). Validation uses constant-time comparison (`timingSafeEqual`) to prevent timing attacks [server/http.ts:2,19-23,167]().
- **Garbage Collection**: A background interval (`gc`) runs every 60 seconds to purge expired owner sessions that have no active operations [server/http.ts:85-88]().

Sources: `server/http.ts`

---

## Request Body Parsing and Payload Limits

To protect the server against denial-of-service vectors via memory exhaustion, JSON body parsing is strictly bounded [server/http.ts:37-70]().

- **Content-Type Enforcement**: Requests must specify `application/json`, otherwise a `415` (`json_required`) error is thrown [server/http.ts:38-39]().
- **Size Limit**: Cumulative chunk sizes are monitored during data streaming. If the body exceeds **128 KiB**, the request stream is paused and a `413` (`body_too_large`) error is returned [server/http.ts:50-55]().
- **JSON Validation**: Parsed payloads must evaluate to a valid, non-null JSON object (arrays are rejected) [server/http.ts:58-64]().

Sources: `server/http.ts`

---

## Graceful Shutdown Sequence

When the server receives a termination signal (`SIGINT` or `SIGTERM`), it executes a controlled shutdown sequence via `shutdown()` in `server/index.ts` [server/index.ts:87-103]().

```mermaid
title "Graceful Shutdown Control Flow"
graph TD
    A["SIGINT / SIGTERM Signal"] --> B["shutdown() invoked"]
    B --> C["Set stopping = true"]
    C --> D["app.dispose()\nClose Active Live Sessions"]
    D --> E["closeVite()\nClose Vite Dev Server"]
    E --> F["app.server.close()\nStop Accepting New Connections"]
    F --> G["app.server.closeIdleConnections()"]
    G --> H{{"Timeout Reached (1s)?"}}
    H -->|Yes| I["app.server.closeAllConnections()"]
    H -->|No| J["Process Exit (0)"]
    I --> J
```
Sources: `server/index.ts`, `server/http.ts`

---

## HTTP Security Headers

Every HTTP response served by `createHttpApp` and `server/index.ts` is hardened with security headers [server/http.ts:118-126](), [server/index.ts:18-21]():

* `X-Content-Type-Options: nosniff`
* `X-Frame-Options: DENY`
* `Referrer-Policy: no-referrer`
* `Cross-Origin-Resource-Policy: same-origin`
* `Cache-Control: no-store`
* `Permissions-Policy: microphone=(self), camera=(), geolocation=(), payment=(), speaker-selection=(self)`
* `Content-Security-Policy`: Restricts script, style, image, connect, and media sources to self/local endpoints with strict framing and base-uri restrictions [server/index.ts:19-21]().

Sources: `server/http.ts`, `server/index.ts`

---

# Page: Session Orchestration (server/session.ts)

# Session Orchestration (server/session.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/protocol.ts](server/protocol.ts)
- [server/session.ts](server/session.ts)

</details>



## Purpose and Scope

This page documents session orchestration in the OpenAI Live Console backend, anchored by the `LiveSession` class in `server/session.ts`. The orchestration layer manages the complete lifecycle of a real-time voice and data session between a browser client and the upstream OpenAI Live gateway. It handles WebRTC session negotiation, sideband event routing, rate and resource guardrails, usage accounting, heartbeat monitoring, and graceful teardown.

For detailed breakdowns of wire serialization, transcripts, and tool execution, see the child pages:
- [Protocol and Event Wire Format](#2.2.1)
- [Catalog and Tool Execution](#2.2.2)

---

## 1. LiveSession State Fields and Operational Constants

The `LiveSession` class (`[server/session.ts:27-73]()`) maintains comprehensive internal bookkeeping to track connection states, message uniqueness, delegation quotas, and active responses. Operational limits are enforced at the module scope to protect against runaway resource consumption and infinite agent loops (`[server/session.ts:19-21]()`).

```typescript
const MAX_DELEGATIONS = 8;
const MAX_TOOL_CALLS = 24;
const MAX_TOOL_ROUNDS = 3;
```

State fields include maps for active tool rounds (`rounds`), pending function outputs (`pending`), tracking sets for seen events (`seenEvents`), and asynchronous execution control primitives like `AbortController` and job queues (`[server/session.ts:34-66]()`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace:SessionStateContainer"] --> code5["CodeEntitySpace:LiveSession"]
    code5 --> f1["id:randomUUID()"]
    code5 --> f2["seenEvents:Set<string>"]
    code5 --> f3["delegations:Set<string>"]
    code5 --> f4["calls:Set<string>"]
    code5 --> f5["rounds:Map<string,number>"]
    code5 --> f6["pending:Map<string,FunctionOutput[]>"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `[server/session.ts:19-66]()`*

---

## 2. Session Lifecycle, Heartbeats, and Timers

A session transitions through initialization, active operation, and terminal phases. The `start(sdp: string)` method initializes the upstream Live session via the `Gateway` interface, attaches a sideband WebSocket adapter, and sets up session lifetime guards (`[server/session.ts:84-146]()`).

Heartbeats are maintained via a periodic interval timer that validates client activity against `lastHeartbeat` timestamps, automatically terminating sessions if the browser connection drops (`[server/session.ts:124-127]()`). Similarly, a lifetime timer bounds total session duration based on `maxSessionSeconds` configuration (`[server/session.ts:120-123]()`).

```mermaid
graph TD
    sub6["NaturalLanguageSpace:LifecycleAndHeartbeat"] --> code6["CodeEntitySpace:LiveSession"]
    code6 --> m1["LiveSession.start(sdp)"]
    m1 --> m2["Gateway.create()"]
    m2 --> m3["Gateway.attach()"]
    m3 --> m4["setTimeout(lifetime)"]
    m3 --> m5["setInterval(heartbeat)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `[server/session.ts:84-146]()`*

---

## 3. Delegation and Tool-Call Bookkeeping

When operating in `responses` mode, the orchestrator handles delegation flows where the Live model delegates queries to a secondary backend model equipped with domain-specific tools. To prevent resource exhaustion, the orchestrator strictly tracks delegation counts, tool calls per session, and tool execution rounds per delegation branch, bounded by `MAX_DELEGATIONS`, `MAX_TOOL_CALLS`, and `MAX_TOOL_ROUNDS` (`[server/session.ts:19-21]()`).

For information on how tool definitions and argument validation are implemented, see [Catalog and Tool Execution](#2.2.2).

*Sources: `[server/session.ts:19-21]()`, `[server/session.ts:27-73]()`*

---

## 4. Usage Accounting and Termination

The orchestrator accumulates billing and usage telemetry throughout the session, tracking elapsed `seconds`, `inputTokens`, and `outputTokens` (`[server/session.ts:55-57]()`). Usage events are periodically published to the client via `publishUsage()` (`[server/session.ts:182-188]()`). 

The session cleanup path (`stop()` and `finish()`) ensures all underlying timers are cleared, sideband connections are gracefully closed, upstream resources are released via `gateway.hangup()`, and terminal promises (`done`) are resolved with the final state event (`[server/session.ts:62-66]`, `[server/session.ts:138-141]()`).

*Sources: `[server/session.ts:55-66]`, `[server/session.ts:138-141]`, `[server/session.ts:182-188]()`*

---

## 5. Related Child Pages

- **Protocol and Event Wire Format ([Protocol and Event Wire Format](#2.2.1))**: Details `server/protocol.ts`, including session configuration payloads, `BACKEND_INSTRUCTIONS`, `TranscriptLedger`, bounded function outputs, and commentary appends.
- **Catalog and Tool Execution ([Catalog and Tool Execution](#2.2.2))**: Details `server/catalog.ts`, covering the fictional product catalog, strict tool definitions (`search_catalog`, `get_product`), argument validation, payload size limits, and the read-only permission model.

---

# Page: Protocol and Event Wire Format

# Protocol and Event Wire Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/protocol.ts](server/protocol.ts)
- [shared/types.ts](shared/types.ts)

</details>



## Purpose and Scope
This page details the protocol framing and wire format utilities defined in `server/protocol.ts`. It covers session configuration payloads, system instructions (`FRONTEND_INSTRUCTIONS` and `BACKEND_INSTRUCTIONS`), the `TranscriptLedger` for tracking conversations, bounded function output constraints, commentary chunking appends, and foundational `WireEvent` record helpers.

Sources: `server/protocol.ts:1-135]()`, `shared/types.ts:1-53]()`

---

## Session Configuration and Constants
The module establishes core model constants and instruction templates that dictate how the voice model and backend interpret conversations [server/protocol.ts:11-24](). 

- `MODEL`: Fixed to `'gpt-live-1'` [server/protocol.ts:11]().
- `FRONTEND_INSTRUCTIONS`: Directs the voice model to act as a friendly catalog guide, keeping replies brief and delegating product queries to the backend [server/protocol.ts:14-18]().
- `BACKEND_INSTRUCTIONS`: Directs the backend model to use read-only tools strictly for product facts and prices without executing purchases [server/protocol.ts:19-24]().

The `sessionConfiguration(mode, backendModel)` function constructs the initial setup payload sent to the OpenAI Live API, toggling delegation strategies between `responses` and `client` modes [server/protocol.ts:34-60]().

```mermaid
graph TD
    subcode["Natural_Language_Space"]
    nc1["UserVoiceQuery"] --> nc2["FRONTEND_INSTRUCTIONS"]
    nc2 --> nc3["BACKEND_INSTRUCTIONS"]

    subcode2["Code_Entity_Space"]
    ce1["sessionConfiguration"] --> ce2["MODEL:gpt-live-1"]
    ce1 --> ce3["delegation:responses"]
    ce3 --> ce4["toolDefinitions"]

    nc2 -.-> ce2
    nc3 -.-> ce4

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:11-60]()`

---

## Wire Events and Record Helpers
To maintain type safety and consistency across WebSocket and DataChannel transmissions, `server/protocol.ts` provides structural helpers:

- `WireEvent`: Represents an arbitrary object intersecting with a mandatory `type` string property [server/protocol.ts:5]().
- `record(value)`: Safely casts unknown values into standard `Record<string, unknown>` dictionaries, falling back to empty objects for arrays or primitives [server/protocol.ts:26-30]().
- `event(type, fields)`: Instantiates a `WireEvent` injected with a unique `event_id` prefixed by `event_` via `randomUUID()` [server/protocol.ts:31-33]().

Sources: `server/protocol.ts:5-33]()`

---

## Bounded Function Outputs
Tool outputs returned by catalog queries are strictly bounded to prevent buffer overflows over the WebSocket connection. The system enforces limits via `MAX_TOOL_BATCH_BYTES` (30 KiB) and `MAX_TOOL_BATCH_ITEMS` (128 items) [server/protocol.ts:12-13]().

The `boundFunctionOutputs(outputs)` function evaluates a batch of `FunctionOutput` objects [server/protocol.ts:64-96](). If the total serialized byte length exceeds `MAX_TOOL_BATCH_BYTES`, it iteratively truncates individual output strings using a binary search approach, appending a truncation warning message (`[Result truncated to fit the tool-result buffer.]`) while ensuring metadata boundaries are respected [server/protocol.ts:64-96]().

```mermaid
graph TD
    A["boundFunctionOutputs"] --> B{"Length > MAX_TOOL_BATCH_ITEMS?"}
    B -- Yes --> C["Throw Error: Too many tool outputs"]
    B -- No --> D{"ByteLength <= MAX_TOOL_BATCH_BYTES?"}
    D -- Yes --> E["Return outputs unmodified"]
    D -- No --> F["Binary search character slicing"]
    F --> G["Append truncation suffix"]
    G --> H["Return bounded outputs"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:6-10](), server/protocol.ts:12-13](), server/protocol.ts:64-96]()`

---

## Commentary Appends
When the assistant generates commentary during delegations, text is sliced into manageable segments using `commentaryAppends(delegationId, text)` [server/protocol.ts:98-114](). 

Each resulting chunk is constrained to a conservative bound of 400 UTF-8 bytes to fit token limits and emitted as individual `session.commentary.append` wire events [server/protocol.ts:98-114]().

Sources: `server/protocol.ts:98-114]()`

---

## TranscriptLedger
The `TranscriptLedger` class records conversation fragments (user and assistant spoken text with timestamps) to maintain short-term context [server/protocol.ts:116-135]().

### Key Methods and Properties
- `fragments`: Internal array storing fragment records (`id`, `role`, `text`, `startMs`) [server/protocol.ts:117]()
- `seen`: A `Set<string>` used to deduplicate incoming fragments by ID [server/protocol.ts:118]()
- `add(id, role, text, startMs)`: Appends a fragment if valid and unseen, purging older entries if the fragment count exceeds 256 or accumulated text length exceeds 12,000 characters [server/protocol.ts:119-128]()
- `context()`: Sorts active fragments chronologically by timestamp and serializes them into a formatted transcript string [server/protocol.ts:129-134]()

```mermaid
graph TD
    subcode["Natural_Language_Space"]
    nl1["SpokenUtterance"] --> nl2["TranscriptFragment"]

    subcode2["Code_Entity_Space"]
    ce1["TranscriptLedger.add"] --> ce2["seen:Set<string>"]
    ce1 --> ce3["fragments:Array"]
    ce3 --> ce4["TranscriptLedger.context"]

    nl2 -.-> ce1

    classDef default stroke:#000,fill:#fff;
```
Sources: `server/protocol.ts:116-135]()`

---

# Page: Catalog and Tool Execution

# Catalog and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/catalog.ts](server/catalog.ts)

</details>



## Purpose and Scope
This section documents `server/catalog.ts`, which implements an isolated, fictional product catalog and the execution engine for strict function tools (`search_catalog` and `get_product`). It enforces rigid argument validation, payload size constraints, and a read-only permission model that prevents any external transactions or mutations.

Sources: [server/catalog.ts:1-108]()

---

## Fictional Product Catalog Data Model
The catalog contains static, hardcoded sample data representing lightweight travel gear (`products`). There are no database dependencies, customer records, or ordering systems attached to this module.

```typescript
export const products = [
  {
    id: 'sample-backpack-a',
    name: 'Sample Backpack A',
    price: 65,
    liters: 18,
    useCases: ['commute', 'hike'],
    details: 'A light daypack with a water-resistant shell and a 13-inch laptop sleeve.',
  },
  // ...
] as const;
```

Each product entry tracks identifiers, pricing in USD, capacity in liters, supported use cases, and descriptions.

Sources: [server/catalog.ts:5-30]()

---

## Strict Tool Definitions
The OpenAI assistant interacts with the catalog via strictly validated function declarations (`toolDefinitions`). Both tools mandate `strict: true` and set `additionalProperties: false` to ensure the model conforms precisely to the defined schemas.

| Tool Name | Description | Parameters |
| :--- | :--- | :--- |
| `search_catalog` | Search the fictional backpack catalog by use case and max price. | `use_case` (enum: `commute`, `weekend`, `hike`), `max_price` (`number`, min: `0`, max: `1000`) [server/catalog.ts:39-47]() |
| `get_product` | Read specifications for one fictional product using its exact ID. | `id` (enum matching all `products[].id`) [server/catalog.ts:55-60]() |

Sources: [server/catalog.ts:32-62]()

---

## Payload Size Limits and Argument Parsing
Before evaluating tool arguments, the server enforces strict safety checks:
1. **Payload Size Limit:** Incoming raw JSON strings must not exceed `2048` bytes (`Buffer.byteLength(raw) > 2048`), throwing a sample limit error if breached [server/catalog.ts:74]().
2. **Object Structure Validation:** The helper function `object(value: unknown)` ensures that parsed JSON evaluates to a non-null, non-array JavaScript object [server/catalog.ts:64-68]().

Sources: [server/catalog.ts:64-75]()

---

## Tool Execution Engine (`executeTool`)
The `executeTool` function processes tool execution requests sent by the model. It routes execution based on the tool `name`, validating arguments and returning structured responses tagged with a `fictional_sample_catalog` source and `USD` currency.

```
Diagram: Natural Language Space to Code Entity Space for Tool Execution
```
```mermaid
graph TD
    A["User Natural Language Query"] --> B["OpenAI Model Intent"]
    B --> C["FunctionTool: search_catalog / get_product"]
    C --> D["server/protocol.ts Wire Event"]
    D --> E["server/catalog.ts:executeTool()"]
    E --> F{"Check Payload Size <= 2048B"}
    F -- "Exceeded" --> G["Throw Tool Arguments Exceed Limit Error"]
    F -- "Valid" --> H["object() JSON Parse & Check"]
    H --> I{"Tool Name Match"}
    I -- "search_catalog" --> J["Validate use_case & max_price Types/Ranges"]
    I -- "get_product" --> K["Validate id against products array"]
    J --> L["Filter products[] Array"]
    K --> M["Find product by id"]
    L --> N["Return JSON Result Object"]
    M --> N
```
Sources: [server/catalog.ts:70-108]()

---

## Validation and Error Handling Architecture

```
Diagram: Validation Flow and Error Handling
```
```mermaid
graph TD
    subcode["server/catalog.ts"]
        direction TB
        Input["raw: string"] --> CheckSize["Buffer.byteLength(raw) > 2048?"]
        CheckSize -- Yes --> ErrSize["Throw: 'Tool arguments exceed the sample limit.'"]
        CheckSize -- No --> Parse["JSON.parse(raw)"]
        Parse --> ValidateObj["object(value)"]
        ValidateObj --> Route{"name"}
        Route -- "search_catalog" --> CheckKeys["Sort & check keys: 'max_price,use_case'"]
        CheckKeys --> CheckTypes["Validate number range & enum match"]
        CheckTypes -- Fail --> ErrArgs["Throw validation error"]
        Route -- "get_product" --> CheckId["Check keys === 'id' & string type"]
        CheckId --> FindProd["products.find()"]
        FindProd -- NotFound --> ErrId["Throw: 'Unknown catalog ID.'"]
        Route -- Default --> ErrTool["Throw: 'This sample does not authorize that tool.'"]
    end
```
Sources: [server/catalog.ts:70-108]()

---

# Page: OpenAI Gateway and Sideband

# OpenAI Gateway and Sideband

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/config.ts](server/config.ts)
- [server/errors.ts](server/errors.ts)
- [server/openai.ts](server/openai.ts)

</details>



## Purpose and Scope

This page covers the technical implementation of `server/openai.ts` and `server/config.ts`. It details how the local Node backend wraps the OpenAI SDK, validates environment configuration, creates and tears down WebRTC-backed Live sessions, and maintains the sideband WebSocket adapter for real-time control events.

---

## 1. Configuration Validation (`server/config.ts`)

The server validates its runtime configuration during initialization using `settingsFromEnv()`. It enforces strict boundaries on environment variables to ensure secure local execution and correct API parameterization.

| Setting | Environment Variable | Default | Validation Rules |
| :--- | :--- | :--- | :--- |
| `apiKey` | `OPENAI_API_KEY` | `''` | Trimmed string. |
| `backendModel` | `OPENAI_BACKEND_MODEL` | `'gpt-5.4-mini'` | Must match regex `/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}$/` [server/config.ts:19-20](). |
| `port` | `PORT` | `3000` | Integer between `1024` and `65535` [server/config.ts:17](). |
| `origin` | `HOST` / `PORT` | `http://127.0.0.1:3000` | Local loopback enforcement: `HOST` must be unset or `127.0.0.1` [server/config.ts:21-22](). |
| `maxSessionSeconds` | `MAX_SESSION_SECONDS` | `180` | Integer between `30` and `600` [server/config.ts:28](). |
| `closeTimeoutMs` | — | `20000` | Hardcoded internal timeout [server/config.ts:29](). |

```typescript
// Conceptual Flow of settingsFromEnv()
env -> integer/regex validators -> Settings object
```

Sources: [server/config.ts:1-31]()

---

## 2. SDK Wrapping and The Gateway Interface (`server/openai.ts`)

Because the released OpenAI SDK may not yet feature native typed bindings for the Live API endpoints, `server/openai.ts` implements a custom `Gateway` interface using the SDK's low-level `client.post()` method [server/openai.ts:17-22, 25-26]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["ConfigValidator"] --> B["OpenAIGateway"]
      B --> C["LiveSessionCreation"]
      B --> D["SidebandWebSocketAdapter"]
    end
    subgraph "CodeEntitySpace"
      E["server/config.ts:settingsFromEnv"] --> F["server/openai.ts:createGateway"]
      F --> G["server/openai.ts:Gateway.create"]
      F --> H["server/openai.ts:Gateway.attach"]
    end
    A === E
    B === F
    C === G
    D === H
```

Sources: [server/openai.ts:17-33]()

---

## 3. Live Session Creation and Hangup

The gateway handles WebRTC session establishment by posting session payloads and SDP offers to the OpenAI backend endpoint `/live/sessions` [server/openai.ts:36-39]().

### Session Creation Flow (`Gateway.create`)
1. **Request Dispatch**: Sends session configurations and browser SDP to `client.post<CreatedSession>('/live/sessions', { body: { session, transport: { type: 'webrtc', sdp } } })` [server/openai.ts:36-39]().
2. **Response Validation**: Verifies that the returned payload contains a valid session `id` and a WebRTC transport structure whose SDP begins with `v=0` [server/openai.ts:40-45]().
3. **Error Recovery**: If validation fails but a session ID was returned, a cleanup request is dispatched to `/live/sessions/{id}/hangup` before throwing an `Error` [server/openai.ts:47-52]().

### Session Hangup (`Gateway.hangup`)
Terminates an active session by issuing a POST request to `/live/sessions/{id}/hangup` with a strict 5-second timeout [server/openai.ts:105-107]().

```mermaid
graph TD
    Start["ClientRequest"] --> Post["client.post /live/sessions"]
    Post --> Validate{"Valid Response & SDP?"}
    Validate -- No --> Cleanup["client.post /hangup"]
    Cleanup --> ThrowErr["Throw Invalid Session Error"]
    Validate -- Yes --> ReturnCreated["Return CreatedSession"]
    
    subgraph "Code References"
      Post --> S1["server/openai.ts:36"]
      Validate --> S2["server/openai.ts:40"]
      Cleanup --> S3["server/openai.ts:48"]
    end
```

Sources: [server/openai.ts:36-54, 105-107]()

---

## 4. Sideband WebSocket Adapter

The sideband adapter establishes a parallel WebSocket connection to receive asynchronous events and dispatch control messages outside the WebRTC data channel.

### Attachment and Lifecycle (`Gateway.attach`)
* **Endpoint**: Connects to `wss://api.openai.com/v1/live/sessions/{id}/attach` [server/openai.ts:64-65]().
* **Authentication**: Passes the server API key via `Authorization: Bearer <apiKey>` headers [server/openai.ts:67]().
* **Proxy Support**: Integrates `proxy-from-env` and `https-proxy-agent` to honor environment proxy configurations for HTTP(S) proxy setups [server/openai.ts:59-62, 68]().
* **Payload Limits**: Enforces a maximum payload limit (`maxPayload`) of 1 MB [server/openai.ts:70]().
* **Message Routing**: Parses incoming binary/text frames via `record(JSON.parse(...))` and forwards validated `WireEvent` structures to `onEvent` [server/openai.ts:73-80]().

```mermaid
graph TD
    Attach["Gateway.attach"] --> InitWS["WebSocket wss://api.openai.com/..."]
    InitWS --> Handshake["Handshake & Auth Bearer"]
    Handshake --> OpenEvent["Socket 'open' event"]
    OpenEvent --> ReturnSideband["Resolve SidebandHandle"]
    ReturnSideband --> SendFunc["Sideband.send(WireEvent)"]
    ReturnSideband --> CloseFunc["Sideband.close()"]
    
    subgraph "Code References"
      Attach --> C1["server/openai.ts:55"]
      InitWS --> C2["server/openai.ts:64"]
      SendFunc --> C3["server/openai.ts:84"]
      CloseFunc --> C4["server/openai.ts:88"]
    end
```

Sources: [server/openai.ts:55-104]()

---

## 5. Responses Backend Calls and Error Handling Context

While the primary voice transport relies on WebRTC and sideband WebSockets, failures encountered during gateway operations are intercepted and translated into client-facing console events via error-mapping utilities [server/errors.ts:15-74]().

* **API Key Rejections (`401`)**: Mapped to `authentication_failed` [server/errors.ts:21-27]().
* **Missing Live Access (`live_api_access_denied`)**: Mapped to project access error actions [server/errors.ts:28-34]().
* **Quota Exhaustion (`429` / `insufficient_quota`)**: Mapped to `quota_exhausted` with billing guidance [server/errors.ts:46-53]().

Sources: [server/errors.ts:1-74]()

---

# Page: Browser Client

# Browser Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/App.tsx](client/App.tsx)
- [client/main.tsx](client/main.tsx)
- [index.html](index.html)

</details>



The browser client is a React and Vite single-page application responsible for rendering the user interface, managing local audio input/output devices, handling WebRTC peer connections, and synchronizing real-time event streams with the local Node backend. 

```mermaid
graph TD
    sub-graph-html["HTML Entrypoint"]
    IndexHTML["index.html"] --> MainTSX["client/main.tsx"]

    sub-graph-react["React Application"]
    MainTSX --> AppTSX["client/App.tsx"]
    AppTSX --> StateTS["client/state.ts"]
    AppTSX --> SessionTS["client/session.ts"]

    sub-graph-styling["Styling"]
    MainTSX --> StylesCSS["client/styles.css"]

    style IndexHTML fill:none,stroke:#333,stroke-width:2px
    style MainTSX fill:none,stroke:#333,stroke-width:2px
    style AppTSX fill:none,stroke:#333,stroke-width:2px
    style StateTS fill:none,stroke:#333,stroke-width:2px
    style SessionTS fill:none,stroke:#333,stroke-width:2px
    style StylesCSS fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Frontend Architecture Mapping Natural Language Concepts to Code Entities*

Sources: `client/App.tsx:1-175`, `client/main.tsx:1-6`, `index.html:1-17`

---

## 3.1 BrowserSession and WebRTC Transport

The transport layer coordinates the WebRTC peer connection, WebRTC data channels, ICE gathering phases, and local audio device enumeration. It interacts with the local server to exchange Session Description Protocol (SDP) offers and maintains CSRF-authenticated connections. 

For complete technical details on peer connection lifecycle, microphone and speaker routing, audio level metering, heartbeats, and session teardown, see [BrowserSession and WebRTC Transport](#3.1).

Sources: `client/App.tsx:74-116`

---

## 3.2 UI and State Management

The user interface layer is built around `App` and powered by a reducer-based state management pattern. It normalizes incoming console events, maintains transcript histories, tracks tool activities, and reflects session phases (`idle`, `connecting`, `live`, `closing`, `closed`, `incomplete`, `error`).

```mermaid
graph TD
    Server["LocalNodeServer"] -->|"ConsoleEvent /api/config"| AppComp["App() client/App.tsx"]
    AppComp -->|"dispatch(ConsoleEvent)"| Reducer["reduceEvent() client/state.ts"]
    Reducer -->|"ViewState"| UI["UI Rendering"]
    AppComp -->|"BrowserSession API"| Session["BrowserSession client/session.ts"]

    style Server fill:none,stroke:#333,stroke-width:2px
    style AppComp fill:none,stroke:#333,stroke-width:2px
    style Reducer fill:none,stroke:#333,stroke-width:2px
    style UI fill:none,stroke:#333,stroke-width:2px
    style Session fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Event Flow and State Reduction Mapping*

For complete technical details on component composition, reducer state shapes, styling conventions, and the entrypoint configuration, see [UI and State Management](#3.2).

Sources: `client/App.tsx:1-175`, `client/main.tsx:1-6`, `index.html:1-17`

---

# Page: BrowserSession and WebRTC Transport

# BrowserSession and WebRTC Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/session.ts](client/session.ts)
- [shared/types.ts](shared/types.ts)

</details>



This page details the implementation of `BrowserSession` and the WebRTC transport layer within the OpenAI Live Console frontend. It covers peer connection orchestration, data channel messaging, ICE gathering, media device management, audio level metering, CSRF-authenticated HTTP operations, session phase transitions, and teardown logic.

Sources: `client/session.ts`, `shared/types.ts`

---

## 1. Session Lifecycle and Phase Architecture

The browser client tracks session progression through a discrete set of states defined by the `Phase` type. The `BrowserSession` class manages these transitions alongside generation counters to prevent race conditions during rapid start and stop actions.

```mermaid
graph TD
    subgraph "Natural Language Space: Session Lifecycle"
      A["Idle State"] -->|"BrowserSession.start()"| B["Connecting State"]
      B -->|"activate()"| C["Live State"]
      C -->|"BrowserSession.stop()"| D["Closing State"]
      D -->|"Terminal Event"| E["Closed State"]
    end
    subgraph "Code Entity Space"
      F["BrowserSession.constructor()"] --> G["BrowserSession.start()"]
      G --> H["waitForIce()"]
      H --> I["BrowserSession.activate()"]
      I --> J["BrowserSession.stop()"]
      J --> K["BrowserSession.dispose()"]
    end
    A -.-> F
    B -.-> G
    C -.-> I
    D -.-> J
    E -.-> K
```

Sources: `client/session.ts:52-110`, `shared/types.ts:1-3`

---

## 2. Peer Connection and Data Channel Setup

When a session starts, `BrowserSession.start()` initializes an `RTCPeerConnection` instance and creates an RTCDataChannel named `oai-events` for out-of-band control signaling.

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["BrowserSession.start()"] --> B["RTCPeerConnection"]
      B --> C["RTCPeerConnection.createDataChannel('oai-events')"]
      C --> D["RTCDataChannel.onmessage"]
      C --> E["RTCDataChannel.onclose"]
      B --> F["RTCPeerConnection.onconnectionstatechange"]
      B --> G["RTCPeerConnection.ontrack"]
    end
```

The data channel processes incoming string messages up to 64 KB (`message.data.length > 65536`), parsing JSON payloads to handle control events such as `session.started`, `session.closed`, and `error`. Connection state changes on the peer monitor for dropouts, triggering automatic termination if the connection fails or disconnects for more than 5 seconds.

Sources: `client/session.ts:95-172`

---

## 3. ICE Gathering and SDP Exchange

To establish media and data channels with the local backend or remote gateway, ICE candidates must be gathered. The `waitForIce` helper function monitors the `icegatheringstatechange` event on the `RTCPeerConnection`.

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["waitForIce()"] --> B{"peer.iceGatheringState"}
      B -->|complete| C["Resolve Promise"]
      B -->|gathering| D["Add icegatheringstatechange Listener"]
      D --> E["Set 10s Timeout Timer"]
      E --> F{"State Becomes complete?"}
      F -->|Yes| G["Clear Timer & Resolve"]
      F -->|No Timeout| H["Reject with Timeout Error"]
    end
```

Sources: `client/session.ts:17-34`

---

## 4. CSRF-Authenticated HTTP Requests

All control requests dispatched to the local Node backend are wrapped by the `request` utility function. This ensures that the session CSRF token (`X-Console-Csrf`) is attached to every operation, with credentials set to `same-origin` and a strict 45-second timeout via `AbortSignal.timeout`.

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["request()"] --> B["fetch(path, options)"]
      B --> C["X-Console-Csrf Header Added"]
      B --> D["credentials: 'same-origin'"]
      B --> E["AbortSignal.timeout(45000)"]
      B --> F{"response.ok?"}
      F -->|Yes| G["Return JSON Result"]
      F -->|No| H["Throw Error with Action/Code"]
    end
```

Sources: `client/session.ts:35-50`

---

## 5. Microphone, Speaker, and Audio Metering

Audio input is acquired via `navigator.mediaDevices.getUserMedia`, while remote audio tracks received via `ontrack` are assigned to an `HTMLAudioElement`. 

```mermaid
graph TD
    subgraph "Natural Language Space: Audio Pipeline"
      A["Microphone Input"] --> B["MediaStreamAudioSourceNode"]
      B --> C["AudioContext Metering Loop"]
      C --> D["Level Callback Update"]
      E["Remote Track"] --> F["HTMLAudioElement"]
    end
    subgraph "Code Entity Space"
      G["BrowserSession.start()"] --> H["navigator.mediaDevices.getUserMedia()"]
      F -.-> I["BrowserSession.ontrack"]
      C -.-> J["Callbacks.level()"]
    end
```

Sources: `client/session.ts:95-173`

---

## 6. Teardown and Resource Cleanup

When a session concludes—either via user action, server termination, or page unload—`BrowserSession.stop()` and `BrowserSession.dispose()` release all active WebRTC connections, audio contexts, data channels, and event listeners.

```mermaid
graph TD
    subgraph "Code Entity Space"
      A["BrowserSession.stop()"] --> B["Close RTCDataChannel"]
      A --> C["Close RTCPeerConnection"]
      A --> D["Stop MediaStream Tracks"]
      A --> E["Close AudioContext"]
      F["BrowserSession.dispose()"] --> G["Remove pagehide Listener"]
      F --> A
    end
```

Sources: `client/session.ts:76-82`

---

# Page: UI and State Management

# UI and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/App.tsx](client/App.tsx)
- [client/main.tsx](client/main.tsx)
- [client/state.ts](client/state.ts)
- [client/styles.css](client/styles.css)
- [index.html](index.html)

</details>



This section details the browser frontend architecture of the OpenAI Live Console, built with React, Vite, and custom CSS. It covers the entrypoint configuration, the core React component structure (`client/App.tsx`), the immutable state reducer and data models (`client/state.ts`), and the application styling and design system (`client/styles.css`).

## 1. Application Entrypoint and DOM Mounting

The browser application initializes from a static HTML shell containing a root mount element (`index.html:14-14`). The TypeScript entrypoint `client/main.tsx` loads React DOM client APIs to render the root `App` component into the DOM container alongside the global stylesheet (`client/main.tsx:1-5`).

```mermaid
title "DOM Mounting Flow"
graph TD
  A["index.html:14-14"] -->|"Elements"| B["client/main.tsx:1-1"]
  B -->|"createRoot"| C["client/main.tsx:5-5"]
  C -->|"Renders App"| D["client/App.tsx:27-27"]
  C -->|"Loads Styles"| E["client/styles.css:1-3"]
```

Sources: `index.html:1-17`, `client/main.tsx:1-6`, `client/styles.css:1-3`

## 2. Component Structure and Lifecycle (`client/App.tsx`)

The `App` component (`client/App.tsx:27-556`) serves as the central orchestrator for UI rendering, device enumeration, session lifecycle management, and event handling. 

### Core State and Hooks
`App` manages state using React hooks:
- `config`: Fetched asynchronously from `/api/config` using `fetch` with same-origin credentials (`client/App.tsx:28`, `client/App.tsx:82-87`).
- `phase`: Tracks session phases such as `idle`, `connecting`, `live`, `closing`, `closed`, `incomplete`, and `error` (`client/App.tsx:8-16`, `client/App.tsx:29`).
- `mode`: Switches between `'responses'` ("Managed by Live") and `'client'` ("Managed by app") delegation modes (`client/App.tsx:7`, `client/App.tsx:30`).
- `view`: Managed via `useReducer`, processing incoming `ConsoleEvent` updates or reset commands through `reduceEvent` (`client/App.tsx:31-36`).
- `session`: A `useRef` container holding the active `BrowserSession` instance (`client/App.tsx:51`).

```mermaid
title "App Component Architecture and Event Loop"
graph TD
  A["client/App.tsx:27-36"] -->|"Calls useReducer"| B["client/state.ts:emptyState"]
  A -->|"Dispatches ConsoleEvent"| C["client/state.ts:reduceEvent"]
  C -->|"Updates ViewState"| A
  A -->|"Instantiates"| D["client/session.ts:BrowserSession"]
  D -->|"Callbacks: phase, event, level"| A
```

Sources: `client/App.tsx:1-116`, `client/state.ts:22-32`, `client/state.ts:33-108`

## 3. Normalized State Shape and Reducer (`client/state.ts`)

The state store defined in `client/state.ts` maintains a normalized view of transcripts, active tool delegations, token counts, and session metadata (`client/state.ts:11-21`).

### State Interfaces
- `Activity`: Represents a tool delegation or backend execution thread containing an `id`, `mode`, `status` (`running`, `completed`, `failed`), `detail`, `text`, and nested tool payloads (`client/state.ts:3-10`).
- `ViewState`: Holds arrays for `transcript` (`TranscriptGroup[]`) and `activities` (`Activity[]`), numerical usage counters (`seconds`, `inputTokens`, `outputTokens`), finalization flags, and deduplication memory (`seen`) (`client/state.ts:11-21`).

### Event Reduction Logic
The `reduceEvent` function handles incoming console events immutably (`client/state.ts:33-108`):
1. **`transcript`**: Deduplicates incoming chunks using the `seen` array (`client/state.ts:34-35`). Groups adjacent utterance fragments from the same role within a time window (`1800ms`) to construct continuous transcript blocks (`client/state.ts:37-52`). Enforces bounded memory by shifting old entries when transcript items exceed `100` or character length exceeds `20,000` (`client/state.ts:53-57`).
2. **`delegation`**: Creates or updates activity records (`client/state.ts:60-76`).
3. **`tool`**: Appends or updates tool executions associated with specific delegations (`client/state.ts:77-85`).
4. **`backend_text`**: Updates text payloads on active activities (`client/state.ts:86-90`).
5. **`usage` and `closed`**: Aggregates token consumption and final session duration metrics (`client/state.ts:91-106`).

Sources: `client/state.ts:1-108`

## 4. Styling Conventions and Layout (`client/styles.css`)

The application styles are contained in `client/styles.css`, establishing a tokenized design system using CSS custom properties (`client/styles.css:1-11`).

### Key Styling Rules
- **Color Palette & Variables**: Defines muted borders (`--line`), text colors (`--muted`), and accent greens (`--green`) on the `:root` pseudo-class (`client/styles.css:1-11`).
- **Responsive Workspace**: Uses CSS Grid to structure the primary split-pane layout (`client/workspace`) with a maximum viewport constraint of `1560px` (`client/styles.css:60-63`, `client/styles.css:163-173`).
- **Accessibility**: Implements explicit focus-visible outline rings (`2px solid #417f53`) with `outline-offset` across interactive elements such as buttons, links, inputs, and selects (`client/styles.css:36-46`).

Sources: `client/styles.css:1-173`

---

# Page: Tooling, Build, and Project Policies

# Tooling, Build, and Project Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)

</details>



This page provides an overview of the build systems, development tooling, diagnostic utilities, and project contribution policies governing the `openai-live-console` repository. 

As a local-only voice application handling sensitive API credentials, the project enforces strict configuration rules, dependency constraints, and validation checks. For detailed deep dives into specific sub-topics, refer to the following child pages:
- [Build and Dev Tooling](#4.1)
- [Diagnostics: npm run doctor](#4.2)
- [Contributing, Security, and Licensing](#4.3)

---

## 4.1. Build and Dev Tooling

The development and production workflows rely on a modern JavaScript/TypeScript stack anchored by Vite, TypeScript, and Node.js. Node is pinned via `engines` in `package.json:7-9` to enforce compatibility (Node `>=24.15.0 <25`), ensuring stable execution of native modules and built-in environment file parsing (`--env-file-if-exists`).

Key tooling components include:
- **Build & Bundling**: Vite compiles the React frontend (`client/`) while the Node backend executes directly via TypeScript or runtime compilation (`package.json:10-19`).
- **Type Safety**: Enforced across the codebase via `tsconfig.json` compiler options and checked via `npm run typecheck` [package.json:14].
- **Formatting**: Prettier ensures consistent code formatting (`.prettierrc`, `package.json:17-18`).
- **Dependencies**: Managed via `package.json` and `package-lock.json`, with automated updates tracked via Dependabot.

For detailed information on Vite dev-server wiring, middleware configurations, TypeScript compiler flags, and `.gitignore` conventions, see [Build and Dev Tooling](#4.1).

Sources: `package.json:1-39`

### Diagram: Build and Dev Workflow Architecture

```mermaid
graph TD
    sub5[""DeveloperInput""] -->|"npm run dev"| sub6[""ViteDevServer""]
    sub6 -->|"middleware"| sub7[""NodeServer""]
    sub5 -->|"npm run check"| sub8[""PrettierCheck""]
    sub8 -->|"typecheck"| sub9[""TypeScriptCompiler""]
    sub9 -->|"build"| sub10[""ViteProductionBuild""]
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `package.json:10-19`

---

## 4.2. Diagnostics: `npm run doctor`

To verify environment readiness without incurring accidental API usage, connection charges, or audio device allocations, the repository provides a diagnostic script executed via `npm run doctor` [package.json:16]. 

The diagnostic utility (`scripts/doctor.ts`) performs static and network-level sanity checks:
- Verifies that required environment variables (such as `OPENAI_API_KEY`) are present and syntactically valid [package.json:16].
- Inspects model metadata and connectivity against OpenAI endpoints without initializing WebRTC audio streams or generating billed model inference completions.
- Provides actionable error codes and diagnostics if configuration parameters are missing or network restrictions block outbound HTTPS requests.

For a full breakdown of check routines, failure interpretation, and execution logic, see [Diagnostics: npm run doctor](#4.2).

Sources: `package.json:16`

---

## 4.3. Contributing, Security, and Licensing

Contributions to `openai-live-console` must adhere to strict operational constraints designed to protect user security and prevent unintended billing or remote exposure [CONTRIBUTING.md:24]. 

Core project policies include:
- **Hard Constraints**: The application must remain local-only. Prohibited changes include public hosting, arbitrary shell execution (`exec`), automatic reconnection logic that could cause retry storms, and hidden billable retries [CONTRIBUTING.md:24].
- **Workflow**: Contributors are required to run `npm ci`, `npm run dev`, and `npm run check` before submitting pull requests [CONTRIBUTING.md:6-9]. Code changes must be accompanied by manual verification steps using fictional product prompts [CONTRIBUTING.md:26-38].
- **Security & Licensing**: Security vulnerabilities must be reported privately rather than via public issues [CONTRIBUTING.md:43]. The repository is licensed under the MIT License (`package.json:5`), accompanied by third-party dependency notices.

For comprehensive guidelines on pull request workflows, manual verification matrices, and security reporting policies, see [Contributing, Security, and Licensing](#4.3).

Sources: `CONTRIBUTING.md:1-44`, `package.json:5`

### Diagram: Policy and Contribution Verification Pipeline

```mermaid
graph TD
    sub11[""ContributorWorkflow""] -->|"npm ci"| sub12[""DependencyInstall""]
    sub12 -->|"npm run check"| sub13[""FormatAndTypeCheck""]
    sub13 -->|"npm run doctor"| sub14[""EnvironmentDiagnostics""]
    sub14 -->|"manual verification"| sub15[""FictionalCatalogPrompt""]
    sub15 -->|"PR submission"| sub16[""SecurityPolicyReview""]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `CONTRIBUTING.md:1-12`, `package.json:10-19`

---

# Page: Build and Dev Tooling

# Build and Dev Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [package-lock.json](package-lock.json)
- [tsconfig.json](tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the build and development tooling for the OpenAI Live Console codebase. It covers the Vite development server configuration, TypeScript compiler options, code formatting rules via Prettier, dependency management strategies, and exclusion patterns defined in ignore files.

---

## 1. Vite Development Server and Build Configuration

The frontend development environment and production build pipeline are powered by Vite with the React plugin [vite.config.ts:1-8](). 

The configuration defines the following parameters:
- **Plugins**: Integrates `@vitejs/plugin-react` to support Fast Refresh and JSX transformation [vite.config.ts:2-5]().
- **Build Output**: Targets an output directory of `dist` with source maps disabled (`sourcemap: false`) for production builds [vite.config.ts:6]().
- **Server Options**: Enforces a strict port policy (`strictPort: true`) and restricts allowed hosts to the loopback interface (`allowedHosts: ['127.0.0.1']`) to prevent DNS rebinding or unauthorized cross-origin requests during local development [vite.config.ts:7]().

```mermaid
graph TD
    A["DevServerUser"] --> B["ViteConfigServer[vite.config.ts]"]
    B --> C["StrictPortCheck[strictPort:true]"]
    B --> D["AllowedHostsFilter[allowedHosts:127.0.0.1]"]
    B --> E["ReactPlugin[@vitejs/plugin-react]"]
    E --> F["ViteBundler[dist]"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end
```

**Sources:**
- `vite.config.ts` [vite.config.ts:1-8]()

---

## 2. TypeScript Compiler Options

Type checking and compilation rules are specified in `tsconfig.json` [tsconfig.json:1-16](). The project targets modern JavaScript engines and leverages bundler resolution mechanics.

Key compiler options include:
- **Target & Libs**: Compiles to `ES2023` and includes standard language types alongside DOM definitions (`DOM`, `DOM.Iterable`) [tsconfig.json:3-4]().
- **Module System**: Uses `ESNext` modules with a `Bundler` module resolution strategy [tsconfig.json:5-6]().
- **React JSX**: Configured for modern automatic runtime JSX injection via `react-jsx` [tsconfig.json:7]().
- **Strictness**: Enforces full type safety with `"strict": true` [tsconfig.json:8]().
- **Emission & Imports**: Sets `noEmit: true` (relying on Vite for bundle emission), permits TypeScript extension imports (`allowImportingTsExtensions`), and enforces verbatim module syntax (`verbatimModuleSyntax`) [tsconfig.json:9-11]().
- **Inclusions**: Scans the `client`, `server`, `shared`, `scripts`, and `vite.config.ts` paths [tsconfig.json:15]().

```mermaid
graph TD
    A["TSCodebaseFiles"] --> B["TSConfigCompiler[tsconfig.json]"]
    B --> C["StrictTypeCheck[strict:true]"]
    B --> D["ModuleResolver[Bundler/ESNext]"]
    B --> E["JSXTransform[react-jsx]"]
    B --> F["PathInclusions[client/server/shared/scripts]"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    end
```

**Sources:**
- `tsconfig.json` [tsconfig.json:1-16]()

---

## 3. Code Formatting and Ignore Conventions

Code styling is strictly enforced using Prettier, supported by ignore directives across version control and formatting tools.

### Prettier Configuration (`.prettierrc.json`)
The formatting rules prioritize single quotes, an 110-character print width, and trailing commas wherever valid in ES5/modern syntax [.prettierrc.json:1-5]():
```json
{
  "singleQuote": true,
  "printWidth": 110,
  "trailingComma": "all"
}
```

### Formatting Exclusions (`.prettierignore`)
Prettier skips binary assets, build output artifacts, lockfiles, and licensing documentation [.prettierignore:1-5]():
- `node_modules/`
- `dist/`
- `package-lock.json`
- `THIRD_PARTY_NOTICES.md`
- `LICENSE`

### Version Control Exclusions (`.gitignore`)
Git ignores transient runtime outputs, environment secrets, temporary logs, and local recording artifacts [.gitignore:1-14]():
- Dependency folders (`node_modules/`, `dist/`)
- Environment configurations (`.env`, `.env.*`, except `!.env.example`)
- Logs, OS artifacts (`*.log`, `.DS_Store`)
- Coverage and test outputs (`coverage/`, `test-results/`)
- Audio captures and trace dumps (`*.wav`, `*.mp3`, `*.mcap`, `*.jsonl`)

```mermaid
graph TD
    A["SourceFiles"] --> B["PrettierFormatter[.prettierrc.json]"]
    B --> C["PrettierIgnoreFilter[.prettierignore]"]
    A --> D["GitSystem[.gitignore]"]
    D --> E["IgnoreEnvsAndArtifacts"]

    subgraph "Code Entities"
    B
    C
    D
    E
    end
```

**Sources:**
- `.prettierrc.json` [.prettierrc.json:1-5]()
- `.prettierignore` [.prettierignore:1-5]()
- `.gitignore` [.gitignore:1-14]()

---

## 4. Dependency Management and Automated Updates

Dependencies are tracked via `package.json` and locked using npm Lockfile Version 3 (`package-lock.json`).

### Node Engine Pinning
The project enforces a specific Node.js version range via the engine constraint, targeting Node 24 [package-lock.json:30-32]():
```json
"engines": {
  "node": ">=24.15.0 <25"
}
```

### Core Dependencies & Dev Dependencies
- **Runtime Dependencies**: Includes `openai`, `react`, `react-dom`, `ws`, `https-proxy-agent`, and `proxy-from-env` [package-lock.json:11-18]().
- **Development Dependencies**: Includes Vite, TypeScript, Prettier, React plugin, and associated type declarations [package-lock.json:19-29]().

### Automated Dependency Updates (`dependabot.yml`)
Dependabot manages weekly updates for both npm packages and GitHub Actions workflows, bounded by an open pull request limit of 5 and a default cooldown period of 8 days [.github/dependabot.yml:1-14]():
```yaml
version: 2
updates:
  - package-ecosystem: npm
    directory: /
    open-pull-requests-limit: 5
    schedule:
      interval: weekly
    cooldown:
      default-days: 8
  - package-ecosystem: github-actions
    directory: /
    open-pull-requests-limit: 5
    schedule:
      interval: weekly
```

```mermaid
graph TD
    A["PackageLock[package-lock.json]"] --> B["NodeEngineGuard[>=24.15.0]"]
    A --> C["RuntimeDeps[openai/react/ws]"]
    A --> D["DevDeps[vite/typescript/prettier]"]
    E["DependabotConfig[.github/dependabot.yml]"] --> F["NPMWeeklyUpdates"]
    E --> G["ActionWeeklyUpdates"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    end
```

**Sources:**
- `package-lock.json` [package-lock.json:1-33]()
- `.github/dependabot.yml` [.github/dependabot.yml:1-14]()

---

# Page: Diagnostics: npm run doctor

# Diagnostics: npm run doctor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/doctor.ts](scripts/doctor.ts)
- [server/config.ts](server/config.ts)

</details>



## Purpose and Scope

The diagnostics script located at `scripts/doctor.ts` provides a rapid, lightweight verification mechanism for the local development environment [scripts/doctor.ts:1-25](). Its primary objective is to validate that the OpenAI API key is present and that the configured models are accessible via metadata API calls before starting the full server or client stacks [scripts/doctor.ts:6-21]().

Sources: [scripts/doctor.ts:1-25]()

---

## Script Implementation and Data Flow

The script initializes by loading and parsing environment variables through `settingsFromEnv()` [scripts/doctor.ts:1-6](). It checks for the existence of an API key [scripts/doctor.ts:7-10]() and instantiates an OpenAI SDK wrapper via `createGateway(settings)` [scripts/doctor.ts:11]() to verify connectivity.

```mermaid
graph TD
    A["Environment / .env"] -->|Calls| B["settingsFromEnv()"]
    B -->|Returns| C["Settings Object"]
    C -->|Evaluates| D{"apiKey present?"}
    D -->|No| E["Log Error & exitCode = 1"]
    D -->|Yes| F["createGateway(settings)"]
    F -->|Retrieves Client| G["client.models.retrieve(model)"]
    G -->|Target Models| H["MODEL & backendModel"]
```
*Figure 1: Control flow of the diagnostic routine in `scripts/doctor.ts`.*

Sources: [scripts/doctor.ts:1-25](), [server/config.ts:9-31]()

---

## Why Inference and Audio Calls Are Avoided

`npm run doctor` intentionally restricts its operations to metadata retrieval (`client.models.retrieve`) rather than executing full chat completions, audio generations, or establishing WebRTC sessions [scripts/doctor.ts:14-23](). 

This design choice provides several operational advantages:
* **Cost Efficiency**: Metadata retrieval calls incur zero token usage or audio processing charges.
* **Speed**: Lightweight HTTP GET requests complete in milliseconds, allowing developers to execute `npm run doctor` frequently during local iteration.
* **Isolation**: By avoiding WebRTC data channels, SDP exchanges, and real-time audio streams, the doctor script isolates credential and network connectivity checks from downstream transport failures.

Sources: [scripts/doctor.ts:14-24]()

```mermaid
graph LR
    A["scripts/doctor.ts"] -->|Metadata Check Only| B["client.models.retrieve()"]
    A -->|Excluded| C["WebRTC Session Setup"]
    A -->|Excluded| D["Audio Inference Calls"]
    A -->|Excluded| E["Sideband WS Connections"]
```
*Figure 2: Architectural boundary separating diagnostic checks from heavy runtime transports.*

Sources: [scripts/doctor.ts:13-24]()

---

## Error Handling and Interpretation

When failures occur, the script catches exceptions and standardizes them using `publicError(error)` before logging actionable messages to the console [scripts/doctor.ts:16-20](). 

Common failure modes and their interpretations include:
* **Missing API Key**: If `OPENAI_API_KEY` is absent, the script immediately logs an error and sets `process.exitCode = 1` without making network requests [scripts/doctor.ts:7-10]().
* **Model Metadata Failure**: If a model ID (such as `MODEL` or `settings.backendModel`) is invalid or inaccessible to the provided API key, `client.models.retrieve` throws an exception, which is caught and printed alongside suggested remediation steps [scripts/doctor.ts:12-20]().

Sources: [scripts/doctor.ts:7-20]()

---

# Page: Contributing, Security, and Licensing

# Contributing, Security, and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

</details>



## Purpose and Scope

This page outlines the contribution workflow, codebase layout, hard architectural constraints, vulnerability disclosure policies, and licensing terms for the OpenAI Live Console. Because this application interacts directly with billable real-time audio and language models (`gpt-live-1`), contributors and operators must strictly adhere to the local-only execution model, security boundaries, and validation practices documented herein [CONTRIBUTING.md:1-43](), [SECURITY.md:1-7](), [LICENSE:1-21]().

---

## 1. Contribution Workflow and Quickstart

To contribute code or run local verification checks, developers must use the pinned Node version (`.nvmrc` version `24.15.0`) and run commands from the repository root [CONTRIBUTING.md:1-4](). 

The core development and verification lifecycle commands are:
- `npm ci`: Installs exact dependency lockfile versions.
- `npm run dev`: Launches the Vite development server and local Node backend.
- `npm run check`: Executes code formatting checks, TypeScript compilation, and a production build verification without requiring an API key or triggering model inference calls [CONTRIBUTING.md:6-11]().
- `npm run format`: Automatically applies Prettier formatting rules across the codebase [CONTRIBUTING.md:11]().

### Codebase Layout for Contributors
Code modifications should respect the structural separation of concerns:
- `client/session.ts`: Manages browser WebRTC peer connections, data channels, and audio resources [CONTRIBUTING.md:15]().
- `client/App.tsx`, `client/state.ts`, `client/styles.css`: Implements the React UI and normalized event store [CONTRIBUTING.md:16]().
- `server/session.ts`: Manages server-side delegation state, tool execution, limits, and cleanup routines [CONTRIBUTING.md:17]().
- `server/catalog.ts`: Contains fictional product data structures and read-only tools [CONTRIBUTING.md:18]().
- `server/protocol.ts`: Constructs bounded protocol messages and transcript ledgers [CONTRIBUTING.md:19]().
- `server/openai.ts`: Wraps the OpenAI SDK and manages sideband WebSocket connections [CONTRIBUTING.md:20]().
- `server/http.ts`: Enforces local request security, ownership cookies, and CSRF validations [CONTRIBUTING.md:21]().
- `shared/types.ts`: Defines normalized cross-boundary browser and server events [CONTRIBUTING.md:22]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|"UserQuickstart"| sub6["CodeEntitySpace"]
    sub6 --> A["npm ci" / CONTRIBUTING.md:6]
    sub6 --> B["npm run dev" / CONTRIBUTING.md:7]
    sub6 --> C["npm run check" / CONTRIBUTING.md:8]
    C --> D["TypeScriptCompiler" / tsconfig.json]
    C --> E["ViteProductionBuild" / vite.config.ts]
    
    sub6 --> F["ClientLayer" / client/session.ts]
    sub6 --> G["ServerLayer" / server/session.ts]
    sub6 --> H["SecurityLayer" / server/http.ts]
```
*Figure 1: Contribution Verification and Code Mapping Pipeline*

Sources: [CONTRIBUTING.md:1-23](), [SECURITY.md:1-7]()

---

## 2. Hard Architectural and Operational Constraints

The repository enforces strict architectural boundaries to prevent unintended billing spikes, remote exposure, or uncontrolled resource consumption. Developers must not modify or bypass these constraints:

- **No Public Hosting or Tunnels**: The Node server is hardcoded to bind strictly to loopback interfaces [CONTRIBUTING.md:24](). It must not be exposed through public tunnels (such as ngrok) or external reverse proxies [SECURITY.md:5]().
- **No Arbitrary Shell Execution**: The application backend contains zero mechanisms for dynamic process spawning or shell command execution [CONTRIBUTING.md:24]().
- **No Automatic Reconnects**: To prevent runaway background token consumption and billable API retries upon network failure, the application intentionally omits automatic reconnection loops [CONTRIBUTING.md:24]().
- **Server-Side Credentials**: API keys (`OPENAI_API_KEY`) must remain strictly server-side and are never exposed to browser clients [CONTRIBUTING.md:24]().
- **Read-Only Tools**: All provided backend tool definitions (`server/catalog.ts`) are strictly read-only inspection operations [CONTRIBUTING.md:18,24]().

```mermaid
graph TD
    sub7["NaturalLanguageSpace"] -->|"OperationalConstraint"| sub8["CodeEntitySpace"]
    sub8 --> A["LoopbackBinding" / server/http.ts]
    sub8 --> B["NoAutomaticReconnect" / client/session.ts]
    sub8 --> C["ServerSideCredentials" / server/config.ts]
    sub8 --> D["ReadOnlyTools" / server/catalog.ts]
    
    A -.->|Enforces| E["LocalhostOnlySecurity" / SECURITY.md:5]
    B -.->|Prevents| F["RunawayBillingRetries" / CONTRIBUTING.md:24]
    C -.->|Protects| G["APIKeyIsolation" / CONTRIBUTING.md:24]
```
*Figure 2: Architectural Security Boundaries and Code Enforcement*

Sources: [CONTRIBUTING.md:24](), [SECURITY.md:5]()

---

## 3. Security Reporting Policy

The application is provided as a local educational sample and is distributed *as-is* [SECURITY.md:5](). 

### Vulnerability Disclosure
- **Do not post suspected vulnerabilities, API keys, private transcripts, or exploitable details in public GitHub issues or pull requests** [CONTRIBUTING.md:43](), [SECURITY.md:3]().
- Security issues should be reported privately through OpenAI's coordinated vulnerability disclosure policy routes rather than public ticketing systems [CONTRIBUTING.md:43](), [SECURITY.md:3]().
- Reports must include the affected repository revision and a minimal, sanitized reproduction [SECURITY.md:3]().

### Limitations of Local Security Controls
The loopback binding, origin validation, session cookies, and CSRF controls implemented in `server/http.ts` are designed for single-user local development [SECURITY.md:5](). They do not constitute a production-grade multi-user authentication system [SECURITY.md:5](). Security maintenance targets only the current repository revision; there are no long-term-support (LTS) branches or guaranteed response SLAs [SECURITY.md:7]().

Sources: [CONTRIBUTING.md:43](), [SECURITY.md:1-7]()

---

## 4. Licensing and Third-Party Notices

### MIT License
The software is made available under the terms of the MIT License [LICENSE:1-21](). 

```text
MIT License

Copyright (c) 2026 OpenAI

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Third-Party Dependencies
Third-party notices preserve license texts from dependencies installed for development and runtime execution (such as `csstype`, `debug`, and `detect-libc`) [THIRD_PARTY_NOTICES.md:1-54](). These packages are obtained dynamically from package registries and are not vendored directly within the repository source tree [THIRD_PARTY_NOTICES.md:3](). Inclusion of third-party dependency notices does not grant broader sub-licensing rights beyond the scope of the MIT sample application [THIRD_PARTY_NOTICES.md:3]().

Sources: [LICENSE:1-21](), [THIRD_PARTY_NOTICES.md:1-54]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/catalog.ts](server/catalog.ts)
- [server/protocol.ts](server/protocol.ts)
- [server/session.ts](server/session.ts)
- [shared/types.ts](shared/types.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural abstractions, and operational safeguards used across the OpenAI Live Console repository. Each entry provides technical context, implementation mechanics, and exact code pointers to locate the relevant logic in the codebase.

Sources: [README.md:1-82]()

---

## Terminology Reference

### Managed by Live / Managed by app (`responses` vs `client`)
The two operating delegation modes supported by the server configuration [shared/types.ts:1](). In **Managed by Live** (`responses`), the Live model supplies context directly to the configured Responses backend [README.md:33-39] via session configuration properties [server/protocol.ts:34-52] (`mode === 'responses'`). In **Managed by app** (`client`), the client application handles delegation handoffs, constructs context, executes the tool loop, and returns results [README.md:33-39, server/protocol.ts:39-52].

Sources: [README.md:33-39](), [shared/types.ts:1-1](), [server/protocol.ts:34-52]()

### Sideband
An application-owned WebSocket connection established alongside the WebRTC transport to exchange control messages, tool events, and session telemetry with the OpenAI Live upstream service [README.md:68] and attached within the session lifecycle [server/session.ts:96-105] (`this.gateway.attach`).

Sources: [README.md:68](), [server/session.ts:96-105]()

### Gateway
The server module [server/openai.ts]() responsible for wrapping the official OpenAI SDK calls, creating Live sessions via SDP exchange, managing hangups, and providing the sideband transport adapter [server/session.ts:86-97].

Sources: [server/openai.ts:1-1](), [server/session.ts:86-97]()

### LiveSession
The primary core orchestration class (`LiveSession`) defined in [server/session.ts:27-73] that manages a single active session's state, upstream identifier, WebRTC/sideband links, event history, timers, usage accounting, and termination paths.

Sources: [server/session.ts:27-73]()

### TranscriptLedger
A bounded transcript ledger class (`TranscriptLedger`) defined in [server/protocol.ts:116-135] that maintains deduplicated fragments of user and assistant utterances, enforcing limits on history length and character count to construct LLM context windows.

Sources: [server/protocol.ts:116-135]()

### ConsoleEvent
A discriminated union type (`ConsoleEvent`) defined in [shared/types.ts:13-44] representing normalized, sanitized events emitted by the server and rendered by the frontend UI (including `ready`, `transcript`, `delegation`, `tool`, `backend_text`, `usage`, `closing`, `closed`, and `error`).

Sources: [shared/types.ts:13-44]()

### Phase
The high-level UI and connection state machine phase (`Phase`) defined in [shared/types.ts:2] (`'idle' | 'connecting' | 'live' | 'closing' | 'closed' | 'incomplete' | 'error'`).

Sources: [shared/types.ts:2-2]()

### Mode
The configuration mode type (`Mode`) defined in [shared/types.ts:1] specifying whether backend delegation is handled via Responses or client protocol (`'responses' | 'client'`).

Sources: [shared/types.ts:1-1]()

### Owner / CSRF Cookie
A local security cookie mechanism [README.md:74] paired with CSRF verification tokens [shared/types.ts:6] to bind session ownership to a specific browser context and protect local HTTP endpoints from cross-site request forgery.

Sources: [README.md:74](), [shared/types.ts:6-6]()

### Delegation
The execution state where the model hands off an informational request or tool query to either the Responses backend or client application [README.md:33-40], tracked as a distinct event type [shared/types.ts:23].

Sources: [README.md:33-40](), [shared/types.ts:23-23]()

### Tool Round
A bounded iteration step within a delegation lifecycle [server/session.ts:21] (`MAX_TOOL_ROUNDS = 3`) restricting how many sequential tool calls can be chained during a single user turn.

Sources: [server/session.ts:21-21]()

### Responses backend
The configured OpenAI model (e.g., `gpt-5.4-mini`) invoked via the OpenAI Responses API [README.md:49, server/protocol.ts:42-50] with `store: false` to execute read-only tool calls.

Sources: [README.md:49](), [server/protocol.ts:42-50]()

### Fictional sample catalog
The static dataset and tool definition collection defined in [server/catalog.ts:5-62] containing three fictional backpacks (`sample-backpack-a`, `sample-backpack-b`, `sample-backpack-c`) and read-only tools (`search_catalog`, `get_product`).

Sources: [server/catalog.ts:5-62]()

### Session duration guard
A time-based safety limit (`MAX_SESSION_SECONDS`, default 180s, configurable between 30 and 600s) enforced by a timeout timer inside `LiveSession` to prevent runaway sessions [README.md:50,55, server/session.ts:120-123].

Sources: [README.md:50-55](), [server/session.ts:120-123]()

### SampleError
A custom error class (`SampleError`) used throughout the server implementation (referenced in [server/session.ts:7]) to throw structured HTTP status codes and error codes for operational rejection.

Sources: [server/session.ts:7-7]()

### PublicError
A helper function generating a safe, sanitized `ConsoleEvent` error object [server/session.ts:101] suitable for broadcasting to the browser client without exposing raw internal stack traces.

Sources: [server/session.ts:101-101]()

### WireEvent
A generic raw event record type (`WireEvent`) defined in [server/protocol.ts:5] used for formatting payloads transmitted over the sideband WebSocket.

Sources: [server/protocol.ts:5-5]()

### Loopback guard
A security check ensuring that the server strictly binds to `127.0.0.1` and rejects requests with mismatched Host or Origin headers [README.md:25,51,74].

Sources: [README.md:25-74]()

### Doctor
A diagnostic script (`npm run doctor`, implemented in `scripts/doctor.ts`) that verifies environment variables, API key validity, and model metadata access without performing audio inference calls [README.md:21,31].

Sources: [README.md:21-31]()

---

## System to Code Architecture Maps

### Natural Language to Code Mapping: Infrastructure & Session
The following diagram bridges natural language architectural concepts to their precise code entities within the server and protocol packages.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Gateway["OpenAI Gateway"]
        NL_Sideband["Sideband Adapter"]
        NL_Session["Live Session Manager"]
        NL_Mode["Delegation Mode"]
    end

    subgraph Code_Entity_Space
        CE_Gateway["server/openai.ts: Gateway class"]
        CE_Sideband["server/openai.ts: Sideband WebSocket"]
        CE_LiveSession["server/session.ts: LiveSession"]
        CE_Mode["shared/types.ts: Mode"]
    end

    NL_Gateway --> CE_Gateway
    NL_Sideband --> CE_Sideband
    NL_Session --> CE_LiveSession
    NL_Mode --> CE_Mode
```

Sources: [server/openai.ts:1-1](), [server/session.ts:27-73](), [shared/types.ts:1-1]()

### Natural Language to Code Mapping: Protocol, Tools, and Safety
The following diagram maps execution semantics, data ledgers, safety guards, and catalog definitions to their underlying code implementations.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Catalog["Fictional Sample Catalog"]
        NL_Ledger["Transcript Ledger"]
        NL_Guard["Session Duration Guard"]
        NL_Error["Sample Error & Public Error"]
    end

    subgraph Code_Entity_Space
        CE_Catalog["server/catalog.ts: products & executeTool"]
        CE_Ledger["server/protocol.ts: TranscriptLedger"]
        CE_Guard["server/session.ts: setTimeout lifetime guard"]
        CE_Error["server/errors.ts & server/session.ts: SampleError"]
    end

    NL_Catalog --> CE_Catalog
    NL_Ledger --> CE_Ledger
    NL_Guard --> CE_Guard
    NL_Error --> CE_Error
```

Sources: [server/catalog.ts:5-108](), [server/protocol.ts:116-135](), [server/session.ts:120-123]()