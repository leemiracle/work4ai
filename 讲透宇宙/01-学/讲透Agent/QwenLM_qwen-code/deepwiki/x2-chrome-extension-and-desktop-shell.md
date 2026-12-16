<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Chrome Extension and Desktop Shell · fetched 2026-11-13 -->

# Chrome Extension and Desktop Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/create-desktop-update-manifest.mjs](.github/scripts/create-desktop-update-manifest.mjs)
- [.github/scripts/create-electron-bridge-manifest.mjs](.github/scripts/create-electron-bridge-manifest.mjs)
- [.github/workflows/desktop-packaging-check.yml](.github/workflows/desktop-packaging-check.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [.github/workflows/sync-desktop-to-oss.yml](.github/workflows/sync-desktop-to-oss.yml)
- [docs/design/2026-07-31-desktop-web-shell-release.md](docs/design/2026-07-31-desktop-web-shell-release.md)
- [docs/design/desktop-electron-to-tauri-update-bridge.md](docs/design/desktop-electron-to-tauri-update-bridge.md)
- [docs/developers/daemon/02-serve-runtime.md](docs/developers/daemon/02-serve-runtime.md)
- [docs/developers/daemon/12-auth-security.md](docs/developers/daemon/12-auth-security.md)
- [docs/developers/daemon/17-configuration.md](docs/developers/daemon/17-configuration.md)
- [docs/developers/daemon/20-quickstart-operations.md](docs/developers/daemon/20-quickstart-operations.md)
- [docs/developers/qwen-serve-protocol.md](docs/developers/qwen-serve-protocol.md)
- [docs/users/qwen-serve.md](docs/users/qwen-serve.md)
- [integration-tests/cli/qwen-serve-routes.test.ts](integration-tests/cli/qwen-serve-routes.test.ts)
- [packages/cli/src/commands/serve.test.ts](packages/cli/src/commands/serve.test.ts)
- [packages/cli/src/commands/serve.ts](packages/cli/src/commands/serve.ts)
- [packages/cli/src/config/environment.test.ts](packages/cli/src/config/environment.test.ts)
- [packages/cli/src/config/environment.ts](packages/cli/src/config/environment.ts)
- [packages/cli/src/config/shared-env-keys.test.ts](packages/cli/src/config/shared-env-keys.test.ts)
- [packages/cli/src/config/shared-env-keys.ts](packages/cli/src/config/shared-env-keys.ts)
- [packages/cli/src/serve/capabilities.ts](packages/cli/src/serve/capabilities.ts)
- [packages/cli/src/serve/fast-path-settings.ts](packages/cli/src/serve/fast-path-settings.ts)
- [packages/cli/src/serve/fast-path.test.ts](packages/cli/src/serve/fast-path.test.ts)
- [packages/cli/src/serve/fast-path.ts](packages/cli/src/serve/fast-path.ts)
- [packages/cli/src/serve/process-env-guard.test.ts](packages/cli/src/serve/process-env-guard.test.ts)
- [packages/cli/src/serve/run-qwen-serve.test.ts](packages/cli/src/serve/run-qwen-serve.test.ts)
- [packages/cli/src/serve/run-qwen-serve.ts](packages/cli/src/serve/run-qwen-serve.ts)
- [packages/cli/src/serve/server.test.ts](packages/cli/src/serve/server.test.ts)
- [packages/cli/src/serve/server.ts](packages/cli/src/serve/server.ts)
- [packages/cli/src/serve/types.ts](packages/cli/src/serve/types.ts)
- [packages/desktop/README.md](packages/desktop/README.md)
- [packages/sdk-typescript/src/daemon/DaemonClient.ts](packages/sdk-typescript/src/daemon/DaemonClient.ts)
- [packages/sdk-typescript/src/daemon/DaemonSessionClient.ts](packages/sdk-typescript/src/daemon/DaemonSessionClient.ts)
- [packages/sdk-typescript/src/daemon/index.ts](packages/sdk-typescript/src/daemon/index.ts)
- [packages/sdk-typescript/src/daemon/types.ts](packages/sdk-typescript/src/daemon/types.ts)
- [packages/sdk-typescript/src/index.ts](packages/sdk-typescript/src/index.ts)
- [packages/sdk-typescript/test/unit/DaemonClient.test.ts](packages/sdk-typescript/test/unit/DaemonClient.test.ts)
- [packages/sdk-typescript/test/unit/DaemonSessionClient.test.ts](packages/sdk-typescript/test/unit/DaemonSessionClient.test.ts)
- [scripts/tests/desktop-isolation.test.js](scripts/tests/desktop-isolation.test.js)
- [scripts/tests/desktop-oss-workflow.test.js](scripts/tests/desktop-oss-workflow.test.js)

</details>



## Purpose and Scope
This document specifies the technical architecture for browser extension connectivity and desktop application hosting within `qwen-code`. It covers the Chrome extension service worker CDP (Chrome DevTools Protocol) tunnel mechanics, the CORS and `--allow-origin` policy enforcement rules for cross-origin browser clients, and the Tauri desktop shell (`packages/desktop`) that embeds the Web Shell while spawning `qwen serve` on an ephemeral port.

---

## 1. Chrome Extension CDP Bridge & Origin Security

Browser-based clients communicating with a running `qwen serve` instance face strict Same-Origin Policy (SOP) and CORS restrictions. To allow browser extensions and Web Shell instances running on separate origins to interact with the daemon safely, the server implements an explicit allowlist pattern via `--allow-origin` and a dedicated CORS and bearer validation pipeline.

The Chrome extension utilizes a background service worker to tunnel CDP commands or REST/SSE requests to the local daemon. Because extensions operate under `chrome-extension://` schemes, cross-origin requests are blocked by default unless the daemon is explicitly configured with matching origin patterns [docs/developers/qwen-serve-protocol.md:33-40]().

```mermaid
graph TD
    CE["ChromeExtensionWorker"] -->|"HTTP/SSE Requests"| FA["allowOriginCors"]
    FA -->|"CORS Validation"| BA["bearerAuth"]
    BA -->|"Authenticated"| RS["runQwenServe"]
    RS -->|"CDP Tunnel / API"| WS["WorkspaceRuntime"]

    subgraph "Natural Language Space: Origin Enforcement"
        CE
    end
    subgraph "Code Entity Space: packages/cli/src/serve/"
        FA
        BA
        RS
        WS
    end
```
*Diagram 1: Chrome Extension Request Pipeline mapping natural language routing concepts to `packages/cli/src/serve/` functions.*

Sources: `docs/developers/qwen-serve-protocol.md:33-40](), [packages/cli/src/serve/run-qwen-serve.ts:134-141](), [packages/cli/src/serve/server.ts:42-50()`

---

## 2. CORS and `--allow-origin` Enforcement

When a browser client sends an `Origin` header to the daemon, the request is evaluated against the CORS policy engine. By default, any non-matching cross-origin request is rejected with a `403` status code (`Request denied by CORS policy`) [docs/developers/qwen-serve-protocol.md:33-40]().

- **Same-Origin Exception**: Requests where the `Origin` matches the direct socket scheme and normalized `Host` authority are allowed if accompanied by a valid bearer token [docs/developers/qwen-serve-protocol.md:33-40]().
- **Pattern Matching**: Operators pass `--allow-origin <pattern>` (repeatable) at boot to populate `MutableOriginAllowlist` instances handled by `allowOriginCors` [packages/cli/src/serve/run-qwen-serve.ts:134-141](), [packages/cli/src/serve/server.ts:48-48]().
- **Pre-auth Routes**: Static Web Shell documents (`/assets/*`, `/manifest.webmanifest`, `/sw.js`, and `/mcp-app-sandbox`) bypass bearer authentication to allow initial application loading [docs/developers/qwen-serve-protocol.md:33-40]().

Sources: `docs/developers/qwen-serve-protocol.md:33-40](), [packages/cli/src/serve/run-qwen-serve.ts:134-141](), [packages/cli/src/serve/server.ts:42-50()`

---

## 3. Tauri Desktop Shell Architecture

The Tauri desktop application (`packages/desktop`) wraps the Web Shell UI in a native desktop window container and manages the lifecycle of a local `qwen serve` background process.

### Ephemeral Port Lifecycle
Instead of binding to a hardcoded port that could conflict with other local services, the desktop shell launches `qwen serve` with `--port 0` [packages/cli/src/integration-tests/cli/qwen-serve-routes.test.ts:172-174](). 

1. **Process Spawn**: The Tauri Rust backend executes the `qwen` binary with `serve --port 0`.
2. **Port Discovery**: The background daemon binds to an ephemeral loopback port allocated by the OS and outputs its bound address and ephemeral bearer token.
3. **Webview Initialization**: The Tauri webview points its local navigation target to the dynamically assigned loopback URL, appending the generated token via the fragment identifier (`#token=...`) [docs/developers/qwen-serve-protocol.md:23-23]().
4. **Graceful Shutdown**: When the desktop window is closed, the Tauri host process sends a termination signal to shut down the child `qwen serve` daemon process.

```mermaid
graph TD
    TR["TauriDesktopBackend"] -->|"Spawn qwen serve --port 0"| RS["runQwenServe"]
    RS -->|"Dynamic OS Port Binding"| EP["EphemeralPortAllocator"]
    EP -->|"Return Bound URL & Token"| WV["TauriWebView"]
    WV -->|"Connects via HTTP/SSE"| DS["DaemonSessionClient"]

    subgraph "Desktop Shell Lifecycle"
        TR
        EP
        WV
    end
    subgraph "Daemon Runtime Space"
        RS
        DS
    end
```
*Diagram 2: Desktop Shell Process Spawning and Ephemeral Port Binding Data Flow.*

Sources: `docs/developers/qwen-serve-protocol.md:23-23](), [packages/cli/src/serve/run-qwen-serve.ts:1-184](), [integration-tests/cli/qwen-serve-routes.test.ts:168-176()`

---

