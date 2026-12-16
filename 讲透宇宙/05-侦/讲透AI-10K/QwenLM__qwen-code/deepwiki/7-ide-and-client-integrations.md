<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 7 IDE and Client Integrations · fetched 2026-11-19 -->

# IDE and Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/ui/commands/ideCommand.test.ts](packages/cli/src/ui/commands/ideCommand.test.ts)
- [packages/cli/src/ui/commands/ideCommand.ts](packages/cli/src/ui/commands/ideCommand.ts)
- [packages/core/src/ide/detect-ide.test.ts](packages/core/src/ide/detect-ide.test.ts)
- [packages/core/src/ide/detect-ide.ts](packages/core/src/ide/detect-ide.ts)
- [packages/core/src/ide/ide-client.test.ts](packages/core/src/ide/ide-client.test.ts)
- [packages/core/src/ide/ide-client.ts](packages/core/src/ide/ide-client.ts)
- [packages/core/src/ide/ide-installer.test.ts](packages/core/src/ide/ide-installer.test.ts)
- [packages/core/src/ide/ide-installer.ts](packages/core/src/ide/ide-installer.ts)
- [packages/core/src/ide/process-utils.test.ts](packages/core/src/ide/process-utils.test.ts)
- [packages/core/src/ide/process-utils.ts](packages/core/src/ide/process-utils.ts)
- [packages/vscode-ide-companion/src/commands/index.test.ts](packages/vscode-ide-companion/src/commands/index.test.ts)
- [packages/vscode-ide-companion/src/commands/index.ts](packages/vscode-ide-companion/src/commands/index.ts)
- [packages/vscode-ide-companion/src/constants/viewIds.ts](packages/vscode-ide-companion/src/constants/viewIds.ts)
- [packages/vscode-ide-companion/src/diff-manager.test.ts](packages/vscode-ide-companion/src/diff-manager.test.ts)
- [packages/vscode-ide-companion/src/diff-manager.ts](packages/vscode-ide-companion/src/diff-manager.ts)
- [packages/vscode-ide-companion/src/extension.test.ts](packages/vscode-ide-companion/src/extension.test.ts)
- [packages/vscode-ide-companion/src/extension.ts](packages/vscode-ide-companion/src/extension.ts)
- [packages/vscode-ide-companion/src/ide-server.test.ts](packages/vscode-ide-companion/src/ide-server.test.ts)
- [packages/vscode-ide-companion/src/ide-server.ts](packages/vscode-ide-companion/src/ide-server.ts)
- [packages/vscode-ide-companion/src/package.test.ts](packages/vscode-ide-companion/src/package.test.ts)
- [packages/vscode-ide-companion/src/types/webviewMessageTypes.ts](packages/vscode-ide-companion/src/types/webviewMessageTypes.ts)
- [packages/vscode-ide-companion/src/utils/editorGroupUtils.test.ts](packages/vscode-ide-companion/src/utils/editorGroupUtils.test.ts)
- [packages/vscode-ide-companion/src/utils/editorGroupUtils.ts](packages/vscode-ide-companion/src/utils/editorGroupUtils.ts)
- [packages/vscode-ide-companion/src/utils/file-path.test.ts](packages/vscode-ide-companion/src/utils/file-path.test.ts)
- [packages/vscode-ide-companion/src/utils/file-path.ts](packages/vscode-ide-companion/src/utils/file-path.ts)
- [packages/vscode-ide-companion/src/webview/handlers/FileMessageHandler.test.ts](packages/vscode-ide-companion/src/webview/handlers/FileMessageHandler.test.ts)
- [packages/vscode-ide-companion/src/webview/handlers/FileMessageHandler.ts](packages/vscode-ide-companion/src/webview/handlers/FileMessageHandler.ts)
- [packages/vscode-ide-companion/src/webview/handlers/MessageRouter.ts](packages/vscode-ide-companion/src/webview/handlers/MessageRouter.ts)
- [packages/vscode-ide-companion/src/webview/providers/ChatWebviewViewProvider.ts](packages/vscode-ide-companion/src/webview/providers/ChatWebviewViewProvider.ts)
- [packages/vscode-ide-companion/src/webview/providers/chatViewRegistration.test.ts](packages/vscode-ide-companion/src/webview/providers/chatViewRegistration.test.ts)
- [packages/vscode-ide-companion/src/webview/providers/chatViewRegistration.ts](packages/vscode-ide-companion/src/webview/providers/chatViewRegistration.ts)

