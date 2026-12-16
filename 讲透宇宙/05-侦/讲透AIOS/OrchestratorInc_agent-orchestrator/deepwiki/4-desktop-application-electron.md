<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 4 Desktop Application (Electron) · fetched 2026-11-16 -->

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)

</details>



This section provides a high-level overview of the desktop application built with Electron for Agent Orchestrator. The desktop app integrates tightly with the local Go daemon and offers a rich user interface using React. It consists of several coordinated parts: the Electron main process, a safe preload bridge exposing native functionality to the renderer, the React-based renderer UI, and packaging for distribution. Detailed technical aspects are covered in dedicated child pages linked below.

---

## Architecture Overview

The desktop application is structured in classical Electron style with three main components:

- **Main Process**: This is the Node.js environment that controls the app lifecycle, window creation, daemon supervision, IPC protocols, keyboard shortcuts, notifications, and more.
- **Preload Bridge**: A secure bridge injected into renderer web pages to expose limited Electron and app-specific APIs via the global `window.ao` object, enabling controlled communication between renderer and main process.
- **Renderer (React UI)**: The user interface is implemented as a modern React Single Page Application, running in the browser context provided by the Electron window and communicating with main and backend services through the preload bridge.

The main process is defined in `frontend/src/main.ts` and orchestrates starting and supervising the local backend daemon, as well as setting up protocol handlers and preload contexts. The preload script (`frontend/src/preload.ts`) exposes a rich API surface, including daemon control, editor handoff, telemetry, browser embedding, and shortcut handling. The renderer UI consumes this via a typed bridge proxy (`frontend/src/renderer/lib/bridge.ts`) and delivers the user experience.

The browser embedding subsystem, which hosts Chromium `BrowserView` components for agent browsing and annotation, is managed partially by main process modules and exposed for consumption by the renderer.

Packaging and update management is implemented with Electron Forge using custom build and maker configurations defined in the repository, supporting multiple platforms and auto-update features.

---

## Main Process

The main process lifecycle starts in `frontend/src/main.ts`. It handles:

- Launching and supervising the Go daemon process providing the core HTTP API backend.
- Setting up Electron app lifecycle events, windows, menus, and IPC channels.
- Implementing a rich preload protocol to expose controlled APIs safely to the renderer.
- Managing app-level features like keyboard shortcuts, tray integration, notifications, Sentry error reporting, telemetry, and cloud sign-in.
- Handling Electron protocols and resource interception necessary for integrated browser views.

This ensures the renderer UI remains decoupled from Node.js internals but fully empowered through the controlled preload bridge.

