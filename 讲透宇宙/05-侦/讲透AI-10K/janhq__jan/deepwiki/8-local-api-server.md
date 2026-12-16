<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 8 Local API Server · fetched 2026-11-19 -->

# Local API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/core/agent/genai_bridge.rs](src-tauri/src/core/agent/genai_bridge.rs)
- [src-tauri/src/core/agent/upstream.rs](src-tauri/src/core/agent/upstream.rs)
- [src-tauri/src/core/server/commands.rs](src-tauri/src/core/server/commands.rs)
- [src-tauri/src/core/server/converters.rs](src-tauri/src/core/server/converters.rs)
- [src-tauri/src/core/server/mod.rs](src-tauri/src/core/server/mod.rs)
- [src-tauri/src/core/server/proxy.rs](src-tauri/src/core/server/proxy.rs)
- [src-tauri/src/core/server/remote_provider_commands.rs](src-tauri/src/core/server/remote_provider_commands.rs)
- [src-tauri/src/core/server/tests.rs](src-tauri/src/core/server/tests.rs)
- [web-app/src/containers/ProxyTimeoutInput.tsx](web-app/src/containers/ProxyTimeoutInput.tsx)
- [web-app/src/containers/dialogs/AttachmentIngestionDialog.tsx](web-app/src/containers/dialogs/AttachmentIngestionDialog.tsx)
- [web-app/src/hooks/__tests__/useLocalApiServer.test.ts](web-app/src/hooks/__tests__/useLocalApiServer.test.ts)
- [web-app/src/hooks/useLocalApiServer.ts](web-app/src/hooks/useLocalApiServer.ts)
- [web-app/src/providers/DataProvider.tsx](web-app/src/providers/DataProvider.tsx)
- [web-app/src/routes/settings/claude-code.tsx](web-app/src/routes/settings/claude-code.tsx)
- [web-app/src/routes/settings/local-api-server.tsx](web-app/src/routes/settings/local-api-server.tsx)

</details>



The Local API Server feature enables Jan to expose an OpenAI-compatible HTTP API server running locally (defaulting to `localhost:1337`). It acts as a translating gateway and hyper proxy, allowing external applications, scripts, and AI tools like Claude Code to interact directly with Jan's active local models or configured remote providers.

## Purpose and Scope

The Local API Server provides:
- Standardized OpenAI-compatible HTTP endpoints (`/v1/chat/completions`, etc.) powered by a high-performance `hyper` 1.0 proxy server [src-tauri/src/core/server/proxy.rs:1-10]().
- In-flight request and response transformation for non-OpenAI native wire APIs via the `UpstreamConverter` trait (supporting Anthropic, Google, and OpenAI responses) [src-tauri/src/core/server/converters.rs:94-148]().
- Dual-scheme authentication supporting both `Authorization: Bearer <token>` and `X-Api-Key: <token>` [src-tauri/src/core/server/tests.rs:125-214]().
- Robust CORS handling and trusted host filtering [src-tauri/src/core/server/proxy.rs:10]().
- Dedicated integration workflows for external CLI tools like Claude Code [web-app/src/routes/settings/claude-code.tsx:38-70]().

---

## 1. System Architecture and Hyper Proxy

The Local API Server is instantiated in the Tauri Rust backend via `start_server`, wrapping a hyper HTTP connection loop [src-tauri/src/core/server/commands.rs:23-74](). Incoming HTTP requests are intercepted by the proxy layer, validated for CORS and authentication, and routed to active inference engines (`tauri-plugin-llamacpp`, `tauri-plugin-mlx`) or registered remote providers [src-tauri/src/core/server/commands.rs:52-70]().

### Diagram: Hyper Proxy Routing Architecture (NLS to CES)

```mermaid
graph TB
    subgraph "Natural Language Space"
        ClientApp["External CLI/SDK Client"]
        WebUI["Settings UI LocalAPIServerContent"]
    end

    subgraph "Code Entity Space"
        StartCmd["core::server::commands::start_server"]
        ProxyServer["core::server::proxy::start_server"]
        HttpSvc["hyper::service::service_fn"]
        LlamaState["tauri_plugin_llamacpp::state::LlamacppState"]
        MlxSessions["tauri_plugin_mlx::state::MlxState"]
        RemoteConfigs["core::state::AppState::provider_configs"]
    end

    WebUI -->|"invokes"| StartCmd
    StartCmd -->|"calls"| ProxyServer
    ProxyServer -->|"spawns"| HttpSvc
    ClientApp -->|"HTTP Request localhost:1337"| HttpSvc
    HttpSvc -->|"routes to"| LlamaState
    HttpSvc -->|"routes to"| MlxSessions
    HttpSvc -->|"routes to"| RemoteConfigs
```

*Sources*: [src-tauri/src/core/server/commands.rs:23-74](), [src-tauri/src/core/server/proxy.rs:1-10](), [web-app/src/routes/settings/local-api-server.tsx:163-174]()

The configuration parameters required to initialize the proxy are encapsulated in `StartServerConfig` [src-tauri/src/core/server/commands.rs:11-20]():

```rust
pub struct StartServerConfig {
    pub host: String,
    pub port: u16,
    pub prefix: String,
    pub api_key: String,
    pub trusted_hosts: Vec<String>,
    pub proxy_timeout: u64,
    pub enable_server_tool_execution: Option<bool>,
}
```

