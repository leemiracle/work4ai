<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 12 Website and Documentation · fetched 2026-11-13 -->

# Website and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [website/.assetsignore](website/.assetsignore)
- [website/chat.html](website/chat.html)
- [website/components.json](website/components.json)
- [website/docs-src/.vitepress/config.mts](website/docs-src/.vitepress/config.mts)
- [website/docs-src/tutorials/index.md](website/docs-src/tutorials/index.md)
- [website/src/chat.css](website/src/chat.css)
- [website/src/chat.jsx](website/src/chat.jsx)
- [website/src/components/ui/attachment.tsx](website/src/components/ui/attachment.tsx)
- [website/src/components/ui/avatar.tsx](website/src/components/ui/avatar.tsx)
- [website/src/components/ui/badge.tsx](website/src/components/ui/badge.tsx)
- [website/src/worker.js](website/src/worker.js)
- [website/wrangler.jsonc](website/wrangler.jsonc)

</details>



This section describes the web infrastructure and documentation system for exo. The project uses a unified deployment model where static documentation, a React-based chat application, and a Cloudflare Workers backend coexist within the `website/` directory and are served from a single Cloudflare Workers instance.

## Documentation Infrastructure (VitePress)

The exo documentation is built using **VitePress** and located in `website/docs-src/`. It serves as the primary technical resource for users and developers.

### Configuration and Structure
The site is configured via `website/docs-src/.vitepress/config.mts`. Key implementation details include:
*   **Base Path**: The documentation is served under the `/docs/` subpath [[website/docs-src/.vitepress/config.mts:8-8]]().
*   **Output Directory**: Build artifacts are emitted to `../dist/docs`, allowing the Cloudflare Worker to serve them as static assets [[website/docs-src/.vitepress/config.mts:9-9]]().
*   **Sidebar**: Organized into four main sections: Overview, Getting Started, Concepts, and Tutorials [[website/docs-src/.vitepress/config.mts:30-86]]().

### Content Organization
| Section | Purpose |
| :--- | :--- |
| **Getting Started** | Installation, first sessions, and sandboxed conversations [[website/docs-src/.vitepress/config.mts:33-45]](). |
| **Concepts** | Deep dives into the Data Model, Time Travel, Bindings, and the Canonical Agent [[website/docs-src/.vitepress/config.mts:47-68]](). |
| **Tutorials** | Step-by-step guides for custom agents and game integrations [[website/docs-src/tutorials/index.md:1-20]](). |

**Sources:** [[website/docs-src/.vitepress/config.mts]](), [[website/docs-src/tutorials/index.md]]()

---

## ExoChat Marketing and Web Application

The marketing site and the **ExoChat** interface are built using **React 19** and **Tailwind CSS**.

### Implementation Details
*   **Entry Point**: `website/chat.html` serves as the shell, loading `website/src/chat.jsx` as a module [[website/chat.html:9-9]]().
*   **UI Components**: Uses a custom set of components (built on Radix UI and Shadcn) located in `website/src/components/ui/`, including `Avatar`, `Bubble`, `MessageScroller`, and `Attachment` [[website/src/chat.jsx:14-41]]().
*   **Styling**: Controlled by `website/src/chat.css`, which defines a dark-themed color palette and specific utilities for chat bubbles and tool attachments [[website/src/chat.css:70-109]]().

### Application State
The `ChatApp` component [[website/src/chat.jsx:43-43]]() manages the session state, including:
*   **Events**: A list of chat events (messages, tool calls, notices) [[website/src/chat.jsx:45-47]]().
*   **Status**: Real-time connection status for the WebSocket (signal), the peer (user/agent), and data encryption [[website/src/chat.jsx:53-70]]().

**Sources:** [[website/src/chat.jsx]](), [[website/chat.html]](), [[website/src/chat.css]]()

---

## ExoChat Web Worker (Cloudflare Workers)

The backend infrastructure is a Cloudflare Worker defined in `website/src/worker.js`. It handles static asset routing and provides a signaling layer for peer-to-peer chat sessions via **Durable Objects**.

### RendezvousSession (Durable Object)
The `RendezvousSession` class [[website/src/worker.js:14-14]]() manages WebSocket-based communication between an agent and a user.

