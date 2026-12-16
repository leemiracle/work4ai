<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 8 Browser Pane & AI Agent Features · fetched 2026-11-19 -->

# Browser Pane & AI Agent Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/browser/agent-browser/agent-browser-bridge.ts](src/main/browser/agent-browser/agent-browser-bridge.ts)
- [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts](src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts)
- [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts](src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts)
- [src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts](src/main/browser/backends/offscreen-browser-backend-free.electron.test.ts)
- [src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts](src/main/browser/backends/offscreen-browser-backend-lifecycle.test.ts)
- [src/main/browser/backends/offscreen-browser-backend.ts](src/main/browser/backends/offscreen-browser-backend.ts)
- [src/main/browser/backends/offscreen-page-idle-freeing.ts](src/main/browser/backends/offscreen-page-idle-freeing.ts)
- [src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts](src/main/browser/backends/testing/offscreen-page-free-electron-fixture.ts)
- [src/main/browser/extensions/browser-extension-startup.ts](src/main/browser/extensions/browser-extension-startup.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.test.ts)
- [src/main/browser/extensions/installation/browser-extension-webstore-install.ts](src/main/browser/extensions/installation/browser-extension-webstore-install.ts)
- [src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts](src/main/browser/extensions/permissions/browser-extension-settings-prompt-lifetime.test.ts)
- [src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts](src/main/browser/extensions/tabs-and-windows/browser-extension-tab-lifecycle.ts)
- [src/main/browser/extensions/web-store/browser-extension-webstore-service.ts](src/main/browser/extensions/web-store/browser-extension-webstore-service.ts)
- [src/main/runtime/browser/commands/browser-command-contracts.ts](src/main/runtime/browser/commands/browser-command-contracts.ts)
- [src/main/runtime/browser/commands/browser-command-targets.ts](src/main/runtime/browser/commands/browser-command-targets.ts)
- [src/main/runtime/terminal/driver/terminal-driver-resources.ts](src/main/runtime/terminal/driver/terminal-driver-resources.ts)
- [src/main/startup/main-process-ready-foundation.ts](src/main/startup/main-process-ready-foundation.ts)

</details>



Orca integrates a full-featured browser pane with advanced AI agent tracking capabilities. This combined system enables seamless in-IDE web browsing with session isolation, offscreen/headless execution (`OffscreenBrowserBackend`), and element "grab" functionality while simultaneously monitoring AI agent activity across multiple platforms [src/main/browser/backends/offscreen-browser-backend.ts:30]().

This page provides a high-level overview of these capabilities and links to dedicated child pages covering system internals, lifecycle, UI, and integrations.

---

## Integrated Browser Pane

The Browser Pane hosts Chromium-based web content via Electron’s `WebContentsView` or offscreen windows managed by `OffscreenBrowserBackend` and `BrowserManager` [src/main/browser/backends/offscreen-browser-backend.ts:30](). Key architectural elements include:

- **Isolated Browser Sessions & Profiles:** Managed via `browserSessionRegistry`, supporting persistent partitions, cookie management, and browser extensions [src/main/browser/sessions/profiles/browser-session-registry.ts](), [src/main/browser/extensions/browser-extension-startup.ts:40]().
- **Offscreen & Memory Saver Support:** Background and headless modes utilize `OffscreenBrowserBackend` and `OffscreenPageIdleClock` to free idle pages based on memory saver policies [src/main/browser/backends/offscreen-browser-backend.ts:30](), [src/main/browser/backends/offscreen-page-idle-freeing.ts:41]().
- **Agent Browser Bridge:** The `AgentBrowserBridge` class and its subclasses (`AgentBrowserBridgeTabs`, `AgentBrowserBridgeLifecycle`) enable AI agents to execute browser commands, manage cookies, inspect network logs, and manipulate viewports via CDP proxies (`CdpWsProxy`) [src/main/browser/agent-browser/agent-browser-bridge.ts:31](), [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11](), [src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts:10]().

