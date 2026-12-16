<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/package.json](packages/gatekeeper-email/package.json)
- [packages/gatekeeper-email/worker-configuration.d.ts](packages/gatekeeper-email/worker-configuration.d.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/package.json](packages/gatekeeper-github/package.json)
- [packages/gatekeeper-github/worker-configuration.d.ts](packages/gatekeeper-github/worker-configuration.d.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/package.json](packages/gatekeeper-google/package.json)
- [packages/gatekeeper-google/worker-configuration.d.ts](packages/gatekeeper-google/worker-configuration.d.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/typed-storage/package.json](packages/typed-storage/package.json)
- [packages/workshop-backend/package.json](packages/workshop-backend/package.json)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/worker-configuration.d.ts](packages/workshop-backend/worker-configuration.d.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/package.json](packages/workshop-frontend/package.json)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/package.json](packages/workshop-shared/package.json)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



Cloudflare OS (also referred to as the **Gadgets Workshop**) is an AI-native productivity environment designed to manage AI workloads, sandboxed user applications ("gadgets"), and secure capability integrations ("gatekeepers") [README.md:1-18](). Originally developed for internal use at Cloudflare, it provides a platform where users prompt AI agents to build and modify small, private applications while maintaining a strict security boundary [README.md:1-18]().

## Core Concepts

The system is structured around three primary pillars that isolate compute tasks and external interactions:

| Concept | Description | Code Entity / Package |
| :--- | :--- | :--- |
| **Gadgets** | Private, sandboxed application instances (e.g., slide decks, whiteboards, dashboards) where every user runs their own copy modifiable by AI [README.md:52-63]() | `packages/workshop-frontend` |
| **Gatekeepers** | A capability-based security layer managing access to external services with OAuth, resource scoping, and approval queues [README.md:64-79]() | `packages/gatekeeper-*` |
| **The Kernel** | The privileged backend supervisor that orchestrates workspaces, manages persistence via Yjs, and drives the AI agent loop [README.md:64-79]() | `packages/workshop-backend` (`OverseerDurableObject`) |

Sources: [README.md:1-79](), [packages/workshop-backend/wrangler.jsonc:44-59]()

## OS-Inspired Architecture

Cloudflare OS adopts a three-tier architecture modeled after traditional operating systems to enforce isolation, process separation, and capability governance:

1.  **The Kernel (`workshop-backend`)**: Acts as the system supervisor. It manages user sessions (`UserDurableObject`), workspace state (`OverseerDurableObject`), and execution loops for AI agents [packages/workshop-backend/wrangler.jsonc:44-59]().
2.  **The User-Space Apps (Gadgets)**: Executed within sandboxed iframes on the frontend (`packages/workshop-frontend`), communicating with the kernel via a typed RPC interface [README.md:52-63]().
3.  **The Capability Drivers (Gatekeepers)**: Standalone Workers (e.g., `gatekeeper-google`) that wrap external service APIs, providing controlled Cap'n Web RPC endpoints and auditing side effects [README.md:64-79](), [packages/gatekeeper-google/wrangler.jsonc:13-34]().

### System Entity Mapping

The following diagram bridges high-level system components to concrete code entities and package directories across the monorepo.

**System Concept to Code Entity Map**
```mermaid
graph TD
  subgraph "FrontendSpace [packages/workshop-frontend]"
    UI["AppShell / GadgetUI"]
    RPC_CLIENT["Cap'n Web Client"]
  end

  subgraph "KernelSpace [packages/workshop-backend]"
    OVERSEER["OverseerDurableObject"]
    USER_DO["UserDurableObject"]
    AGENT["runAgent Loop"]
  end

  subgraph "CapabilitySpace [packages/gatekeeper-*]"
    GK_GOOGLE["GmailGatekeeperImpl"]
    GK_GITHUB["GitHub Gatekeeper Worker"]
    GK_CONTEXT["Context Library Worker"]
  end

  UI --> RPC_CLIENT
  RPC_CLIENT -- "WebSocket RPC" --> OVERSEER
  OVERSEER -- "Service Bindings" --> GK_GOOGLE
  OVERSEER -- "Service Bindings" --> GK_GITHUB
  AGENT -- "RPC Call" --> GK_CONTEXT
```
Sources: [README.md:1-18](), [packages/workshop-backend/wrangler.jsonc:44-59](), [packages/gatekeeper-google/wrangler.jsonc:13-34]()

## Package Relationships & Communication

The repository is organized as a pnpm monorepo linking core packages, shared type definitions, and gatekeeper extensions [README.md:1-25](), [package.json:1-26](). Communication between the frontend, kernel, and gatekeepers relies on **Cap'n Web**, an RPC protocol tailored for web and worker environments [README.md:68-71]().

**RPC Communication Model**
```mermaid
sequenceDiagram
    participant Browser as "workshop-frontend SPA"
    participant Worker as "workshop-backend Worker"
    participant DO as "OverseerDurableObject"
    participant GK as "GmailGatekeeperImpl"

    Browser->>Worker: WebSocket Connection
    Worker->>DO: Forward RPC via Cap'n Web
    DO->>GK: call capability method
    GK-->>DO: return data response
    DO-->>Browser: Update Gadget State UI
```
Sources: [README.md:64-79](), [packages/workshop-backend/wrangler.jsonc:44-59](), [packages/gatekeeper-google/wrangler.jsonc:13-34]()

## Further Reading

This overview establishes high-level architecture and concepts. For deep technical implementation details, refer to the following child pages:

*   **[Getting Started & Local Development](#1.1)** — Covers environment setup, monorepo layout, and running the stack locally via `pnpm run-local` and `run-dev-server.ts`.
*   **[Architecture Overview](#1.2)** — Details the three-tier OS architecture, Cap'n Web RPC mechanics, Durable Objects, and Router worker configuration.

---
Sources: [README.md:1-95](), [packages/workshop-backend/wrangler.jsonc:1-81](), [packages/gatekeeper-google/wrangler.jsonc:1-41](), [package.json:1-35]()

---