*   **Role Management**: It supports two roles: `agent` and `user` [[website/src/worker.js:193-198]]().
*   **Message Relaying**: Messages sent by one peer are broadcast to the other peer(s) in the same session via `webSocketMessage` [[website/src/worker.js:62-93]]().
*   **Presence**: It broadcasts a `presence` message whenever a peer joins or leaves, allowing the UI to update connection indicators [[website/src/worker.js:110-131]]().
*   **TTL**: Sessions have a 30-minute Time-To-Live (TTL), enforced by an `alarm` that closes sockets and clears storage [[website/src/worker.js:11-11]](), [[website/src/worker.js:103-108]]().

### Routing Logic
The main worker `fetch` handler [[website/src/worker.js:135-177]]() routes requests based on path patterns:
1.  **WebSockets**: Paths matching `WS_PATH_PATTERN` (/chat/ws/:id) are routed to the `RENDEZVOUS` Durable Object [[website/src/worker.js:148-153]]().
2.  **Session Pages**: `isSessionPage` [[website/src/worker.js:179-191]]() checks for paths like `/chat/s/:id` or `/chat/agent/:id` to serve the `chat.html` asset [[website/src/worker.js:155-159]]().
3.  **Static Assets**: All other requests are served from the `ASSETS` binding, which points to the `dist` directory [[website/src/worker.js:174-175]](), [[website/wrangler.jsonc:5-9]]().

### ExoChat Data Flow
The following diagram illustrates how a user on a mobile device connects to an agent running on a desktop via the Cloudflare Worker.

**ExoChat Signaling and Relay Flow**
```mermaid
sequenceDiagram
    participant P as "Phone (User)"
    participant W as "Cloudflare Worker (fetch)"
    participant DO as "RendezvousSession (Durable Object)"
    participant A as "Agent (Desktop)"

    Note over P, A: "Session established via /chat?c=ID&role=user"
    P->>W: "WebSocket Upgrade (/chat/ws/ID?role=user)"
    W->>DO: "stub.fetch(request)"
    DO-->>P: "101 Switching Protocols"
    DO->>DO: "broadcastPresence()"
    DO-->>A: "{\"type\": \"presence\", \"roles\": [\"user\"]}"
    
    A->>DO: "Encrypted Frame (webSocketMessage)"
    DO->>DO: "Relay logic (webSocketMessage)"
    DO->>P: "Relay Encrypted Frame"
    P->>P: "Decrypt & Render UI"
```
**Sources:** [[website/src/worker.js:14-132]](), [[website/src/worker.js:148-176]]()

---

## Deployment Configuration

The deployment is managed via `website/wrangler.jsonc`.

### Key Bindings
*   **Durable Objects**: The `RENDEZVOUS` binding links to the `RendezvousSession` class [[website/wrangler.jsonc:10-17]]().
*   **Assets**: The `dist` directory is mapped to the `ASSETS` binding [[website/wrangler.jsonc:5-7]]().
*   **Migrations**: SQLite storage for Durable Objects is initialized via the `v1` migration using `new_sqlite_classes` [[website/wrangler.jsonc:18-23]]().

### Build and Ignore Rules
The `.assetsignore` file ensures that source code and configuration files are not uploaded as public assets, restricting the deployment to the compiled `dist` folder [[website/.assetsignore:1-5]]().

### Code-to-System Mapping

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **Session Relay** | `RendezvousSession` | [[website/src/worker.js:14-14]]() |
| **Documentation Config** | `defineConfig` | [[website/docs-src/.vitepress/config.mts:7-7]]() |
| **Chat Entry Point** | `ChatApp` | [[website/src/chat.jsx:43-43]]() |
| **Relay Logic** | `webSocketMessage` | [[website/src/worker.js:62-62]]() |
| **Asset Binding** | `ASSETS` | [[website/wrangler.jsonc:6-6]]() |

**ExoChat Component Architecture**
```mermaid
graph TD
    subgraph "Browser (Client)"
        UI["ChatApp (chat.jsx)"]
        WS_C["WebSocket Client"]
        SEC["deriveRelayKey (chat.jsx)"]
    end

    subgraph "Cloudflare Edge"
        WORKER["Worker fetch (worker.js)"]
        DO["RendezvousSession (Durable Object)"]
        SQL["SQLite (new_sqlite_classes)"]
    end

    UI --> SEC
    UI --> WS_C
    WS_C <--> WORKER
    WORKER <--> DO
    DO <--> SQL
```

**Sources:** [[website/wrangler.jsonc]](), [[website/src/worker.js]](), [[website/src/chat.jsx]]()

---