For full technical detail on UI workflows, session lifecycles, cookie import, and design/grab modes, see the child page **[Integrated Browser Pane](#8.1)**.

### Browser Backend & Offscreen Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["UserOpensOrRestoresTab"]
        AgentNav["AgentNavigatesBrowser"]
    end

    subgraph "CodeEntitySpace"
        BrowserManager["BrowserManager (browser-manager.ts)"]
        OffscreenBackend["OffscreenBrowserBackend (offscreen-browser-backend.ts)"]
        BrowserRegistry["browserSessionRegistry (browser-session-registry.ts)"]
        IdleClock["OffscreenPageIdleClock (offscreen-page-idle-freeing.ts)"]
        Bridge["AgentBrowserBridge (agent-browser-bridge.ts)"]
    end

    UserAction -->|"Spawns tab"| BrowserManager
    BrowserManager -->|"Delegates partition"| BrowserRegistry
    BrowserManager -->|"Manages hidden window"| OffscreenBackend
    OffscreenBackend -->|"Tracks idle timeout"| IdleClock
    AgentNav -->|"Executes commands"| Bridge
    Bridge -->|"Targets WebContents"| OffscreenBackend
```

Sources:
[src/main/browser/backends/offscreen-browser-backend.ts:30](),
[src/main/browser/backends/offscreen-page-idle-freeing.ts:41](),
[src/main/browser/agent-browser/agent-browser-bridge.ts:31]()

---

## AI Agent Tracking, Accounts & Usage

Orca monitors AI agent activity running inside integrated terminal panes and runtime RPC layers through explicit hooks and status heuristics [src/main/runtime/terminal/driver/terminal-driver-resources.ts:101](). 

- **Agent Status Detection:** Tracks process liveness and inspects terminal incarnation state via `checkTerminalAgentPresence` [src/main/runtime/terminal/driver/terminal-driver-resources.ts:101]().
- **Managed Accounts & Usage:** Coordinates provider accounts (`RuntimeAccountController`), handles runtime home materialization, and tracks rate limits [src/main/runtime/terminal/driver/terminal-driver-resources.ts:88]().
- **Browser Command Routing:** Manages tab selection policy for agents vs. users via `AgentBrowserBridgeTabs`, ensuring agent commands target the correct `browserPageId` without overriding active human inspection [src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11]().

For deeper details on agent detection expressions, lifecycle hooks, and account integration, refer to **[AI Agent Tracking, Accounts & Usage](#8.2)**.

### Agent Browser Command Routing & Execution Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AIRequest["AIAgentRequestsDOMElement"]
        HumanOverride["HumanSelectsAlternativeTab"]
    end

    subgraph "CodeEntitySpace"
        BridgeTabs["AgentBrowserBridgeTabs (agent-browser-bridge-tabs.ts)"]
        BridgeLifecycle["AgentBrowserBridgeLifecycle (agent-browser-bridge-lifecycle.ts)"]
        CdpProxy["CdpWsProxy (cdp-ws-proxy.ts)"]
        BrowserBackend["OffscreenBrowserBackend (offscreen-browser-backend.ts)"]
    end

    AIRequest -->|"Resolves routed page"| BridgeTabs
    HumanOverride -->|"Triggers selectForPerson"| BridgeTabs
    BridgeTabs -->|"Ensures session"| BridgeLifecycle
    BridgeLifecycle -->|"Starts proxy"| CdpProxy
    CdpProxy -->|"Drives debugger"| BrowserBackend
```

Sources:
[src/main/browser/agent-browser/session-routing/agent-browser-bridge-tabs.ts:11](),
[src/main/browser/agent-browser/session-lifecycle/agent-browser-bridge-lifecycle.ts:10](),
[src/main/browser/backends/offscreen-browser-backend.ts:30]()

---

## Computer Use & Desktop Automation

Orca extends AI agent capabilities into desktop automation across native platforms (macOS Swift, Windows PowerShell, Linux Python) [src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]():
- Traversal of the accessibility tree to perceive GUI widget hierarchies.
- Capturing screenshots and simulating programmatic keyboard/mouse input actions.
- Sidecar transport management and permission flows.

See **[Computer Use & Desktop Automation](#8.3)** for accessibility tree traversal, input action synthesis, and sidecar transport mechanics.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]()

---

## Mobile Emulator Pane

Orca integrates a mobile emulator pane supporting iOS Simulator and Android Emulator workflows [src/main/runtime/terminal/driver/terminal-driver-resources.ts:91]():
- Live video streaming of the device screen.
- Programmatic gesture sending, taps, scrolls, and keyboard injection.
- Session registry integration for agent interaction via CLI and skills.

Refer to **[Mobile Emulator Pane](#8.4)** for emulator UI surfaces, video streaming, and agent skill integration.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:91]()

---

## AI Vault & Session Scanner

The AI Vault subsystem performs persistent session scanning and parsing across multiple AI agent products [src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]():
- Scanning conversation and interaction histories using foreign SQLite readers and data extractors.
- Providing virtualized session lists and feeding activity surfaces.

For comprehensive details on the AI Vault, session extraction logic, and cross-agent session management, see **[AI Vault & Session Scanner](#8.5)**.

Sources:
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:1]()

---

## Summary Table: Subsystem Navigation

| Subsystem | Primary Code Module / Class | Role | Child Page Reference |
|---|---|---|---|
| **Integrated Browser Pane** | `OffscreenBrowserBackend`, `BrowserManager` | Webview lifecycle, partitions, idle freeing | **[Integrated Browser Pane](#8.1)** |
| **Agent Browser Bridge** | `AgentBrowserBridge`, `AgentBrowserBridgeTabs` | CDP proxying, agent command routing | **[Integrated Browser Pane](#8.1)** |
| **AI Agent Tracking** | `RuntimeAccountController`, `checkTerminalAgentPresence` | Agent liveness, account management, rate limits | **[AI Agent Tracking, Accounts & Usage](#8.2)** |
| **Computer Use** | Native providers (macOS/Windows/Linux) | Accessibility tree traversal, input simulation | **[Computer Use & Desktop Automation](#8.3)** |
| **Mobile Emulator** | Emulator session registry | Stream management, gesture routing | **[Mobile Emulator Pane](#8.4)** |
| **AI Vault** | Session scanners, SQLite readers | Conversation parsing and history extraction | **[AI Vault & Session Scanner](#8.5)** |

Sources:
[src/main/browser/backends/offscreen-browser-backend.ts:30](),
[src/main/runtime/terminal/driver/terminal-driver-resources.ts:88]()

---

