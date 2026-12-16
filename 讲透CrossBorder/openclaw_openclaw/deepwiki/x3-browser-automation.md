<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Browser Automation · fetched 2026-11-17 -->

# Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/web-fetch.md](docs/tools/web-fetch.md)
- [extensions/discord/src/accounts.test.ts](extensions/discord/src/accounts.test.ts)
- [extensions/discord/src/components-registry.persistence.test.ts](extensions/discord/src/components-registry.persistence.test.ts)
- [extensions/discord/src/probe.intents.test.ts](extensions/discord/src/probe.intents.test.ts)
- [extensions/discord/src/security-audit.test.ts](extensions/discord/src/security-audit.test.ts)
- [extensions/opencode/session-upstream-activity.test.ts](extensions/opencode/session-upstream-activity.test.ts)
- [extensions/qa-channel/src/http.test-support.ts](extensions/qa-channel/src/http.test-support.ts)
- [extensions/qa-lab/src/live-transports/discord/channel-e2e.test.ts](extensions/qa-lab/src/live-transports/discord/channel-e2e.test.ts)
- [extensions/qa-lab/src/live-transports/discord/discord-live.runtime.test.ts](extensions/qa-lab/src/live-transports/discord/discord-live.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/credential-lease.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/credential-lease.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/live-gateway.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/live-gateway.runtime.test.ts)
- [extensions/qa-lab/src/live-transports/shared/live-transport-suite.runtime.test.ts](extensions/qa-lab/src/live-transports/shared/live-transport-suite.runtime.test.ts)
- [extensions/qa-lab/src/qa-credentials-admin.runtime.test.ts](extensions/qa-lab/src/qa-credentials-admin.runtime.test.ts)
- [extensions/web-readability/web-content-extractor.test.ts](extensions/web-readability/web-content-extractor.test.ts)
- [extensions/web-readability/web-content-extractor.ts](extensions/web-readability/web-content-extractor.ts)
- [packages/normalization-core/src/markdown-plain-text.test.ts](packages/normalization-core/src/markdown-plain-text.test.ts)
- [packages/normalization-core/src/markdown-plain-text.ts](packages/normalization-core/src/markdown-plain-text.ts)
- [src/agents/model-catalog.ts](src/agents/model-catalog.ts)
- [src/agents/sandbox/container-inspect.ts](src/agents/sandbox/container-inspect.ts)
- [src/agents/tool-result-limits.ts](src/agents/tool-result-limits.ts)
- [src/agents/tools/web-fetch-utils.test.ts](src/agents/tools/web-fetch-utils.test.ts)
- [src/agents/tools/web-fetch-utils.ts](src/agents/tools/web-fetch-utils.ts)
- [src/agents/tools/web-fetch-visibility.test.ts](src/agents/tools/web-fetch-visibility.test.ts)
- [src/agents/tools/web-fetch-visibility.tool-extraction.test.ts](src/agents/tools/web-fetch-visibility.tool-extraction.test.ts)
- [src/agents/tools/web-fetch-visibility.ts](src/agents/tools/web-fetch-visibility.ts)
- [src/agents/tools/web-fetch.sandbox.test.ts](src/agents/tools/web-fetch.sandbox.test.ts)
- [src/commands/status-all/channels.test.ts](src/commands/status-all/channels.test.ts)
- [src/gateway/session-display-projection.test.ts](src/gateway/session-display-projection.test.ts)
- [src/gateway/session-display-projection.ts](src/gateway/session-display-projection.ts)
- [src/gateway/session-row-projection.backfill.test.ts](src/gateway/session-row-projection.backfill.test.ts)
- [src/gateway/session-row-transcript-backfill.test.ts](src/gateway/session-row-transcript-backfill.test.ts)
- [src/gateway/session-row-transcript-preview.ts](src/gateway/session-row-transcript-preview.ts)
- [src/media-understanding/runtime-types.ts](src/media-understanding/runtime-types.ts)
- [src/plugin-sdk/web-content-extractor.ts](src/plugin-sdk/web-content-extractor.ts)
- [src/version.test.ts](src/version.test.ts)
- [src/version.ts](src/version.ts)
- [ui/src/lib/agents/roster-activity.test.ts](ui/src/lib/agents/roster-activity.test.ts)
- [ui/src/lib/agents/roster-activity.ts](ui/src/lib/agents/roster-activity.ts)

</details>



This section documents OpenClaw’s integrated **Browser Automation** subsystem, which enables agent-driven control of Chromium-based browsers (Chrome, Brave, Edge). It covers the architecture of the browser control service, management of isolated browser profiles, CDP (Chrome DevTools Protocol) tab control, agent browser actions, tab preview rendering, and the Chrome extension relay bridge (`[docs/tools/web-fetch.md:11-13]()`).

Sources: `[docs/tools/web-fetch.md:11-13]()`

---

## 1. Purpose and Scope