*Sources*: [src-tauri/src/core/server/commands.rs:11-20]()

---

## 2. Translating Gateway and Upstream Converters

To support upstreams that do not expose a native OpenAI chat/completions interface (such as Anthropic's `/v1/messages` or Google's `generateContent`), the server employs the `UpstreamConverter` trait [src-tauri/src/core/server/converters.rs:108-148]().

### Diagram: Translating Gateway Pipeline (NLS to CES)

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtClient["External Client Request"]
    end

    subgraph "Code Entity Space"
        ProxyModule["core::server::proxy"]
        ConverterFn["core::server::converters::converter_for"]
        AnthropicConv["AnthropicMessagesConverter"]
        GoogleConv["GoogleGenerateContentConverter"]
        SseAcc["core::server::converters::SseAccumulator"]
    end

    ExtClient -->|"OpenAI format"| ProxyModule
    ProxyModule -->|"selects via api_type"| ConverterFn
    ConverterFn --> AnthropicConv
    ConverterFn --> GoogleConv
    AnthropicConv -->|"convert_request()"| ProxyModule
    GoogleConv -->|"convert_request()"| ProxyModule
    ProxyModule -->|"rebuilds stream"| SseAcc
```

*Sources*: [src-tauri/src/core/server/converters.rs:90-161](), [src-tauri/src/core/server/proxy.rs:20-35]()

### Key Converter Components

- **`UpstreamConverter` Trait**: Defines methods `upstream_path`, `cache_capability`, `auth_header`, `convert_request`, `convert_response`, and `convert_stream_event` [src-tauri/src/core/server/converters.rs:108-148]().
- **`SseAccumulator`**: Buffers and reassembles Server-Sent Events across network chunk boundaries, handling partial trailing events and CRLF normalization [src-tauri/src/core/server/converters.rs:30-59]().
- **Anthropic Transformation**: `transform_anthropic_to_openai` maps Anthropic payloads and tool schemas into OpenAI-compatible format [src-tauri/src/core/server/proxy.rs:76-142](). Furthermore, `strip_anthropic_billing_header` strips dynamic billing headers (`x-anthropic-billing-header:`) prepended by Claude Code to preserve prompt caching [src-tauri/src/core/server/proxy.rs:150-174]().

*Sources*: [src-tauri/src/core/server/converters.rs:30-148](), [src-tauri/src/core/server/proxy.rs:76-174]()

---

## 3. Authentication and CORS Handling

The Local API Server secures incoming endpoints through token validation and host checking [src-tauri/src/core/server/tests.rs:125-214]().

- **Accepted Auth Headers**: Requests must provide credentials via either `Authorization: Bearer <token>` or `X-Api-Key: <token>` [src-tauri/src/core/server/tests.rs:125-214]().
- **Keyring Persistence**: Remote provider API keys and proxy tokens are synchronized with the OS keyring via `register_provider_config` to protect credentials across sessions [src-tauri/src/core/server/remote_provider_commands.rs:54-107]().
- **CORS Handling**: Cross-Origin Resource Sharing is governed by `is_cors_header` and allowed method/header whitelists tested in `server_tests` [src-tauri/src/core/server/tests.rs:37-121]().

*Sources*: [src-tauri/src/core/server/tests.rs:37-214](), [src-tauri/src/core/server/remote_provider_commands.rs:54-107]()

---

## 4. Lifecycle Management and State

The server state and preferences are managed on the frontend via the `useLocalApiServer` Zustand store and persisted through `backendStorage` [web-app/src/hooks/useLocalApiServer.ts:1-119]().

### Store Properties

| Property | Default | Description |
|----------|---------|-------------|
| `serverPort` | `1337` (Desktop) / `0` (Mobile) | Port binding; `0` enables auto-assignment on mobile [web-app/src/hooks/useLocalApiServer.ts:66]() |
| `serverHost` | `127.0.0.1` | Network interface binding (`127.0.0.1` or `0.0.0.0`) [web-app/src/hooks/useLocalApiServer.ts:22-23]() |
| `apiPrefix` | `/v1` | Base API routing prefix [web-app/src/hooks/useLocalApiServer.ts:28-29]() |
| `apiKey` | `""` | Shared secret for incoming client authentication [web-app/src/hooks/useLocalApiServer.ts:36-37]() |
| `proxyTimeout` | `600` | Upstream request timeout in seconds [web-app/src/hooks/useLocalApiServer.ts:44-45]() |

*Sources*: [web-app/src/hooks/useLocalApiServer.ts:6-49]()

---

## 5. Claude Code Integration

Jan provides a dedicated settings workflow and launcher for Claude Code integrations (`ClaudeCodeIntegration`) [web-app/src/routes/settings/claude-code.tsx:38-70](). 

When launching or running the helper utility:
1. Helper models (`big`, `medium`, `small`) and custom environment variables are retrieved from `useClaudeCodeModel` [web-app/src/routes/settings/claude-code.tsx:59-65]().
2. Inactive models required by the helper configuration are automatically started via `serviceHub.models().startModel` [web-app/src/routes/settings/claude-code.tsx:90-106]().
3. The Local API Server is started via `window.core?.api?.startServer` using the configured host, port, and proxy parameters [web-app/src/routes/settings/claude-code.tsx:141-150]().

*Sources*: [web-app/src/routes/settings/claude-code.tsx:38-183]()

---

