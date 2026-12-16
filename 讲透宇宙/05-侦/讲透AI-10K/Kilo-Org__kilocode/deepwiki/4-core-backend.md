<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 4 Core Backend · fetched 2026-11-19 -->

# Core Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-vscode/src/services/cli-backend/cli-resources.ts](packages/kilo-vscode/src/services/cli-backend/cli-resources.ts)
- [packages/kilo-vscode/src/services/cli-backend/server-manager.ts](packages/kilo-vscode/src/services/cli-backend/server-manager.ts)
- [packages/kilo-vscode/src/services/cli-backend/server-utils.ts](packages/kilo-vscode/src/services/cli-backend/server-utils.ts)
- [packages/kilo-vscode/tests/unit/server-cwd.test.ts](packages/kilo-vscode/tests/unit/server-cwd.test.ts)
- [packages/kilo-vscode/tests/unit/server-manager-proxy-env.test.ts](packages/kilo-vscode/tests/unit/server-manager-proxy-env.test.ts)
- [packages/kilo-vscode/tests/unit/server-manager-utils.test.ts](packages/kilo-vscode/tests/unit/server-manager-utils.test.ts)
- [packages/opencode/src/acp/agent.ts](packages/opencode/src/acp/agent.ts)
- [packages/opencode/src/acp/session.ts](packages/opencode/src/acp/session.ts)
- [packages/opencode/src/cli/bootstrap.ts](packages/opencode/src/cli/bootstrap.ts)
- [packages/opencode/src/cli/cmd/acp.ts](packages/opencode/src/cli/cmd/acp.ts)
- [packages/opencode/src/cli/cmd/run.ts](packages/opencode/src/cli/cmd/run.ts)
- [packages/opencode/src/cli/cmd/serve.ts](packages/opencode/src/cli/cmd/serve.ts)
- [packages/opencode/src/cli/cmd/tui.ts](packages/opencode/src/cli/cmd/tui.ts)
- [packages/opencode/src/cli/logo.ts](packages/opencode/src/cli/logo.ts)
- [packages/opencode/src/cli/network.ts](packages/opencode/src/cli/network.ts)
- [packages/opencode/src/cli/ui.ts](packages/opencode/src/cli/ui.ts)
- [packages/opencode/src/config/config.ts](packages/opencode/src/config/config.ts)
- [packages/opencode/src/index.ts](packages/opencode/src/index.ts)
- [packages/opencode/src/kilocode/cli/logo.ts](packages/opencode/src/kilocode/cli/logo.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts)
- [packages/opencode/src/provider/provider.ts](packages/opencode/src/provider/provider.ts)
- [packages/opencode/src/provider/transform.ts](packages/opencode/src/provider/transform.ts)
- [packages/opencode/src/server/mdns.ts](packages/opencode/src/server/mdns.ts)
- [packages/opencode/src/server/server.ts](packages/opencode/src/server/server.ts)
- [packages/opencode/src/session/llm.ts](packages/opencode/src/session/llm.ts)
- [packages/opencode/test/config/config.test.ts](packages/opencode/test/config/config.test.ts)
- [packages/opencode/test/kilocode/logo.test.ts](packages/opencode/test/kilocode/logo.test.ts)
- [packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts](packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts)
- [packages/opencode/test/kilocode/server/httpapi-public.test.ts](packages/opencode/test/kilocode/server/httpapi-public.test.ts)
- [packages/opencode/test/provider/amazon-bedrock.test.ts](packages/opencode/test/provider/amazon-bedrock.test.ts)
- [packages/opencode/test/provider/gitlab-duo.test.ts](packages/opencode/test/provider/gitlab-duo.test.ts)
- [packages/opencode/test/provider/provider.test.ts](packages/opencode/test/provider/provider.test.ts)
- [packages/opencode/test/provider/transform.test.ts](packages/opencode/test/provider/transform.test.ts)
- [packages/opencode/test/server/auth.test.ts](packages/opencode/test/server/auth.test.ts)
- [packages/opencode/test/session/llm.test.ts](packages/opencode/test/session/llm.test.ts)
- [packages/sdk/js/src/gen/sdk.gen.ts](packages/sdk/js/src/gen/sdk.gen.ts)
- [packages/sdk/js/src/gen/types.gen.ts](packages/sdk/js/src/gen/types.gen.ts)
- [packages/sdk/js/src/v2/gen/sdk.gen.ts](packages/sdk/js/src/v2/gen/sdk.gen.ts)
- [packages/sdk/js/src/v2/gen/types.gen.ts](packages/sdk/js/src/v2/gen/types.gen.ts)
- [packages/sdk/openapi.json](packages/sdk/openapi.json)
- [perf/test-suite.md](perf/test-suite.md)

