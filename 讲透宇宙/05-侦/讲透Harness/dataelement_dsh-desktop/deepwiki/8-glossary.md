<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [build/harness-node-entry.mjs](build/harness-node-entry.mjs)
- [docs/images/wechat-group-20260815.png](docs/images/wechat-group-20260815.png)
- [package.json](package.json)
- [patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-layout+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch)
- [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch](patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch)
- [src/main/index.ts](src/main/index.ts)
- [src/main/mobile/lan-mobile-bridge.ts](src/main/mobile/lan-mobile-bridge.ts)
- [src/main/mobile/lan-mobile-pages.ts](src/main/mobile/lan-mobile-pages.ts)
- [src/main/runtime/harness-runtime.ts](src/main/runtime/harness-runtime.ts)
- [src/shared/contracts.ts](src/shared/contracts.ts)
- [test/model-picker-patch.test.ts](test/model-picker-patch.test.ts)
- [test/onboarding-patch.test.ts](test/onboarding-patch.test.ts)
- [test/release.test.ts](test/release.test.ts)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the DSH Desktop codebase. It serves as a reference for onboarding engineers to understand the relationship between system concepts and their implementation in code.

## Core System Concepts

### Harness (DeepSeek Harness)
The upstream agent runtime and web interface that DSH Desktop wraps. The desktop application manages the lifecycle of a Harness instance as a child process.
*   **Implementation**: Defined as a `HarnessRuntime` class that handles spawning and health-checks [src/main/runtime/harness-runtime.ts:71-80]().
*   **Entry Point**: The application locates the Harness CLI at `lib/bin.js` within the `@deepseek-ai/dsh` package [src/main/index.ts:103-116]().

### Host-Guest Architecture
The relationship between the Electron Main process (Host) and the Harness process (Guest).
*   **Host**: Responsible for window management, security policies, and update orchestration [src/main/index.ts:28-34]().
*   **Guest**: The `HarnessRuntime` which executes the actual AI agent logic and serves the Web UI via a local loopback address [src/main/runtime/harness-runtime.ts:118-125]().

### Launch Root
A specific directory within the Electron `userData` path where Harness stores its persistent state, including profiles, sessions, and plugins.
*   **Function**: `ensureLaunchRoot` creates and validates this directory at startup [src/main/index.ts:18-18]().
*   **Pathing**: Typically located at `appData/dsh-desktop/launch-root` to ensure user data survives application updates [src/main/index.ts:51-64]().

### Patch-Package Pipeline
A build-time mechanism to modify upstream `@deepseek-ai` node modules without maintaining a fork. Patches are stored in the `patches/` directory and applied during `npm install`.
*   **Key Patches**:
    *   `dsh-client-ui-sidebar`: Customizes branding and macOS traffic light spacing [patches/@deepseek-ai+dsh-client-ui-sidebar+0.1.0-rc.6.patch:1-10]().
    *   `dsh-client-ui-settings-models`: Implements the `SETTINGS_PROVIDER_PRIORITY` and model onboarding flow [patches/@deepseek-ai+dsh-client-ui-settings-models+0.1.0-rc.6.patch:63-81]().

---

## Process & Runtime Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Runtime Phase** | The current state of the Harness process (idle, starting, ready, stopping, failed). | [src/shared/contracts.ts:1-6]() |
| **Loopback Port** | A random TCP port reserved on `127.0.0.1` for the Harness web server to prevent conflicts. | [src/main/runtime/harness-runtime.ts:118-119]() |
| **Harness Node Entry** | A bootloader script (`harness-node-entry.mjs`) used to launch Harness with specific Node flags. | [src/main/index.ts:123-127]() |
| **Expose Internals** | A Node.js flag (`--expose-internals`) required by Harness for certain runtime capabilities, granted only to the child process. | [src/main/runtime/harness-runtime.ts:63-69]() |

### Runtime Lifecycle Diagram
This diagram bridges the natural language "Startup Flow" to the code entities in `HarnessRuntime`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Starts App"] --> B["Initialize Filesystem"]
        B --> C["Spawn Harness"]
        C --> D["Wait for Web Server"]
        D --> E["Show UI"]
    end

    subgraph "Code Entity Space"
        C1["ensureLaunchRoot()"] --> C2["HarnessRuntime.start()"]
        C2 --> C3["reservePort()"]
        C3 --> C4["spawn(nodeExecutablePath, args)"]
        C4 --> C5["waitUntilReady(url)"]
        C5 --> C6["openHarness(url)"]
    end

    B -.-> C1
    C -.-> C2
    C -.-> C4
    D -.-> C5
    E -.-> C6
```
**Sources**: [src/main/index.ts:221-224](), [src/main/runtime/harness-runtime.ts:92-189](), [src/main/state/launch-root.ts]()

---

## LAN Mobile Integration Terms

### LAN Mobile Bridge
An HTTP server within the desktop app that allows mobile devices on the same local network to control the desktop agent.
*   **Implementation**: `LanMobileBridge` class [src/main/mobile/lan-mobile-bridge.ts:50-61]().
*   **Security**: Uses `isPrivateAddress` and `isLoopbackAddress` to filter traffic [src/main/mobile/lan-mobile-bridge.ts:127-128]().

### Pairing Token
A cryptographically random `base64url` string used to authorize a mobile connection.
*   **Lifecycle**: Rotated via `rotatePairingToken()` and expires after `PAIRING_TTL_MS` (5 minutes) [src/main/mobile/lan-mobile-bridge.ts:112-115]().

### RPC Proxy
The bridge forwards a restricted set of commands (e.g., `session.prompt`, `workspace.list`) from the mobile UI to the Harness instance.
*   **Allowlist**: Defined in `RPC_ALLOWLIST` to prevent unauthorized actions [src/main/mobile/lan-mobile-bridge.ts:12-19]().

### Mobile Bridge Data Flow
Associating the networking concepts with the server implementation in `LanMobileBridge`.

```mermaid
sequenceDiagram
    participant M as Mobile Browser
    participant B as LanMobileBridge (HTTP Server)
    participant H as Harness (Guest Process)

    Note over M, B: Pairing via QR Code
    M->>B: GET /pair?token=...
    B->>B: verifySameOrigin()
    B->>B: timingSafeEqual(token)
    B-->>M: renderMobilePage()

    Note over M, B: Command Execution
    M->>B: POST /rpc (session.prompt)
    B->>B: RPC_ALLOWLIST.has(method)
    B->>H: Forward to 127.0.0.1:port
    H-->>B: Response
    B-->>M: JSON Result
```
**Sources**: [src/main/mobile/lan-mobile-bridge.ts:12-19](), [src/main/mobile/lan-mobile-bridge.ts:70-82](), [src/main/mobile/lan-mobile-pages.ts:5-6]()

---

## Packaging & Release Terms

### Artifact Name
The naming convention for generated installers, ensuring stability for update metadata.
*   **Format**: `dsh-desktop-${os}-${arch}.${ext}` [package.json:124-124]().
*   **Windows Setup**: `dsh-desktop-windows-${arch}-setup.${ext}` [package.json:151-151]().

### Development Channel
An isolated build configuration used for internal testing, using a separate `appId` and `userData` path.
*   **App ID**: `io.dsh.desktop.dev` [test/release.test.ts:159-159]().
*   **User Data**: `dsh-desktop-dev` [src/main/index.ts:52-55]().

### Blockmap
Files (`.blockmap`) generated by `electron-builder` to support differential updates, allowing users to download only the changed parts of the application [test/release.test.ts:120-122]().

**Sources**: [package.json:78-158](), [test/release.test.ts:7-11](), [test/release.test.ts:45-76]()