For complete technical details about the main process lifecycle, daemon supervision, IPC bridge, shortcuts, and notifications, see the child page [Main Process & IPC Bridge](#4.1).

---

## Preload Bridge

Electron security best practices dictate that direct access to Node.js or Electron APIs from the renderer context is unsafe. Instead, the preload script, loaded into the renderer context, exposes a carefully curated API surface via `window.ao`. This bridge exposes desktop app facilities such as:

- Daemon lifecycle operations (`start`, `stop`, `getStatus`).
- Editor handoff support (e.g., opening files in external editors).
- Telemetry bootstrap and policy settings.
- Browser embedding navigation, tab management, find-in-page, developer tools toggling.
- Shortcuts and settings event handlers.
- Clipboard operations and menu actions.

This division allows the React renderer to run in a secure sandbox, communicating asynchronously with Electron native code via IPC under the hood.

The preload bridge is implemented in `frontend/src/preload.ts` and designed to mirror the interfaces expected by the renderer. The React components access this API through the typed proxy exposed in `frontend/src/renderer/lib/bridge.ts`.

For more details on the preload API surface and IPC contracts, see [Main Process & IPC Bridge](#4.1).

---

## Renderer React Application

The renderer is a React-based frontend application running in Electron's renderer process. It communicates with the backend and main process exclusively via the preload bridge. The UI layers include:

- Browsing and interacting with agent sessions.
- Embedded browser panels featuring multi-tabbed Chromium views with annotation.
- Settings and update management interfaces.
- Terminal emulation and session controls.
- Rich Kanban-style task boards and session inspectors.

A complexity of the renderer is managing embedded Chromium BrowserViews which run isolated web runtime environments for agent browsing (managed by the main process but controlled via IPC and React state).

The renderer code relies heavily on hooks like `useBrowserView.ts` to mediate state synchronization with the browser runtime exposed by main process modules.

For detailed exploration of the renderer UI and its browser embedding, see the child pages [Embedded Browser & Annotations](#4.2) and [Updates & Packaging](#4.3).

---

## Packaging & Update System

The Electron application uses Electron Forge for packaging and creating distributable installers across platforms including macOS, Windows, and Linux.

Key aspects handled in packaging include:

- Build pipelines for the desktop app assets, including the daemon, tmux binaries, and browser runtime.
- Configuration of maker targets such as DMG (macOS), NSIS (Windows), AppImage (Linux).
- Integration of auto-updater logic with update preferences UI, update notifications, and restart flows.
- Release workflows configured to produce and publish signed official releases.

The packaging setup is driven by scripts and configs referenced in `package.json` and build-related scripts in the `scripts/` directory.

Further detailed explanations about packaging configuration, auto-update integration, and release automation are in the child page [Updates & Packaging](#4.3).

---

## Crystal View: System Components and Code Entities

```mermaid
flowchart TB
	subgraph ElectronApp
		MainProcess["Main Process\n(frontend/src/main.ts)"]
		PreloadBridge["Preload Bridge\n(frontend/src/preload.ts)"]
		RendererUI["Renderer React App\n(frontend/src/renderer/)"]
	end

	subgraph BackendDaemon
		GoDaemon["Local Go Daemon\nProvides REST API"]
	end

	MainProcess -->|Manages| GoDaemon
	MainProcess -->|Exposes secure APIs| PreloadBridge
	PreloadBridge -->|Typed APIs| RendererUI
	RendererUI -->|Control & UI| PreloadBridge
	RendererUI -->|Native UI & React Components| RendererUI
	RendererUI ---|Calls APIs| MainProcess
```

---

## Browser Embedding High-level Interaction

```mermaid
flowchart LR
	MainProcess[Main Process\n(browser-view-host.ts)]
	EmbeddedBrowser[Embedded Browser Views]
	AnnotationSubsystem[Annotations & Profiles]
	RendererUI[Renderer Components\n(BrowserPanel, Hooks)]

	MainProcess -->|Creates & manages| EmbeddedBrowser
	EmbeddedBrowser -->|Exposes state & events| RendererUI
	RendererUI -->|Sends commands| MainProcess
	EmbeddedBrowser --> AnnotationSubsystem
	AnnotationSubsystem --> RendererUI
```

---

## Summary & Child Pages

This parent page provides a structured view of the entire Electron desktop app and its major subsystems. For deep dives into specific aspects, refer to the following child pages:

- **[Main Process & IPC Bridge](#4.1)** — Lifecycle and flows in `main.ts`, daemon supervision, IPC protocol definitions, preload API, command shortcuts, and notifications.
- **[Embedded Browser & Annotations](#4.2)** — BrowserViewHost implementation details, Chromium DevTools Protocol integration, BrowserPanel UI in React, profiles management, import features, and annotation handling.
- **[Updates & Packaging](#4.3)** — Auto-update service, settings UI, release notes, Electron Forge configuration, makers for different OSes, and automated release workflows.

---

**Sources:**  
- `frontend/src/main.ts:1-172`  
- `frontend/src/preload.ts:1-184`  
- `frontend/src/renderer/lib/bridge.ts:1-66`  
- `frontend/package.json:1-142`  
- `frontend/src/main/browser-view-host.ts:1-255`  
- `frontend/src/renderer/hooks/useBrowserView.ts:1-195`  
- `frontend/src/renderer/components/BrowserPanel.tsx:1-168`

---

