<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- README.md
- README.zh-CN.md
- docs/README.md
- docs/maintaining.md
- docs/runtime.md
- src/daemon/app.ts
- src/daemon/projects.ts
- src/renderer/api.ts
- src/renderer/composer.tsx
- src/renderer/playtest.tsx
- src/renderer/project-shell.tsx
- src/renderer/prompt-box.tsx
- src/renderer/styles.css
- src/renderer/template-text-legacy.ts
- src/renderer/template-text.ts
- src/shared/contracts.ts
- test/app.test.ts
- test/project-shell-checkpoints.test.tsx
- test/projects.test.ts
- test/renderer-api.test.ts

</details>



OhMyGame is a local-first desktop AI agent studio designed for creating, playtesting, and publishing games [README.md:5-16]. It combines an intelligent agent (built on Pi) with a multi-media canvas, asset generation pipelines, code workspaces, and deployment tooling into a unified local application [README.md:51-84, docs/runtime.md:8-11]. Everything except final static publishing runs locally on the user's machine [docs/runtime.md:18].

## High-Level Architecture

The system is structured around three primary runtime components communicating over local loopback interfaces, supported by a set of shared TypeScript contracts [docs/runtime.md:3-16]:

1. **Electron Main Process**: Manages desktop window lifecycles, native menus, secure IPC bridges, and spawns/supervises the local daemon [docs/runtime.md:28-35, docs/runtime.md:64].
2. **Fastify Daemon**: A standalone HTTP and Server-Sent Events (SSE) server running locally on `127.0.0.1`. It hosts the Pi coding agent, project workspace management, asset generation, canvas data models, and local preview servers [docs/runtime.md:8-11, test/app.test.ts:43-44].
3. **React Renderer**: The user interface shell running inside the Electron window (or during development in Vite), interacting with the daemon via REST endpoints and SSE streams [docs/runtime.md:24-26, docs/runtime.md:67].
4. **Shared Contracts**: Common TypeScript types, protocol schemas, and validation logic shared between the daemon and renderer [src/shared/contracts.ts:1-20].

### Architecture Component Mapping

```mermaid
graph TD
  subgraph "Desktop Space"
    ElectronMain["Electron Main Process"] -->|Spawns & Supervises| Daemon["Fastify Daemon (src/daemon/app.ts)"]
    Renderer["React Renderer (src/renderer/project-shell.tsx)"] -->|Loads via Preload & IPC| ElectronMain
  end

  subgraph "Daemon Domain"
    Daemon --> ProjectManager["ProjectManager (src/daemon/projects.ts)"]
    Daemon --> AgentManager["AgentManager (src/daemon/agent.js)"]
    Daemon --> PreviewManager["PreviewManager (src/daemon/preview.js)"]
  end

  subgraph "Shared Contracts Space"
    SharedContracts["Shared Types & Schemas (src/shared/contracts.ts)"] -.-> Daemon
    SharedContracts -.-> Renderer
  end

  Renderer -->|HTTP REST / SSE (/api)| Daemon
```
*Sources: [docs/runtime.md:3-16](), [src/daemon/app.ts:32-52](), [src/renderer/project-shell.tsx:168-175](), [src/shared/contracts.ts:1-20]() *

---

## Request and Event Flow

When interacting with projects, conversations, or generative tools in the UI, the React renderer calls client wrapper methods that issue HTTP requests through Vite's proxy or the secure desktop runtime to the Fastify daemon instance (`createApp`). Real-time updates are streamed back to the renderer via Server-Sent Events [docs/runtime.md:24-26, docs/runtime.md:67].

### Daemon Request Execution Flow

```mermaid
graph LR
  UI["Renderer Client (src/renderer/api.ts)"] -->|HTTP /api/projects/:id| ViteProxy["Vite Dev Proxy / Desktop IPC"]
  ViteProxy --> FastifyApp["Fastify createApp (src/daemon/app.ts)"]
  FastifyApp --> RouteHandlers["Route Handlers (src/daemon/projects.ts)"]
  RouteHandlers --> FileSystem["Local Workspace Storage (.ohmygame/)"]
  FastifyApp --> SSE["SSE Event Stream (/events)"]
  SSE -.-> UI
```
*Sources: [src/renderer/api.ts:107-111](), [src/daemon/app.ts:32-44](), [src/daemon/projects.ts:106-126](), [docs/runtime.md:24-26]() *

---

## Child Pages & Core Sub-Topics

For deeper technical details on specific system boundaries, refer to the following child pages:

- **[Getting Started & Contributing](#1.1)** — Environment setup with `bun`, development scripts, environment variables (`.env.example`), documentation structure, and CI workflows [docs/runtime.md:44-61].
- **[Process Architecture: Desktop, Daemon, Renderer](#1.2)** — How the Electron main process spawns and supervises the daemon, secure preload bridges, window lifecycle management, custom window frames, and renderer bootstrapping [docs/runtime.md:28-54].
- **[Shared Contracts & Daemon HTTP API](#1.3)** — Core contracts in `src/shared`, REST and SSE endpoints exposed by `createApp`, the renderer `api.ts` client wrapper, access tokens, and conversation routing [src/daemon/app.ts:32-50, src/renderer/api.ts:107-115].

---