OpenClaw embeds a dedicated browser control service to allow agent automation within isolated Chromium browser sessions. Unlike lightweight HTTP tools such as `web_fetch`, which perform plain HTTP GET requests and do not execute JavaScript or handle interactive login-protected flows (`[docs/tools/web-fetch.md:11-13]()`), the browser automation subsystem provides agents with full visual observation and interactive execution primitives (clicking, typing, scrolling, and capturing snapshots) while enforcing strict security boundaries.

The subsystem supports three primary operational modes:
- **Managed:** A dedicated, isolated Chrome or Brave browser profile managed directly by the OpenClaw gateway daemon.
- **Existing Session (MCP):** Attaching to an already running user browser instance via the Chrome DevTools Protocol (`[docs/tools/web-fetch.md:11-13]()`).
- **Extension Relay:** Driving the browser through the OpenClaw Chrome Extension relay bridge, which leverages `chrome.debugger` APIs to bypass remote-debugging permission prompts.

Sources: `[docs/tools/web-fetch.md:11-13]()`

---

## 2. Architecture Overview

### 2.1 Browser Tool Integration
Browser automation capabilities are exposed to the agent execution runtime through modular tool factories and runtime registrations (`[src/agents/tools/web-fetch-utils.ts:1-20]()`).
- **Tool Surface:** High-level interaction primitives and visual observation handlers are bundled into the agent's active tool registry.
- **Tool Assembly:** Tool resolvers compile and validate browser tool permissions against global and agent-specific policies.
- **Sandbox Bridge:** When executing within sandboxed environments (such as container runners), browser commands route through secure inter-process communication channels and host bridges (`[src/agents/sandbox/container-inspect.ts:1-32]()`).

Sources: `[src/agents/tools/web-fetch-utils.ts:1-20]`, `[src/agents/sandbox/container-inspect.ts:1-32]()`

### 2.2 Chrome Extension Relay
The OpenClaw Chrome extension serves as a lightweight local transport layer between the loopback WebSocket relay server and `chrome.debugger`.
- **Relay Bridge:** All CDP target synthesis and command multiplexing execute server-side within the gateway relay bridge (`[src/agents/tools/web-fetch.ts:1-30]()`).
- **Access Control:** The extension enforces an "OpenClaw" designated tab group as the authorization boundary in selected mode.
- **Native Bootstrap:** On macOS and Linux platforms, the extension supports automatic native messaging bootstrap to connect securely to the local Gateway endpoint (`[src/version.ts:1-35]()`).

Sources: `[src/agents/tools/web-fetch.ts:1-30]`, `[src/version.ts:1-35]()`

### 2.3 Security and SSRF Protection
Browser automation enforces rigorous defense-in-depth boundaries to protect against Server-Side Request Forgery (SSRF) and unauthorized host access (`[docs/tools/web-fetch.md:153-158]()`).
- **Navigation Guard:** The extension explicitly blocks incognito contexts and internal browser schemes such as `chrome://`, `edge://`, or `chrome-extension://`.
- **File Access:** Navigation to local `file://` URLs requires explicit user configuration and adheres strictly to active workspace path guards (`[src/agents/tools/web-fetch-visibility.ts:1-20]()`).
- **Path Policy:** Relative path sanitization guarantees that any file uploads or downloads initiated through browser automation remain confined within designated workspace boundaries (`[docs/tools/web-fetch.md:153-158]()`).

Sources: `[docs/tools/web-fetch.md:153-158]`, `[src/agents/tools/web-fetch-visibility.ts:1-20]()`

---

## 3. Key Components and Implementation

### 3.1 Interaction and State
The extension service worker manages the complete lifecycle of debugger sessions and target attachments (`[extensions/web-readability/web-content-extractor.ts:1-30]()`).
- **Tab Access Policy:** Evaluates whether specific browser tabs are eligible for agent automation based on active permissions and user-selected modes.
- **Debugger Transport:** Establishes and verifies the CDP communication channel for target tabs prior to dispatching commands (`[extensions/web-readability/web-content-extractor.ts:110-144]()`).

Sources: `[extensions/web-readability/web-content-extractor.ts:1-144]()`

### 3.2 Relay Connection Management
The extension maintains a persistent, authenticated WebSocket connection to the gateway control plane (`[src/agents/sandbox/container-inspect.ts:34-60]()`).
- **Watchdog:** A background alarm monitor verifies connection health and triggers automatic reconnection backoff upon network interruption.
- **Tab Sync:** Synchronizes active browser tab inventories with the gateway, enabling real-time target discovery for agents (`[src/agents/sandbox/container-inspect.ts:61-100]()`).

Sources: `[src/agents/sandbox/container-inspect.ts:34-100]()`

### 3.3 Download Capture
The subsystem intercepts and archives files downloaded during browser interaction sequences (`[src/agents/tools/web-fetch-utils.ts:117-150]()`).
- **Action Capture:** File download events are tracked and awaited asynchronously by the server-side relay bridge.
- **Workspace Draining:** Completed downloads are securely moved into the agent's current workspace directory using safe file batch utilities (`[src/agents/tools/web-fetch-utils.ts:117-150]()`).

