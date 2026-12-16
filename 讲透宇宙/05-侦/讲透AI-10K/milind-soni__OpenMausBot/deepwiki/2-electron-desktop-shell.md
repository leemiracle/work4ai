<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 2 Electron Desktop Shell · fetched 2026-11-19 -->

# Electron Desktop Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The Electron layer serves as the host environment for OpenMausBot, providing the native desktop container that bridges the React frontend with the macOS, Windows, and Linux operating systems. It manages the application lifecycle, orchestrates the background Node.js harness server, and provides a secure IPC bridge for native capabilities like screen capture, speech recognition, and system permissions [electron/main.mjs:1-78](), [electron/preload.cjs:1-125]().

## Architecture Overview

OpenMausBot utilizes a multi-process architecture where the Electron Main process (`electron/main.mjs`) acts as the supervisor. It is responsible for spawning the Harness Server, managing native helpers, and provisioning secure IPC communication channels [electron/main.mjs:1-24]().

### Process Relationship Diagram

This diagram illustrates how the Electron Main process connects the web-based frontend to the underlying system and background services.

```mermaid
graph TD
    subgraph "ElectronMainProcess[electron/main.mjs]"
        Main["mainProcess"]
        IPC["ipcMainHandlers"]
        CUA_M["cuaModule[electron/cua.mjs]"]
    end

    subgraph "RendererProcess[React]"
        UI["FrontendShell[src/App.tsx]"]
        Preload["preloadBridge[electron/preload.cjs]"]
    end

    subgraph "BackgroundServices"
        Harness["HarnessServer[server/index.ts]"]
        Speech["speechHelper[Swift]"]
        Perm["permHelper[Swift]"]
        CUA_D["cuaDriver[RustDaemon]"]
    end

    UI <--> Preload
    Preload <--> IPC
    Main -- "forks" --> Harness
    Main -- "spawns" --> Speech
    Main -- "spawns" --> Perm
    CUA_M -- "manages" --> CUA_D
```

**Sources:**
- `electron/main.mjs:1-50`()
- `electron/preload.cjs:1-13`()
- `electron/cua.mjs:1-8`()

---

## The Preload Bridge (`window.ogb`)

To maintain security, the application uses `contextIsolation`. The renderer frontend cannot access Node.js or Electron internals directly. Instead, it interacts with a narrow API surface exposed via `electron/preload.cjs` under the `window.ogb` namespace [electron/preload.cjs:1-3](), [src/types/ogb.d.ts:113-115]().

| Method | Description |
| :--- | :--- |
| `screenFrame()` | Captures a single frame of the primary display for the UI preview. [electron/preload.cjs:119-119]() |
| `companion` | Exposes companion sidecar status, pairing tokens, and Cloudflare tunnel management. [electron/preload.cjs:80-89]() |
| `routines.keepAwake()` | Controls power assertions to keep the computer awake for scheduled automation routines. [electron/preload.cjs:92-95]() |
| `androidDevice.status()` | Polls for physical USB Android devices via ADB integration. [electron/preload.cjs:121-125]() |
| `workspaces` | Manages local workspace paths and native switching menus. [electron/preload.cjs:58-61]() |

**Sources:**
- `electron/preload.cjs:13-125`()
- `src/types/ogb.d.ts:113-180`()

---

## Sub-Topics & Child Page Links

The Electron Desktop Shell is organized into several modular subsystems covering process supervision, low-level drivers, platform helpers, secure tunneling, and enterprise computer management.

### 2.1 Main Process & IPC
The main process lifecycle (`electron/main.mjs`) initializes the application window, coordinates single-instance locks, manages window state persistence, and handles secure file saving [electron/main.mjs:21-140](). It also supervises the Node.js harness server through port-hunting and diagnostics emission [electron/main.mjs:14-25]().

For details, see [Main Process & IPC](#2.1).

### 2.2 CUA Driver Integration
The Computer Use Agent (CUA) integration (`electron/cua.mjs`) manages the lifecycle of the `cua-driver` daemon, handling platform-specific constraints such as Linux Xorg and Wayland security gates, capability checking (`capabilities.cjs`), and local computer session provisioning [electron/main.mjs:8-9](), [electron/cua.mjs:1-8]().

For details, see [CUA Driver Integration](#2.2).

### 2.3 Native macOS Helpers: Speech & Permissions
OpenMausBot bundles Swift-compiled binaries (`speech-helper` and `perm-helper`) to interact natively with macOS system frameworks. The speech module (`electron/speech.mjs`) coordinates on-device transcription, while permission helpers manage TCC access for screen recording and accessibility [electron/main.mjs:10-18]().

For details, see [Native macOS Helpers: Speech & Permissions](#2.3).

### 2.4 Companion Tunnel & Managed Endpoints
To support mobile apps and remote pairing, the desktop shell manages background tunnels using `cloudflared` (`electron/managed-companion-tunnel.mjs`), handles companion account service authentication (`electron/companion-account-service.mjs`), and routes connections through control-plane clients [electron/main.mjs:36-68]().

For details, see [Companion Tunnel & Managed Endpoints](#2.4).

### 2.5 Shared Computers, Managed Desktop & Org Branding
Enterprise and multi-user deployments utilize shared computer access (`electron/shared-computer-access.mjs`), managed desktop clients and relays (`electron/managed-desktop.mjs`), organization branding hooks, and company backup scheduling [electron/main.mjs:73-77]().

For details, see [Shared Computers, Managed Desktop & Org Branding](#2.5).

---

## Code Entity Map: IPC Surface

This diagram bridges natural language requests from the renderer UI to specific code entities and IPC handlers within the Electron main process.

```mermaid
graph LR
    subgraph "RendererBridge[electron/preload.cjs]"
        R1["ogb.screenFrame"]
        R2["ogb.localControl.status"]
        R3["ogb.androidDevice.status"]
    end

    subgraph "MainProcessHandlers[electron/main.mjs]"
        H1["ipcMainHandleScreenFrame"]
        H2["ipcMainHandleCuaLinuxStatus[electron/cua.mjs]"]
        H3["ipcMainHandleAndroidStatus[electron/android-device.mjs]"]
    end

    subgraph "NativeImplementationEntities"
        E1["desktopCapturerGetSources"]
        E2["startCua / registerCuaIpc"]
        E3["createAndroidDeviceController"]
    end

    R1 --> H1 --> E1
    R2 --> H2 --> E2
    R3 --> H3 --> E3
```

**Sources:**
- `electron/main.mjs:1-12`()
- `electron/preload.cjs:53-125`()
- `electron/android-device.mjs:1-15`()

---

## Shutdown Sequence

The shell ensures a clean exit by intercepting the `before-quit` event. It explicitly terminates child processes, releasing the CUA daemon via `stopCua()` and shutting down native helpers (`finishSpeech()`, `stopSpeech()`) before the main process exits, preventing zombie driver processes or orphaned input hooks [electron/main.mjs:8-11](), [electron/cua.mjs:1-8](), [electron/speech.mjs:1-15]().

**Sources:**
- `electron/main.mjs:1-15`()
- `electron/cua.mjs:1-8`()
- `electron/speech.mjs:1-15`()

---

