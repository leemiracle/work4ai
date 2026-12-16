<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 5 Computer Use & Cloud Boxes · fetched 2026-11-19 -->

# Computer Use & Cloud Boxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bot-box.md](docs/bot-box.md)
- [server/bot-box/box-cleanup.linux.test.ts](server/bot-box/box-cleanup.linux.test.ts)
- [server/bot-box/box-probe.ts](server/bot-box/box-probe.ts)
- [server/bot-box/box.test.ts](server/bot-box/box.test.ts)
- [server/bot-box/box.ts](server/bot-box/box.ts)
- [server/bot-box/hardlink.linux.test.ts](server/bot-box/hardlink.linux.test.ts)
- [server/bot-box/hardlink.test.ts](server/bot-box/hardlink.test.ts)
- [server/bot-box/plan.test.ts](server/bot-box/plan.test.ts)
- [server/bot-box/plan.ts](server/bot-box/plan.ts)
- [server/bot-box/self-check.linux.test.ts](server/bot-box/self-check.linux.test.ts)
- [server/bot-box/self-check.ts](server/bot-box/self-check.ts)
- [server/cloud-computer-files.test.ts](server/cloud-computer-files.test.ts)
- [server/cloud-computer-files.ts](server/cloud-computer-files.ts)
- [server/cloud-computer-lazy.e2e.test.ts](server/cloud-computer-lazy.e2e.test.ts)
- [server/cloud-health.test.ts](server/cloud-health.test.ts)
- [server/cloud-health.ts](server/cloud-health.ts)
- [server/cloud-team-admin.e2e.test.ts](server/cloud-team-admin.e2e.test.ts)
- [server/cloud-team-admin.ts](server/cloud-team-admin.ts)
- [server/cloud-team.ts](server/cloud-team.ts)
- [server/desktop-updates.e2e.test.ts](server/desktop-updates.e2e.test.ts)
- [server/drivers/turn-mcp.test.ts](server/drivers/turn-mcp.test.ts)
- [server/drivers/turn-mcp.ts](server/drivers/turn-mcp.ts)
- [server/harness-budget.ts](server/harness-budget.ts)
- [server/harness-mcp-proxy.test.ts](server/harness-mcp-proxy.test.ts)
- [server/harness-mcp-proxy.ts](server/harness-mcp-proxy.ts)
- [server/harness-mcp-request.ts](server/harness-mcp-request.ts)
- [server/harness-mcp-token.ts](server/harness-mcp-token.ts)
- [server/host-lazy-claim.e2e.test.ts](server/host-lazy-claim.e2e.test.ts)
- [server/host/cloud-signed-host.ts](server/host/cloud-signed-host.ts)
- [server/kill-tree-linux.test.ts](server/kill-tree-linux.test.ts)
- [server/kill-tree.test.ts](server/kill-tree.test.ts)
- [server/oom-score.ts](server/oom-score.ts)
- [server/outside-lineage.e2e.test.ts](server/outside-lineage.e2e.test.ts)
- [server/procs.test.ts](server/procs.test.ts)
- [server/procs.ts](server/procs.ts)
- [server/routes/cloud-signed-box.test.ts](server/routes/cloud-signed-box.test.ts)
- [server/routes/cloud-signed-team-admin.test.ts](server/routes/cloud-signed-team-admin.test.ts)
- [server/routes/cloud-signed.ts](server/routes/cloud-signed.ts)
- [server/routes/own-mcp-http.test.ts](server/routes/own-mcp-http.test.ts)
- [server/surface-pins.e2e.test.ts](server/surface-pins.e2e.test.ts)
- [server/surface.test.ts](server/surface.test.ts)
- [server/surface.ts](server/surface.ts)

</details>



OpenMausBot provides multiple paths for agents to interact with graphical user interfaces and browser environments: **Local Computer Use** (macOS host or containerized Linux), **Cloud Boxes** (via `box.ascii.dev`), **Self-Hosted VPS**, **Connector Host Agents**, and the **Built-in Browser Engine** [server/surface.ts:1-12](). This parent section outlines the high-level architecture of these execution environments and links to detailed child pages.

## Computer Use Environments

The system supports distinct execution environments for computer-use tools, routing agent intents through standardized Model Context Protocol (MCP) tool surfaces:

| Environment | Substrate | Driver / Protocol | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Local macOS** | Host OS | `cua-driver` (Native Rust) [docs/computer-use-integration.md:14-15]() | Personal productivity, local files. |
| **Local VM** | Container (Linux) | `cua-driver` (Linux Wheel) [server/container-computer.ts:1-10]() | Isolated, reproducible sandboxes. |
| **Cloud Box** | `box.ascii.dev` | `boxAgent` / REST Proxy [server/bot-box/box.ts:1-15]() | Web automation, persistent cloud sessions. |
| **VPS** | Remote Docker Host | SSH + Docker Bridge [server/vps-computer.ts:1-10]() | Persistent, high-performance remote compute. |
| **Connector Host** | Remote Docker Host | Connector Node Agent [server/vps-computer.ts:1-10]() | Fleet orchestration, remote pool management. |

Sources: [server/bot-box/box.ts:1-15](), [server/container-computer.ts:1-10](), [docs/computer-use-integration.md:10-38]()

### Diagram: Cloud Box Architecture & Provisioning (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural Language Space: Cloud Box Provisioning"
        NL_PROV[""Provisioning Bot Cloud Sandbox""]
        NL_STATE[""Idempotent State Management""]
    end

    subgraph "Code Entity Space"
        BOX_TS[""server/bot-box/box.ts (BotBox / BoxRunner)""]
        PLAN_TS[""server/bot-box/plan.ts (planBox / bwrapArgs)""]
        BOAT_FILE[""server/boat.ts (provisionBox / joinBox)""]
    end

    NL_PROV --> BOAT_FILE
    BOAT_FILE --> BOX_TS
    BOX_TS --> PLAN_TS
