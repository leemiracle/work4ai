<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 16 Security and Capabilities · fetched 2026-11-19 -->

# Security and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/pages/docs/agent/permissions.mdx](docs/src/pages/docs/agent/permissions.mdx)
- [extensions/mlx-extension/rolldown.config.mjs](extensions/mlx-extension/rolldown.config.mjs)
- [extensions/mlx-extension/src/env.d.ts](extensions/mlx-extension/src/env.d.ts)
- [extensions/mlx-extension/tsconfig.json](extensions/mlx-extension/tsconfig.json)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src-tauri/build.rs](src-tauri/build.rs)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/capabilities/desktop.json](src-tauri/capabilities/desktop.json)
- [src-tauri/capabilities/log-app-window.json](src-tauri/capabilities/log-app-window.json)
- [src-tauri/capabilities/logs-window.json](src-tauri/capabilities/logs-window.json)
- [src-tauri/capabilities/mobile.json](src-tauri/capabilities/mobile.json)
- [src-tauri/capabilities/system-monitor-window.json](src-tauri/capabilities/system-monitor-window.json)
- [src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml](src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/appcontainer.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/handlers.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/mod.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/monitor.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/proc.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/tools/schema.rs)
- [src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs](src-tauri/plugins/tauri-plugin-agent-tools/src/workspace.rs)
- [vitest.config.ts](vitest.config.ts)

</details>



This document details Jan's security architecture, focusing on the Tauri capabilities system, plugin permission manifests, platform entitlements, engine signing, and the defense-in-depth security model of the desktop application and agent sandbox.

## Purpose and Scope

Jan implements a multi-layered security model to protect user data while supporting local AI inference, external API integrations, and autonomous agent capabilities. The security architecture relies on:

- **Tauri Capabilities**: Fine-grained access control mapping frontend windows to native Rust commands and plugins.
- **OS Keyring Integration**: Secure storage for sensitive provider API keys using native system secret stores.
- **Agent Sandbox and Isolation**: Kernel-level confinement (`Seatbelt`, `Bubblewrap`, `AppContainer`) and path-containment gates for autonomous agent tools.
- **Command Decomposition Gate**: Static analysis of shell commands to prevent privilege escalation or unauthorized system access during agent execution.

## Security Architecture Overview

Jan bridges the React frontend and native Rust backend via Tauri's secure IPC channel, while isolating untrusted agent tool executions through structured sandboxing policies.

**Diagram: Security Layers and Data Flow**

```mermaid
graph TB
    subgraph "Frontend Layer"
        DataProvider["DataProvider<br/>web-app/src/providers/DataProvider.tsx"]
        ChatTransport["Custom Chat Transport<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs"]
    end

    subgraph "Tauri Security Layer"
        Capabilities["Capabilities Manifest<br/>src-tauri/capabilities/default.json"]
        Keyring["OS Keyring<br/>src-tauri/Cargo.toml"]
    end

    subgraph "Agent Tool Sandbox"
        Gate["Permission Gate<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs"]
        Jail["OS Jail Backend<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs"]
        Sandbox["Path Sandbox<br/>src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs"]
    end

    DataProvider -->|"invoke('register_provider_config')"| Capabilities
    Capabilities -->|"Grants Access"| Keyring
    ChatTransport -->|"invoke('execute_tool')"| Gate
    Gate -->|"Validates Command/Path"| Sandbox
    Gate -->|"Spawns Confined Shell"| Jail
```

Sources:
- [src-tauri/capabilities/default.json:1-82]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/commands.rs:1-33]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:1-127]()

## Tauri Capabilities System and Plugin Manifests

Jan uses Tauri 2.0's capability and permission system to govern native API access. The `default.json` capability file maps the `main` window to specific plugin scopes and command endpoints [src-tauri/capabilities/default.json:1-10]().

### Default Capability Permissions
The `default` identifier unlocks necessary core modules and plugins for the desktop application [src-tauri/capabilities/default.json:3-35]().

| Category | Identifiers / Permissions | Description |
| :--- | :--- | :--- |
| **AI Inference** | `llamacpp:default`, `mlx` | Controls GGUF models and Apple Silicon servers [src-tauri/capabilities/default.json:30-36]() |
| **Data Storage** | `vector-db:default`, `rag:default`, `store:default` | Manages vector collections and key-value storage [src-tauri/capabilities/default.json:29-31]() |
| **Networking** | `http:default` | Restricts outgoing HTTP/HTTPS connections [src-tauri/capabilities/default.json:39-50]() |
| **System & Shell** | `shell:allow-spawn`, `os:default`, `hardware:default` | Handles process invocation and system monitoring [src-tauri/capabilities/default.json:18-34]() |
| **Agent Tools** | `agent-tools:default` | Exposes built-in tool execution and workspace management [src-tauri/capabilities/default.json:33]() |