</details>



This page introduces the `opencode` CLI as Kilo’s backend runtime: how it is started, how it exposes services to clients, and how its major subsystems fit together. It stays at overview level; implementation detail belongs in the linked child pages.

Sources: [packages/opencode/src/index.ts:41-44](), [packages/opencode/src/server/server.ts:66-79]()

---

## Purpose

The `packages/opencode` application provides the CLI and server runtime. Its entry point sets up the `kilo` command, runs common bootstrap logic, and dispatches to command handlers. The server exposes an HTTP application and can start a listener for client requests; `kilo run` also supports an in-process mode as well as attaching to a running server. [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/index.ts:77-98](), [packages/opencode/src/server/server.ts:66-75](), [packages/opencode/src/cli/cmd/run.ts:4-17](), [packages/opencode/src/cli/cmd/run.ts:134-142]()

The backend connects configuration, provider selection, session processing, tools, and client-facing events. Its LLM service prepares and streams model requests, while the server exposes API behavior and generated client-facing contracts. [packages/opencode/src/session/llm.ts:53-80](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/server/server.ts:66-79](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25]()

For details, see [HTTP Server and REST API](#4.1), [Configuration System](#4.2), [LSP Integration](#4.3), [Code Formatting](#4.4), and [CLI Entrypoints and Commands](#4.5).

Sources: [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/index.ts:77-98](), [packages/opencode/src/server/server.ts:66-79](), [packages/opencode/src/cli/cmd/run.ts:4-17](), [packages/opencode/src/cli/cmd/run.ts:134-142](), [packages/opencode/src/session/llm.ts:53-80](), [packages/opencode/src/session/llm.ts:136-164](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25]()

---

## Entry Point and CLI Command Structure

The entry point uses `yargs`, names the executable `kilo`, applies shared options and middleware, registers command handlers, and delegates Kilo-specific command registration to `KiloCli`. Startup middleware sets process environment markers and invokes `KiloCli.bootstrap`; errors are formatted before shutdown handling. [packages/opencode/src/index.ts:1-14](), [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/index.ts:77-98](), [packages/opencode/src/index.ts:101-127](), [packages/opencode/src/index.ts:130-169]()

The visible upstream command registrations include `run`, `serve`, `tui`, `acp`, `mcp`, `providers`, `agent`, `upgrade`, `import`, `github`, and `pr`, among others. Some implementations are loaded lazily. `run` accepts a prompt and options for session continuation, model and agent selection, output format, attachments, and connecting to a running server. [packages/opencode/src/index.ts:15-38](), [packages/opencode/src/index.ts:101-127](), [packages/opencode/src/cli/cmd/run.ts:134-212]()

| Entry-point concern | Code entity |
|---|---|
| CLI bootstrap and command registration | `KiloCli.bootstrap`, `KiloCli.register` [packages/opencode/src/index.ts:77-98](), [packages/opencode/src/index.ts:125-127]() |
| Server listener command | `ServeCommand` [packages/opencode/src/index.ts:101-123]() |
| Prompt execution | `RunCommand` [packages/opencode/src/cli/cmd/run.ts:134-142]() |
| Error formatting and shutdown | `FormatError`, `KiloCli.shutdown` [packages/opencode/src/index.ts:154-169]() |

For the full command inventory and startup behavior, see [CLI Entrypoints and Commands](#4.5).

Sources: [packages/opencode/src/index.ts:1-14](), [packages/opencode/src/index.ts:15-38](), [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/index.ts:77-98](), [packages/opencode/src/index.ts:101-127](), [packages/opencode/src/index.ts:130-169](), [packages/opencode/src/cli/cmd/run.ts:134-212]()

---

## Process Architecture and Startup Flow

The backend can be used through a listener-backed server or through `kilo run`’s in-process mode. `Server.Default` creates an application around `HttpApiApp.webHandler()`, while `Server.listen` starts a listener and returns its address and stop operation. [packages/opencode/src/server/server.ts:66-75](), [packages/opencode/src/server/server.ts:81-110](), [packages/opencode/src/cli/cmd/run.ts:4-17]()

### Backend System Map: User Tasks to Backend Services

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User["User starts Kilo or sends a prompt"]
        Project["User works in a project"]
        Model["User requests an AI response"]
    end

    subgraph "Code Entity Space"
        Index["packages/opencode/src/index.ts"]
        Run["RunCommand"]
        Server["Server.listen"]
        HttpApp["HttpApiApp.webHandler"]
        Config["Config.Service"]
        LLM["LLM.run"]
        Transform["ProviderTransform"]
    end

    User -->|"CLI bootstrap"| Index
    Index -->|"dispatches prompt command"| Run
    Run -->|"can use backend server"| Server
    Server -->|"serves requests with"| HttpApp
    Project -->|"project settings"| Config
    Model -->|"request processing"| LLM
    LLM -->|"normalizes provider request"| Transform
```

Sources: [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/cli/cmd/run.ts:134-142](), [packages/opencode/src/server/server.ts:66-75](), [packages/opencode/src/server/server.ts:81-110](), [packages/opencode/src/config/config.ts:25-41](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/transform.ts:105-110]()

### Request and Event Path: API Contracts to Client Types

The backend’s public API is described by `PublicApi`; `Server.openapi()` generates an OpenAPI representation from that API. The SDK’s generated types include event variants for sessions, messages, tools, permissions, LSP, and other runtime updates, providing a typed contract for clients. [packages/opencode/src/server/server.ts:77-79](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78]()

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Client["Frontend requests data and follows live updates"]
        Turn["User prompts a session"]
        Update["Client receives session and tool updates"]
    end

    subgraph "Code Entity Space"
        PublicApi["PublicApi"]
        OpenApi["OpenApi.fromApi(PublicApi)"]
        HttpApiApp["HttpApiApp.webHandler"]
        LLM["LLM.run"]
        EventTypes["SDK Event types"]
    end

    Client -->|"API request"| HttpApiApp
    HttpApiApp -->|"routes through API"| PublicApi
    PublicApi -->|"described by"| OpenApi
    Turn -->|"model stream"| LLM
    LLM -->|"updates represented in"| EventTypes
    EventTypes -->|"typed client updates"| Update
```

Sources: [packages/opencode/src/server/server.ts:66-79](), [packages/opencode/src/session/llm.ts:136-164](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78]()

---

## HTTP Server Overview

The listener is built with Effect HTTP components and serves routes created by `HttpApiApp.createListenerRoutes`. Startup can fall back from port `4096` to an automatically allocated port when the configured port is `0`; optional mDNS publication is skipped for loopback hostnames. The listener returns local, network, and bind URL information through its `urls` field. [packages/opencode/src/server/server.ts:23-35](), [packages/opencode/src/server/server.ts:83-110](), [packages/opencode/src/server/server.ts:112-128](), [packages/opencode/src/server/server.ts:130-151](), [packages/opencode/src/server/server.ts:169-183]()

`Server.openapi()` derives the OpenAPI document from `PublicApi`. The generated SDK event types indicate the breadth of client-visible updates, including session, message, tool, permission, workspace, and LSP events. For endpoint groups, middleware, authorization, and SSE implementation details, see [HTTP Server and REST API](#4.1). [packages/opencode/src/server/server.ts:77-79](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78]()

Sources: [packages/opencode/src/server/server.ts:23-35](), [packages/opencode/src/server/server.ts:77-79](), [packages/opencode/src/server/server.ts:83-110](), [packages/opencode/src/server/server.ts:112-128](), [packages/opencode/src/server/server.ts:130-151](), [packages/opencode/src/server/server.ts:169-183](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78]()

---

## Configuration Loading

`Config` composes configuration parsing, paths, variables, plugins, agent and command configuration, and Kilo-specific configuration modules. The configuration code includes merge helpers and JSONC parser utilities; additional Kilo-specific modules cover compatibility, validation, and related overlays. [packages/opencode/src/config/config.ts:14-16](), [packages/opencode/src/config/config.ts:30-64](), [packages/opencode/src/config/config.ts:71-95]()

The `Flag` namespace is imported into the configuration subsystem, and project configuration merging can use `KilocodeConfig.mergeProject`. For configuration sources, precedence, and exact merge behavior, see [Configuration System](#4.2). [packages/opencode/src/config/config.ts:10-14](), [packages/opencode/src/config/config.ts:71-83]()

Sources: [packages/opencode/src/config/config.ts:10-16](), [packages/opencode/src/config/config.ts:30-64](), [packages/opencode/src/config/config.ts:71-95]()

---

## Language Server Protocol (LSP) Integration

LSP is part of the backend’s client-visible event surface: generated SDK event types include `EventLspUpdated` and `EventLspClientDiagnostics`. This page does not detail server spawning, language support, or tools; see [LSP Integration](#4.3). [packages/sdk/js/src/gen/types.gen.ts:24-37]()

Sources: [packages/sdk/js/src/gen/types.gen.ts:24-37]()

---

## Code Formatting System

Code formatting is a backend subsystem covered separately. See [Code Formatting](#4.4) for supported formatters, configuration, detection, and invocation details.

Sources: [packages/opencode/src/index.ts:101-127]()

---

## Session and Agent Execution

The `LLM` service accepts session, model, agent, message, tool, and permission context, then prepares and runs model streams. Its dependencies include configuration, providers, plugins, permissions, authentication, and the event bridge; the provider subsystem also incorporates `ProviderTransform`. [packages/opencode/src/session/llm.ts:53-80](), [packages/opencode/src/session/llm.ts:82-103](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/provider.ts:28-31]()

Client-facing SDK types represent session and message updates, streaming text and reasoning, tool execution state, permission requests, and other events. These contracts connect backend activity to frontends without making this parent page the reference for the full session lifecycle. See [Session Lifecycle](#5.1), [Message Processing and Streaming](#5.3), and [Tool Framework and Permissions](#7.1) for details. [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78](), [packages/sdk/js/src/gen/types.gen.ts:112-143](), [packages/sdk/js/src/gen/types.gen.ts:237-305]()

Sources: [packages/opencode/src/session/llm.ts:53-80](), [packages/opencode/src/session/llm.ts:82-103](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/provider.ts:28-31](), [packages/sdk/js/src/v2/gen/types.gen.ts:7-25](), [packages/sdk/js/src/v2/gen/types.gen.ts:58-78](), [packages/sdk/js/src/gen/types.gen.ts:112-143](), [packages/sdk/js/src/gen/types.gen.ts:237-305]()

---

## Summary

The `opencode` CLI is both the `kilo` command-line entry point and the runtime that supplies backend application and model-streaming services. Its listener serves an Effect-based HTTP application, while the CLI also supports prompt execution and other command modes. [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/server/server.ts:66-75](), [packages/opencode/src/server/server.ts:83-110](), [packages/opencode/src/cli/cmd/run.ts:134-142](), [packages/opencode/src/session/llm.ts:136-164]()

For subsystem details, continue to:
- [HTTP Server and REST API](#4.1)
- [Configuration System](#4.2)
- [LSP Integration](#4.3)
- [Code Formatting](#4.4)
- [CLI Entrypoints and Commands](#4.5)

Sources: [packages/opencode/src/index.ts:41-59](), [packages/opencode/src/server/server.ts:66-75](), [packages/opencode/src/server/server.ts:83-110](), [packages/opencode/src/cli/cmd/run.ts:134-142](), [packages/opencode/src/session/llm.ts:136-164]()

---