```
Sources: [server/bot-box/box.ts:1-25](), [server/bot-box/plan.ts:1-35]()

## Box Lifecycle (`box.ts`)

Cloud Boxes provide a persistent, deterministic Linux environment for each bot via `box.ascii.dev` [server/bot-box/box.ts:1-10](). 

*   **Deterministic Provisioning**: Boxes are named using a hash of the bot identifier to prevent collisions across installations [server/bot-box/plan.ts:93-110]().
*   **State Management & Idempotency**: The harness handles `provisionBox`, `joinBox`, `sleepBox`, and `screenshotBox` with robust request locking and recovery journals [server/bot-box/box.ts:50-70]().
*   **Billing & Disks**: Stopping a Box pauses billing while preserving the underlying disk; joining a Box mints a fresh stream token [server/bot-box/box.ts:70-90]().

For complete details on provisioning idempotency, inventory management, trial handling, and delete journals, see **[Box Lifecycle (box.ts)](#5.1)**.

Sources: [server/bot-box/box.ts:1-90](), [server/bot-box/plan.ts:93-110]()

## Computer MCP Proxies & Bridges

Communication between agent drivers and computer substrates is mediated through structured MCP tool proxies [server/surface.ts:1-15]().

*   **Tool Surface**: Exposes native desktop interactions (clicking, typing, window inspection) through standardized JSON-RPC protocols [server/procs.ts:1-25]().
*   **Screen Frame Gate**: Controls screen capture streams, ensuring that raw frame access respects user permission states and platform display constraints [server/bot-box/box.ts:100-120]().

For complete information on tool schemas, local computer proxies, and screen frame routing, see **[Computer MCP Proxies & Bridges](#5.2)**.

### Diagram: MCP Proxy & Transport Architecture (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "Natural Language Space: Tool Execution & Gateway"
        NL_TOOL[""Agent Desktop Tool Routing""]
        NL_GATE[""Screen Frame Gate & Protocol""]
    end

    subgraph "Code Entity Space"
        COMP_PROXY[""server/computer-proxy.ts""]
        MCP_BRIDGE[""server/mcp-bridge.ts""]
        CUA_DRIVER[""electron/cua.mjs""]
    end

    NL_TOOL --> COMP_PROXY
    COMP_PROXY --> MCP_BRIDGE
    MCP_BRIDGE --> CUA_DRIVER
```
Sources: [server/surface.ts:1-20](), [server/procs.ts:1-25]()

## Local VM & Container Computer

For users seeking isolation without relying on a cloud subscription, OpenMausBot manages a local Linux desktop environment using Docker or Podman [docs/bot-box.md:1-20]().

*   **Image Management**: Reproducible container images are provisioned using verified layers bundled with the appropriate `cua-driver` version [docs/bot-box.md:20-40]().
*   **Isolation Policy**: Supports shared VMs or dedicated per-bot targets with restricted resource limits and secure user namespace sandboxing [docs/bot-box.md:40-60]().

For detailed information on container lifecycles, image layer versions, inventory leases, and UI controls, see **[Local VM & Container Computer](#5.3)**.

Sources: [server/bot-box/box.ts:30-60](), [docs/bot-box.md:1-60]()

## VPS Computer & Auto VM Claims

The VPS execution path allows users to bring their own Linux Virtual Private Server by connecting OpenMausBot to a remote Docker daemon over SSH [docs/bot-box.md:10-30]().

*   **SSH Tunneling**: Loopback ports are dynamically bound and forwarded to the remote container's display services [server/bot-box/box.ts:40-60]().
*   **Transparent Bridge**: `vps-container-mcp.ts` securely bridges MCP JSON-RPC bytes directly into the remote container via `docker exec` [docs/bot-box.md:20-50]().

For details on SSH alias validation, resource tuning, and computer waiting mechanisms, see **[VPS Computer & Auto VM Claims](#5.4)**.

Sources: [server/bot-box/box.ts:40-60](), [docs/bot-box.md:20-50]()

## Built-in Browser Engine

OpenMausBot includes native capabilities for browser automation and remote screen preview without requiring heavy external runtime installations [docs/bot-box.md:60-80]().

*   **Built-in Browser Engine**: Leverages Electron's underlying Chromium (`WebContentsView` pool) driven via `webContents.debugger` (CDP) for zero-install browser automation directly inside the chat interface [docs/bot-box.md:60-75]().
*   **Remote Desktop Preview**: Renders live remote screen frames (`CloudScreenPreview` and `remote-desktop-panel.tsx`) with conflict-resolution locks to prevent race conditions between human users and automated agents [server/surface.ts:50-80]().

For implementation specifics, packaging guidelines, and UI components, see **[Built-in Browser Engine](#5.5)** and **[Remote Desktop Preview & Screen Frames](#5.6)**.

Sources: [server/surface.ts:50-80](), [docs/bot-box.md:60-80]()

## Connector Host Agent (`connector/`)

The connector agent runs on self-hosted Docker infrastructure to bridge remote hosts into the OpenMausBot multi-tenant fleet. It exposes enrollment verbs, run loops, status probes, and secure heartbeats over `protocol.ts` to manage container lifecycles securely outside the primary harness.

For details on enrollment, jobs runners, self-updates, and seccomp health checks, see **[Connector Host Agent (connector/)](#5.7)**.

Sources: [server/bot-box/box.ts:1-20]()

---