</details>



## Purpose and Scope

This page serves as the parent index for how the Qwen Code CLI agent connects with Integrated Development Environments (IDEs), browsers, and embedded clients. The integration infrastructure bridges the natural language-driven CLI agent with the code entity domain inside editors through protocols such as the Model Context Protocol (MCP) and the Agent Communication Protocol (ACP).

For comprehensive technical details, please refer to the following child pages:
- [VS Code Extension](#7.1) — The `vscode-ide-companion` extension lifecycle, `IDEServer`, `DiffManager`, registered commands, `ReadonlyFileSystemProvider`, and `FileMessageHandler`.
- [Webview Chat Interface](#7.2) — The React chat webview inside VS Code, `EmbeddedApp`, `WebViewProvider` message bridge, `SessionMessageHandler`, session state, tool call display, and attachments.
- [Agent Communication Protocol](#7.3) — The ACP protocol between clients and the CLI: `AcpConnection`, session manager operations, `acpAgent`, `acp-bridge` control plane, and `QwenAgentManager` callbacks.
- [IDE Client (CLI Side)](#7.4) — `IdeClient` on the CLI side: singleton lifecycle, MCP transports, `openDiff`/`closeDiff`, `diffMutex`, connection state, workspace validation, and the `/ide` command.
- [Zed and JetBrains Integration](#7.5) — The Zed extension and JetBrains integration over ACP: the `--acp` flag, session lifecycle, installation, and troubleshooting.
- [Web Shell and Chrome Extension](#7.6) — Overview of browser-based clients: the `@qwen-code/web-shell` React app/component library for daemon sessions and the Chrome extension CDP bridge.

---

## High-Level Architecture

The IDE integration infrastructure relies on a Client-Server model where the editor hosts a companion server implementing MCP, while the CLI acts as the MCP client (`IdeClient`) [packages/core/src/ide/ide-client.ts:94-118](). Simultaneously, the Agent Communication Protocol (ACP) coordinates rich UI session synchronization.

### Diagram: Natural Language Space to Code Entity Space (Protocols & Transport)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Agent Space"]
        AgentLoop["AgentLoop"]
        IdeClient["IdeClient (packages/core/src/ide/ide-client.ts)"]
    end

    subgraph CodeEntitySpace["Code Entity & IDE Space"]
        IDEServer["IDEServer (packages/vscode-ide-companion/src/ide-server.ts)"]
        DiffManager["DiffManager (packages/vscode-ide-companion/src/diff-manager.ts)"]
        VSCodeEditor["VS Code Editor UI"]
    end

    AgentLoop -->|"requests change"| IdeClient
    IdeClient -->|"MCP StreamableHTTP/Stdio"| IDEServer
    IDEServer -->|"executes command"| DiffManager
    DiffManager -->|"renders diff"| VSCodeEditor
```

Sources: 
[packages/core/src/ide/ide-client.ts:94-118](), 
[packages/vscode-ide-companion/src/ide-server.ts:140-155](), 
[packages/vscode-ide-companion/src/diff-manager.ts:89-124]()

### Diagram: Core Code Modules and Component Mapping

```mermaid
graph TD
    IdeClientCode["IdeClient (packages/core/src/ide/ide-client.ts)"]
    IdeServerCode["IDEServer (packages/vscode-ide-companion/src/ide-server.ts)"]
    DiffManagerCode["DiffManager (packages/vscode-ide-companion/src/diff-manager.ts)"]
    IdeCommandCode["ideCommand (packages/cli/src/ui/commands/ideCommand.ts)"]
    DetectIdeCode["detectIde (packages/core/src/ide/detect-ide.ts)"]

    IdeCommandCode --> IdeClientCode
    IdeClientCode --> IdeServerCode
    IdeServerCode --> DiffManagerCode
    DetectIdeCode --> IdeClientCode
```

Sources: 
[packages/core/src/ide/ide-client.ts:94-138](), 
[packages/vscode-ide-companion/src/ide-server.ts:140-155](), 
[packages/vscode-ide-companion/src/diff-manager.ts:89-124](), 
[packages/cli/src/ui/commands/ideCommand.ts:143-163](), 
[packages/core/src/ide/detect-ide.ts:72-93]()

---

## Core Subsystems Overview

### 1. VS Code Companion Extension (`vscode-ide-companion`)
The companion extension packages an Express-based MCP server (`IDEServer`) that listens on an ephemeral port [packages/vscode-ide-companion/src/ide-server.ts:140-165](). It writes a secured connection lock file containing the port, workspace path, process ID, and an authentication token to `~/.qwen/ide/<port>.lock` [packages/vscode-ide-companion/src/ide-server.ts:63-104](). It also manages file diff views through `DiffManager` [packages/vscode-ide-companion/src/diff-manager.ts:89-124]() and readonly access via `ReadonlyFileSystemProvider` [packages/vscode-ide-companion/src/extension.ts:122-131]().
- For details, see [VS Code Extension](#7.1).

### 2. Webview Chat Interface
Provides a rich React-based chat webview embedded inside VS Code editors [packages/vscode-ide-companion/src/extension.ts:134-170](). It handles message routing via `WebViewProvider`, synchronizes session state, renders tool call execution blocks, and processes file attachments.
- For details, see [Webview Chat Interface](#7.2).

### 3. Agent Communication Protocol (ACP)
The protocol layer enabling structured communication between clients and the CLI process. It defines `AcpConnection`, session lifecycle hooks, and control plane management via `acp-bridge` [packages/vscode-ide-companion/src/extension.ts:25-27]().
- For details, see [Agent Communication Protocol](#7.3).

### 4. IDE Client (CLI Side)
The `IdeClient` singleton on the CLI side manages discovery, validation of workspace paths against the IDE environment, and MCP client transport initialization [packages/core/src/ide/ide-client.ts:94-138](). It synchronizes state and serializes diff requests using a `diffMutex` [packages/core/src/ide/ide-client.ts:112-117](). Users interact with this subsystem via the `/ide` command suite [packages/cli/src/ui/commands/ideCommand.ts:143-174]().
- For details, see [IDE Client (CLI Side)](#7.4).

### 5. Zed, JetBrains, and Browser Clients
Extends client connectivity beyond VS Code. Zed and JetBrains IDEs integrate via the `--acp` protocol flag and dedicated extensions [packages/vscode-ide-companion/src/extension.ts:25-27](). Browser-based clients use the `@qwen-code/web-shell` package and Chrome extension CDP bridges for remote daemon sessions.
- For details, see [Zed and JetBrains Integration](#7.5) and [Web Shell and Chrome Extension](#7.6).

---

## User Management Commands

Users manage the IDE integration directly from the terminal interface using the `/ide` command group [packages/cli/src/ui/commands/ideCommand.ts:143-174]() implemented in `packages/cli/src/ui/commands/ideCommand.ts`:
- `/ide status`: Checks connection status and lists detected open workspace files [packages/cli/src/ui/commands/ideCommand.ts:175-191]().
- `/ide install`: Programmatically installs the companion extension via `getIdeInstaller` [packages/core/src/ide/ide-installer.ts:151-162]() and `VsCodeInstaller` [packages/core/src/ide/ide-installer.ts:101-149]().
- `/ide enable` / `/ide disable`: Toggles the IDE mode integration flag in the configuration [packages/cli/src/ui/commands/ideCommand.ts:122-134]().

Sources: 
[packages/cli/src/ui/commands/ideCommand.ts:143-174](), 
[packages/core/src/ide/ide-installer.ts:101-162]()

---

## Related Child Pages

- [VS Code Extension](#7.1)
- [Webview Chat Interface](#7.2)
- [Agent Communication Protocol](#7.3)
- [IDE Client (CLI Side)](#7.4)
- [Zed and JetBrains Integration](#7.5)
- [Web Shell and Chrome Extension](#7.6)

---

