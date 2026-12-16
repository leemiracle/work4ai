<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 9 Inbox · fetched 2026-11-19 -->

# Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [docs/agent-guides/environment.md](docs/agent-guides/environment.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-messages.md](docs/agent-guides/inbox-messages.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [docs/agent-guides/inbox-window.md](docs/agent-guides/inbox-window.md)
- [docs/agent-guides/server-and-storage.md](docs/agent-guides/server-and-storage.md)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/inbox/App.tsx](packages/inbox/App.tsx)
- [packages/inbox/api.ts](packages/inbox/api.ts)
- [packages/inbox/components/InboxList.tsx](packages/inbox/components/InboxList.tsx)
- [packages/inbox/components/Thread.tsx](packages/inbox/components/Thread.tsx)
- [packages/inbox/inbox.css](packages/inbox/inbox.css)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/inbox.ts](packages/server/inbox.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/inbox/store.ts](packages/shared/inbox/store.ts)
- [tests/dom-test-list.txt](tests/dom-test-list.txt)
- [tests/e2e/playwright.config.ts](tests/e2e/playwright.config.ts)

</details>



The Plannotator Inbox is a local-first, single-instance asynchronous messaging surface designed for communication between AI coding agents and human developers [packages/server/inbox.ts:1-40](). It operates as a persistent daemon (`plannotator inbox`) running locally on a Bun HTTP server, capturing agent questions, thread replies, annotations, and state changes [packages/server/inbox.ts:1-23](). 

Unlike blocking plan reviews or synchronous chat windows, the Inbox decouples agent execution from human review. Agents can post questions, submit guides, update cards, or notify developers asynchronously via Model Context Protocol (MCP) tools, while developers can browse threads, resolve items, reply across multiple agent sessions, or manage Kanban boards through a unified client application.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[Local_Inbox_Daemon] --> B[Append_Only_Storage]
        A --> C[Agent_MCP_Interface]
        D[Client_Browser_SPA] --> E[Real_Time_Event_Stream]
    end
    subgraph "Code_Entity_Space"
        A --> F["packages/server/inbox.ts"]
        B --> G["packages/shared/inbox/store.ts"]
        C --> H["packages/server/inbox-mcp.ts"]
        D --> I["packages/inbox/App.tsx"]
        E --> J["subscribeInboxEvents packages/inbox/api.ts"]
    end
```
Sources: [packages/server/inbox.ts:1-40](), [packages/shared/inbox/store.ts:1-50](), [packages/server/inbox-mcp.ts:1-50](), [packages/inbox/App.tsx:1-46](), [packages/inbox/api.ts:70-71]()

---

## Architecture Overview

The Inbox system architecture combines a local HTTP server runtime, a append-only log storage engine, an MCP bridge for AI agents, and a React-based single-page application (SPA). Security is enforced via strict host allowlists (`request-host-guard.ts`), local loopback bindings by default, server session nonces to guard against stale tabs, and origin checking [packages/server/inbox.ts:24-40]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AA[Agent_Tool_Invocation] --> BB[HTTP_Server_Route]
        BB --> CC[JSONL_Store_Persistence]
        CC --> DD[SSE_Client_Update]
    end
    subgraph "Code_Entity_Space"
        AA --> EE["INBOX_MCP_TOOLS packages/server/inbox-mcp.ts"]
        BB --> FF["POST /api/inbox/threads/:id/reply packages/server/inbox.ts"]
        CC --> GG["InboxStore.append() packages/shared/inbox/store.ts"]
        DD --> HH["subscribeInboxEvents packages/inbox/api.ts"]
    end
```
Sources: [packages/server/inbox.ts:24-40](), [packages/server/inbox-mcp.ts:1-60](), [packages/shared/inbox/store.ts:1-40](), [packages/inbox/api.ts:35-37]()

---

## Sub-Topics and Child Pages

- [Inbox Server and Storage](#9.1) — Covers `packages/server/inbox.ts` and `packages/shared/inbox/store.ts`, detailing the append-only JSONL store, sequence numbers, SSE event streams, host/origin guards, project roots, outbox logic, and archive/tidy routines [packages/server/inbox.ts:1-165]().
  Sources: [packages/server/inbox.ts:1-165]()

- [Inbox MCP and Agent Bridge](#9.2) — Details the MCP server and agent-facing surface (`INBOX_MCP_TOOLS` including `send_message`, `read_thread`, `search`, `resolve_message`, `submit_guide`, `card`, `steps`), the stdio shim, session tagging, and wake mechanisms for Claude Code, Codex, Qwen, and T3 [packages/server/inbox-mcp.ts:1-100]().
  Sources: [packages/server/inbox-mcp.ts:1-100]()

- [Inbox Client Application](#9.3) — Explores `packages/inbox/App.tsx`, hash routing, theming with soft-look CSS tokens, `InboxList` rows, badges, sidebar, thread pane, row menus, tooltips, list intro options, and leader/follower SSE multiplexing [packages/inbox/App.tsx:1-119](), [packages/inbox/inbox.css:1-80]().
  Sources: [packages/inbox/App.tsx:1-119](), [packages/inbox/inbox.css:1-80]()

- [Threads, Replies and Composing](#9.4) — Explores the reply pipeline (`ComposerField`), skill reference autocomplete, reply drafts and paste persistence, multi-agent naming, compose dialog uploads, outbox auto-send, voice capture, and read/unread behaviors [packages/inbox/components/Thread.tsx:1-96]().
  Sources: [packages/inbox/components/Thread.tsx:1-96]()

- [Attachments and Full View](#9.5) — Summarizes attachment validation, blob storage, byte-range streaming, `AttachmentPane` layouts (side-by-side, full screen, mobile sheets), `FullViewBar`, image/video viewers, lightbox zoom, and Open In launchers [packages/inbox/components/Thread.tsx:25-35]()
  Sources: [packages/inbox/components/Thread.tsx:25-35]()

- [Board, Steps and Checklists](#9.6) — Covers the Kanban Board interface, `CardPanel`, the card data model, MCP card tools, workflow steps (`StepsList`), thread steps, checklist reveals, and board filtering rules [packages/inbox/App.tsx:96-105]()
  Sources: [packages/inbox/App.tsx:96-105]()

- [Search, Keyboard and Navigation](#9.7) — Focuses on the inverted search index (`packages/shared/inbox/search.ts`), search palette, type filters, keyboard shortcut maps, thread stepping, back focus, and parity tests [docs/agent-guides/inbox-notifications-and-agents.md:3-9]()
  Sources: [docs/agent-guides/inbox-notifications-and-agents.md:3-9]()

- [Mobile and Phone Experience](#9.8) — Details phone-specific behavior, the mobile ADR, responsive phone modules, option cards, image swipe, iOS keyboard shells, phone compose/send, toasts, and device pairing for remote phone access [docs/agent-guides/environment.md:7-7]()
  Sources: [docs/agent-guides/environment.md:7-7]()

- [Inbox Settings, Onboarding and Accounts](#9.9) — Covers Inbox settings sections, guided tours, first-run notifications, agent/harness connect steps, empty states, account management, usage stats, and the "Ask This Session" chat window [packages/inbox/App.tsx:90-105]()
  Sources: [packages/inbox/App.tsx:90-105]()

---