Sources:
- [src-tauri/capabilities/default.json:1-82]()

## Agent Sandbox and Tool Security

When running autonomous agents via `tauri-plugin-agent-tools`, Jan enforces strict filesystem, network, and process boundaries to prevent unintended host modifications.

### Filesystem Containment (`sandbox.rs`)
Filesystem operations are validated against project roots and session scratch directories using `escapes_project`, `escapes_read_roots`, and `escapes_write_roots` [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-132]().
- **Path Resolution**: Relative paths are anchored to the active workspace. Absolute paths under `/tmp` are mapped into the session scratch area on Linux [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:143-156]().
- **Symlink Protection**: Paths are fully canonicalized to intercept directory traversal attempts (`..`) and symlink escapes [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-42]().

### OS-Level Confinement (`jail.rs`)
Shell execution (`bash` tool) is wrapped in kernel-level confinement mechanisms depending on the host operating system [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:1-27]().
- **macOS**: Uses `sandbox-exec` with Seatbelt profiles [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:36-41]().
- **Linux**: Uses `bubblewrap` (`bwrap`) namespaces, isolating the network and masking host directories [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:41-43]().
- **Windows**: Uses Windows `AppContainer` low-privilege tokens via `STARTUPINFOEX` process creation [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:43-44](), [src-tauri/plugins/tauri-plugin-agent-tools/Cargo.toml:119-122]().

### Execution Permission Gate (`gate.rs` and `cmdscan.rs`)
Tool calls pass through a permission gate (`GateContext` and `SessionGrants`) that evaluates policy denials, hidden paths, and read/write escapes [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:6-146]().
- **Command Decomposition**: `scan_command` reduces a shell command string into its base commands (e.g., `git status && rm -rf ~` yields `{git, rm}`) to prevent hidden privilege escalation behind pipes or substitutions [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-32]().
- **Opaque Constructs**: Commands whose behavior cannot be statically analyzed (`eval`, `sudo`, `xargs`, custom script blocks) are flagged as `CommandScan::Opaque`, forcing an interactive prompt [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:8-50]().

Sources:
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/sandbox.rs:8-156]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/jail.rs:1-44]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/gate.rs:6-146]()
- [src-tauri/plugins/tauri-plugin-agent-tools/src/tools/cmdscan.rs:1-50]()

## Secret Management

Jan avoids persisting sensitive API keys in the webview's `localStorage`. Instead, it utilizes the `keyring` crate to interface with native OS secret stores (Keychain on macOS, Credential Manager on Windows, Secret Service on Linux) [src-tauri/Cargo.toml:143-148]().

### Security Implementation
- **Provider Secrets**: IPC commands manage the bridge between the UI and native secret storage.
- **App Tokens**: Jan generates unique application tokens to authenticate internal API server requests.

**Diagram: Secret Access Sequence**

```mermaid
sequenceDiagram
    participant UI as Webview
    participant Rust as Tauri Command
    participant Keyring as OS Secret Store

    UI->>Rust: invoke('set_secret', { provider, key })
    Rust->>Keyring: Entry::new(service, user).set_password(key)
    Note over Rust, Keyring: Key is encrypted by OS storage

    UI->>Rust: invoke('get_secret', { provider })
    Rust->>Keyring: Entry::new(service, user).get_password()
    Keyring-->>Rust: decrypted_key
    Rust-->>UI: return key
```

Sources:
- [src-tauri/src/lib.rs:58-59]()
- [src-tauri/Cargo.toml:143-150]()

## Platform-Specific Security and Entitlements

### macOS (Apple Silicon)
For Apple Silicon, Jan requires specific entitlements to run the MLX inference server and utilizes private APIs for window management.
- **Private APIs**: `macOSPrivateApi` is enabled in application configurations.
- **MLX Capability**: A specific `mlx` capability grants window access to Apple Silicon hardware acceleration.

### Mobile (Android/iOS)
Security configurations for mobile focus on restricted features and protocol assets:
- **Feature Gating**: Mobile builds exclude heavy desktop features like `deep-link` and `hardware` detection, using a minimal `mobile` feature set.
- **Asset Protocol**: The `protocol-asset` feature is enabled to securely serve local files within the mobile sandbox.

Sources:
- [src-tauri/Cargo.toml:27-47]()
- [src-tauri/src/lib.rs:182-191]()

---