Sources: `[src/agents/tools/web-fetch-utils.ts:117-150]()`

---

## 4. Entity Mapping and Data Flow

### Browser Automation Entity Mapping
This diagram bridges conceptual browser control operations to concrete code entities across the plugin and agent submodules, associating natural language domain concepts with exact source files.

Title: "Browser Automation Entity Mapping"
```mermaid
flowchart TB
  subgraph "Natural_Language_Space"
    "Tool_Assembly"["Tool Assembly"]
    "Relay_Transport"["Extension Relay"]
    "Access_Policy"["Tab Access Policy"]
    "Runtime_Policy"["Runtime Policy"]
  end

  subgraph "Code_Entity_Space"
    direction TB
    "web_fetch_ts"["src/agents/tools/web-fetch.ts"]
    "web_content_extractor_ts"["extensions/web-readability/web-content-extractor.ts"]
    "container_inspect_ts"["src/agents/sandbox/container-inspect.ts"]
    "web_fetch_utils_ts"["src/agents/tools/web-fetch-utils.ts"]
  end

  "Tool_Assembly" --> web_fetch_ts
  "Relay_Transport" --> web_content_extractor_ts
  "Access_Policy" --> container_inspect_ts
  "Runtime_Policy" --> web_fetch_utils_ts
```

Sources: `[src/agents/tools/web-fetch.ts:1-25]`, `[extensions/web-readability/web-content-extractor.ts:1-30]`, `[src/agents/sandbox/container-inspect.ts:1-25]`, `[src/agents/tools/web-fetch-utils.ts:1-25]()`

### Extension Relay Execution Flow
The following sequence diagram illustrates the end-to-end execution flow of a browser automation command dispatched by an agent through the gateway relay bridge to the target browser instance.

Title: "Extension Relay Execution Flow"
```mermaid
sequenceDiagram
    participant A as "AgentRuntime"
    participant G as "GatewayRelayBridge"
    participant E as "ExtensionBackground"
    participant B as "ChromeDebugger"

    A->>G: "invokeTool(Click/Type)"
    G->>E: "WebSocket: relayCommandHandler"
    E->>E: "requireAutomationAllowed()"
    E->>B: "chrome.debugger.sendCommand()"
    B-->>E: "CDPResponse"
    E-->>G: "WebSocket: CommandResult"
    G-->>A: "ToolOutcome"
```

Sources: `[src/agents/tools/web-fetch.ts:1-50]`, `[extensions/web-readability/web-content-extractor.ts:110-144]()`

### Tab Control and Preview Data Flow
This diagram maps tab preview rendering and DOM sanitization functions to their corresponding code modules in the codebase.

Title: "Tab Control and Preview Data Flow"
```mermaid
flowchart LR
  subgraph "Natural_Language_Space"
    "DOM_Sanitization"["DOM Sanitization"]
    "Readability_Extraction"["Readability Extraction"]
    "Markdown_Flattening"["Markdown Flattening"]
  end

  subgraph "Code_Entity_Space"
    "web_fetch_visibility_ts"["src/agents/tools/web-fetch-visibility.ts"]
    "web_content_extractor_ts"["extensions/web-readability/web-content-extractor.ts"]
    "markdown_plain_text_ts"["packages/normalization-core/src/markdown-plain-text.ts"]
  end

  "DOM_Sanitization" --> web_fetch_visibility_ts
  "Readability_Extraction" --> web_content_extractor_ts
  "Markdown_Flattening" --> markdown_plain_text_ts
```

Sources: `[src/agents/tools/web-fetch-visibility.ts:1-15]`, `[extensions/web-readability/web-content-extractor.ts:110-144]`, `[packages/normalization-core/src/markdown-plain-text.ts:45-60]()`

---

## 5. Troubleshooting

| Symptom | Resolution / Code Pointer |
| :--- | :--- |
| **"Path escapes sandbox root"** | The browser attempted to interact with a file outside the authorized workspace boundary. Check `isPathInside` guards (`[src/agents/tools/web-fetch-utils.ts:117-150]()`). |
| **"Automation is paused..."** | Security restriction active for a legacy session or unverified container profile (`[src/agents/sandbox/container-inspect.ts:10-32]()`). |
| **"Relay connection failed"** | Verify that `openclaw gateway run` is active and the extension native host manifest is correctly registered (`[src/version.ts:60-124]()`). |
| **"Tab not visible to agent"** | Verify that the target tab is included in the "OpenClaw" designated tab group or check the access mode settings in the extension configuration (`[extensions/web-readability/web-content-extractor.ts:110-144]()`). |

Sources: `[src/agents/tools/web-fetch-utils.ts:117-150]`, `[src/agents/sandbox/container-inspect.ts:10-32]`, `[src/version.ts:60-124]`, `[extensions/web-readability/web-content-extractor.ts:110-144]()`

---

