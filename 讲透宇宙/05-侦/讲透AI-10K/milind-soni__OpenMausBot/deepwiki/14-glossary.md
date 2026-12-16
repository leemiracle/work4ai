<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/opencode-go.md](docs/opencode-go.md)
- [server/cloud-computer-files.test.ts](server/cloud-computer-files.test.ts)
- [server/cloud-computer-files.ts](server/cloud-computer-files.ts)
- [server/cloud-computer-lazy.e2e.test.ts](server/cloud-computer-lazy.e2e.test.ts)
- [server/cloud-guest-shell.e2e.test.ts](server/cloud-guest-shell.e2e.test.ts)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/desktop-updates.e2e.test.ts](server/desktop-updates.e2e.test.ts)
- [server/drivers/acp/acp.test.ts](server/drivers/acp/acp.test.ts)
- [server/drivers/acp/core.ts](server/drivers/acp/core.ts)
- [server/drivers/acp/grok.ts](server/drivers/acp/grok.ts)
- [server/drivers/acp/opencode-go.test.ts](server/drivers/acp/opencode-go.test.ts)
- [server/drivers/acp/opencode-go.ts](server/drivers/acp/opencode-go.ts)
- [server/drivers/acp/opencode-model-refresh.ts](server/drivers/acp/opencode-model-refresh.ts)
- [server/drivers/acp/opencode-refresh.test.ts](server/drivers/acp/opencode-refresh.test.ts)
- [server/drivers/acp/opencode-typed-model.ts](server/drivers/acp/opencode-typed-model.ts)
- [server/drivers/turn-mcp.test.ts](server/drivers/turn-mcp.test.ts)
- [server/drivers/turn-mcp.ts](server/drivers/turn-mcp.ts)
- [server/harness-budget.ts](server/harness-budget.ts)
- [server/harness-mcp-proxy.test.ts](server/harness-mcp-proxy.test.ts)
- [server/harness-mcp-proxy.ts](server/harness-mcp-proxy.ts)
- [server/harness-mcp-request.ts](server/harness-mcp-request.ts)
- [server/harness-mcp-token.ts](server/harness-mcp-token.ts)
- [server/host-lazy-claim.e2e.test.ts](server/host-lazy-claim.e2e.test.ts)
- [server/host/limit-takeover.test.ts](server/host/limit-takeover.test.ts)
- [server/host/limit-takeover.ts](server/host/limit-takeover.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/limit-failover.ts](server/limit-failover.ts)
- [server/opencode-provider-keys.e2e.test.ts](server/opencode-provider-keys.e2e.test.ts)
- [server/outside-lineage.e2e.test.ts](server/outside-lineage.e2e.test.ts)
- [server/routes/own-mcp-http.test.ts](server/routes/own-mcp-http.test.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [server/surface-pins.e2e.test.ts](server/surface-pins.e2e.test.ts)
- [server/surface.test.ts](server/surface.test.ts)
- [server/surface.ts](server/surface.ts)
- [server/testing/fake-acp-cli.ts](server/testing/fake-acp-cli.ts)
- [shared/opencode-model-id.ts](shared/opencode-model-id.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/lib/model-choices.test.ts](src/lib/model-choices.test.ts)
- [src/lib/model-choices.ts](src/lib/model-choices.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for codebase-specific terms, architectural patterns, abbreviations, and domain concepts used throughout OpenMausBot. It details how concepts map to concrete implementations across the Electron shell (`electron/`), the Node.js harness server (`server/`), the React frontend (`src/`), mobile companions (`companion/`, `ios/`, `android/`), external connectors (`connector/`), network relays (`relay/`), and shared wire types (`shared/`).

---

## A

### ACP (Agent Client Protocol)
A JSON-RPC 2.0-over-stdio protocol used to communicate with coding agents and lightweight runtimes. It establishes a standardized handshake, tool declaration, and event loop for models supporting autonomous code execution.
*   **Implementation**: Defined in the ACP driver framework [server/drivers/acp/core.ts:1-15]().
*   **Consumers**: Used by drivers including Grok, Gemini, Kimi, Droid, Cursor, and Qwen [server/drivers/acp/core.ts:20-45]().

### Approval Mode
The permission enforcement policy governing whether an agent can execute high-risk tools (e.g., shell execution, file modification) without prompting the user.
*   **Implementation**: Defined in `shared/approval-mode.ts` and managed via `server/auto-approve.ts` [server/index.ts:36-41]().
*   **UI Controls**: Configured per task or bot using `ApprovalModeSelector` and presented via `ApprovalCard` [src/state/store.tsx:36-41]().

Sources: [server/drivers/acp/core.ts:1-45](), [server/index.ts:36-41](), [src/state/store.tsx:36-41]()

---

## B

### Box (Cloud Computer)
A remote Linux container environment hosted on cloud infrastructure (via `box.ascii.dev`), providing an isolated X11 and Chrome desktop for agent computer-use operations.
*   **Implementation**: Provisioned and managed in server modules and cloud routines [server/index.ts:84-89]().
*   **Lifecycle**: Managed through idempotent creation (`provisionBox`), status polling (`screenshotBox`), and cleanup journals [server/index.ts:84-89]().

Sources: [server/index.ts:84-89]()

---

## C

### Chief of Staff
A specialized prompt and routing role assigned to a lead agent within a multi-agent group (room) to orchestrate turns, delegate tasks to peer bots, and synthesize multi-agent outputs.
*   **Implementation**: Prompt construction and coordination handled via harness coordination services [server/index.ts:24-26]().

### Companion Sidecar
An independent Node.js process acting as a secure communication relay between the local harness and mobile companion applications (iOS and Android). It handles device pairing, credential exchange, and message stream scrubbing.
*   **Path**: [companion/src/index.ts:1-20]()
*   **Ports**: Serves device traffic on `:8810`, control plane functions on `:8811`, and proxies directly to the harness server [companion/src/index.ts:150-165]().

### Connector
A host-level Node.js agent running on Docker/VPS hosts that handles enrollment, protocol heartbeats, job execution, and self-updates for external integrations and managed containers.
*   **Path**: Located in `connector/` and coordinated with cloud infrastructure.

### CUA (Computer Use Agent)
The unified subsystem and protocol for desktop interaction (mouse movement, keyboard input, screenshot capture, and accessibility tree parsing).
*   **Local CUA**: Executed via the bundled native `cua-driver` Rust binary spawned from the Electron main process to inherit host permissions [electron/cua.mjs:5-30]().
*   **Cloud CUA**: Managed via server proxy layers, translating Model Context Protocol (MCP) tool calls into remote control requests [server/index.ts:25-35]().

Sources: [server/index.ts:24-35](), [companion/src/index.ts:1-20](), [electron/cua.mjs:5-30]()

---

## D

### Delegation
The mechanism by which one agent assigns a sub-task or communicates directly with another peer agent within a shared group or room via Model Context Protocol (MCP) tools.
*   **Implementation**: Managed via agent proxy layers and queued through delegation handlers [server/index.ts:24-26]().

### Delta-Context
An incremental context management strategy that tracks which messages have already been handed over to a provider session, injecting only new "unseen" messages during mid-turn interruptions or steering events.
*   **Implementation**: Defined and tested in `server/delta-context.ts` [server/store.ts:25-31]().

Sources: [server/index.ts:24-26](), [server/store.ts:25-31]()

---

## E

### Enterprise Entitlement
The licensing and entitlement gate that validates organizational features, multi-tenant boundaries, and enterprise policies using cryptographic claims.
*   **Implementation**: Handled via `server/enterprise.ts` and verified through `OMB_LICENSE_KEY` Ed25519 claims.

Sources: [server/index.ts:21-23]()

---

## F

### Fleet
The configuration catalog defining default API instances, provider routing presets, and product fleet additions for large-scale multi-tenant deployments.
*   **Implementation**: Defined in `server/instance-fleets.ts` and consumed in configuration loading [server/config.ts:15-17]().

Sources: [server/config.ts:15-17]()

---

## H

### Harness
The central Node.js server (`server/index.ts`) acting as the orchestrator for all AI agent processes, maintaining state persistence, provider driver lifecycles, and Server-Sent Events (SSE) streaming to clients.
*   **Architecture**: Follows an upstream rule where frontend clients hold no direct transports and instead dispatch typed HTTP commands and fold a single SSE stream [server/index.ts:1-8]().

Sources: [server/index.ts:1-8]()

---

## L

### Local Inject
A mechanism within provider drivers (such as the ACP core or OpenAI-compatible integrations) to inject local executable tools, workspace scripts, or environment overrides directly into the agent's context window.
*   **Implementation**: Configured across driver shims in [server/drivers/acp/core.ts:50-75]().

Sources: [server/drivers/acp/core.ts:50-75]()

---

## M

### Mascot Body
The geometric configuration and SVG layout rules defining the visual structure of the "SupaMaus" mascot across web and mobile client views.
*   **Implementation**: Defined in `shared/mascot-bodies.ts` and generated via build scripts [src/state/store.tsx:35-40]().

Sources: [src/state/store.tsx:35-40]()

---

## R

### Relay
A standalone WebSocket relay service used to connect mobile companion apps to desktop harnesses across external networks.
*   **Implementation**: Located in `relay/src/server.ts`, handling token authentication, host registry mapping, and socket/splice data streaming.

### Routine
A scheduled or webhook-triggered automation that initiates a bot turn or workflow execution based on cron-like timers or external event payloads.
*   **Implementation**: Managed by the scheduler in `server/routines.ts` and rendered via `RoutineRunCard` [src/components/ChatView.tsx:85-90]().

Sources: [relay/src/server.ts:1-20](), [server/routines.ts:1-30](), [src/components/ChatView.tsx:85-90]()

---

## S

### Safety Floor
The core security gate that intercepts and blocks unauthorized filesystem writes, dangerous command executions, or policy violations before tools are dispatched.
*   **Implementation**: Managed via `server/safety-floor-gate.ts` [server/index.ts:49-51]().

### Skin
A thematic styling configuration applied to the React user interface, adjusting design tokens, accent marks, and overlay visuals.
*   **Implementation**: Stored and loaded via theme configurations and applied in `src/styles.css` [src/state/store.tsx:30-35]().

### Steer
The ability for a user or chief-of-staff agent to inject a message or instruction directly into an active, running agent turn without waiting for the current generation cycle to complete.
*   **Implementation**: Managed via queue routing in `server/steer-queue.ts` and supported by agent runtimes supporting queueing capabilities [src/components/Composer.tsx:60-70]().

### Surface
The designated destination or window interface where tasks, conversations, and user interactions are displayed.
*   **Implementation**: Typed and managed via `server/surface.ts` [server/store.ts:18-20]().

Sources: [server/index.ts:49-51](), [src/state/store.tsx:30-35](), [server/store.ts:18-20](), [src/components/Composer.tsx:60-70]()

---

## W

### Webhook
An incoming HTTP ingress point that allows external third-party services to trigger bot turns, log incidents, or dispatch notifications into specific workspace threads.
*   **Implementation**: Handled via routing logic in `server/webhooks.ts` [server/index.ts:1-20]().

Sources: [server/index.ts:1-20]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Turn Lifecycle & Steering
This diagram bridges the natural language concept of user messaging and mid-turn steering to the underlying code entities in the harness server.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLUser["User types message or steers running turn"]
    NLAgent["Agent processes tool call or streams reply"]
  end

  subgraph "Code Entity Space"
    Comp["src/components/Composer.tsx"]
    Store["src/state/store.tsx"]
    HarnessAPI["server/index.ts"]
    SteerQueue["server/steer-queue.ts"]
    DeltaCtx["server/delta-context.ts"]
    EventBus["server/harness/bus.ts"]

    NLUser --> Comp
    Comp --> Store
    Store --> HarnessAPI
    HarnessAPI --> SteerQueue
    SteerQueue --> DeltaCtx
    DeltaCtx --> EventBus
    EventBus --> NLAgent
  end
```
Sources: [src/components/Composer.tsx:1-50](), [src/state/store.tsx:1-15](), [server/index.ts:1-10]()

### Natural Language to Code Entity Mapping: Computer Use & Box Provisioning
This diagram bridges the concept of an agent interacting with a remote computer environment to the concrete proxy and box lifecycle services.

```mermaid
graph LR
  subgraph "Natural Language Space"
    NLConcept["Bot takes screenshot of cloud desktop"]
    NLAction["Bot clicks on browser element"]
  end

  subgraph "Code Entity Space"
    CompProxy["server/computer-proxy.ts"]
    BoxMgr["server/box.ts"]
    CuaHost["electron/cua.mjs"]
    NativeBin["cua-driver"]

    CompProxy --> BoxMgr
    CompProxy --> CuaHost
    CuaHost --> NativeBin
    NativeBin --> NLAction
    BoxMgr --> NLConcept
  end
```
Sources: [server/box.ts:1-50](), [electron/cua.mjs:5-30]()

---
Sources: [server/index.ts](), [server/store.ts](), [server/box.ts](), [server/drivers/acp/core.ts](), [shared/approval-mode.ts](), [companion/src/index.ts](), [electron/cua.mjs]()