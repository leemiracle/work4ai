<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 7 Programmatic Frontends: Serve Hub & ACP · fetched 2026-11-13 -->

# Programmatic Frontends: Serve Hub & ACP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/model.ts](desktop/frontend-next/src/port/model.ts)
- [internal/assembly/boot/effect_skill_invocation_test.go](internal/assembly/boot/effect_skill_invocation_test.go)
- [internal/assembly/boot/effect_unknown_slash_test.go](internal/assembly/boot/effect_unknown_slash_test.go)
- [internal/frontend/serve/attribution.go](internal/frontend/serve/attribution.go)
- [internal/frontend/serve/inprocess.go](internal/frontend/serve/inprocess.go)
- [internal/frontend/serve/inprocess_test.go](internal/frontend/serve/inprocess_test.go)
- [internal/frontend/serve/serve.go](internal/frontend/serve/serve.go)
- [internal/frontend/serve/settings.go](internal/frontend/serve/settings.go)
- [internal/frontend/serve/submit_fast_turn_test.go](internal/frontend/serve/submit_fast_turn_test.go)
- [internal/frontend/termrender/theme.go](internal/frontend/termrender/theme.go)
- [internal/frontend/termrender/transcript.go](internal/frontend/termrender/transcript.go)
- [internal/frontend/termrender/transcript_test.go](internal/frontend/termrender/transcript_test.go)
- [internal/frontend/tui/client.go](internal/frontend/tui/client.go)
- [internal/frontend/tui/e2e_test.go](internal/frontend/tui/e2e_test.go)
- [internal/frontend/tui/help_test.go](internal/frontend/tui/help_test.go)
- [internal/frontend/tui/restore.go](internal/frontend/tui/restore.go)
- [internal/frontend/tui/restore_argument_normalization_test.go](internal/frontend/tui/restore_argument_normalization_test.go)
- [internal/frontend/tui/transcript.go](internal/frontend/tui/transcript.go)
- [internal/frontend/tui/transcript_test.go](internal/frontend/tui/transcript_test.go)
- [internal/session/control/admission_guard.go](internal/session/control/admission_guard.go)
- [internal/session/control/admission_test.go](internal/session/control/admission_test.go)
- [internal/session/control/generation.go](internal/session/control/generation.go)
- [internal/session/control/submit_admission_test.go](internal/session/control/submit_admission_test.go)
- [internal/session/control/turn_submit.go](internal/session/control/turn_submit.go)

</details>



This page provides an overview of the programmatic and non-interactive frontends in Reasonix: the HTTP/SSE serve hub that backs desktop and browser clients, the multi-workspace studio host, the ACP stdio JSON-RPC agent for IDEs, and the provider setup and model management APIs [internal/frontend/serve/serve.go:1-6, internal/frontend/serve/inprocess.go:52-54]. These components interact directly with the transport-agnostic session controller `control.SessionAPI` [internal/session/control/port.go:32-52].

### Programmatic Architecture Overview

The following diagram maps external transport layers and programmatic frontends to the core kernel entities and service structs.

```mermaid
graph TD
    subgraph "External Clients"
        Browser["BrowserOrDesktopClient"]
        IDE["EditorOrACPClient"]
        StudioHost["StudioHostProcess"]
    end

    subgraph "Frontend Package Space"
        Serve["internal/frontend/serve.Server"]
        ACP["internal/frontend/acp.service"]
        InProcess["internal/frontend/serve.Hub"]
    end

    subgraph "Kernel Session Space"
        Ctrl["control.SessionAPI"]
        Broadcaster["serve.Broadcaster"]
        Sink["event.Sink"]
    end

    Browser -- "HTTP / SSE" --> Serve
    IDE -- "stdio JSON-RPC" --> ACP
    StudioHost -- "In-Process Client / Hub" --> InProcess

    Serve -- "Calls" --> Ctrl
    ACP -- "Calls" --> Ctrl
    InProcess -- "Drives Multi-Pane" --> Serve
    
    Ctrl -- "Emits" --> Sink
    Sink -- "Broadcasts Events" --> Broadcaster
    Broadcaster -- "SSE Stream" --> Browser
```
Sources: [internal/frontend/serve/serve.go:41-80](), [internal/frontend/acp/service.go:123-160](), [internal/session/control/port.go:37-52]()

---

## 7.1 HTTP Serve Server & Routes

The `internal/frontend/serve` package implements a RESTful control API backed by Server-Sent Events (SSE) for real-time state synchronization [internal/frontend/serve/serve.go:1-6]. It maps endpoints to session operations via `Server` structs [internal/frontend/serve/serve.go:39-97], handling attachments, history catalogs, setting updates [internal/frontend/serve/settings.go:36-53], and in-process execution modes [internal/frontend/serve/inprocess.go:52-54].

For detailed technical coverage of endpoints, SSE broadcasting, attachments, history catalogs, and QR pairing authentication, see [HTTP Serve Server & Routes](#7.1).

Sources: [internal/frontend/serve/serve.go:1-120](), [internal/frontend/serve/settings.go:36-53](), [internal/frontend/serve/inprocess.go:52-54]()

---

## 7.2 Studio Host & Workspace Hub

The studio host runtime manages multi-workspace orchestration, session sweeping, configuration trees, and the shared surface contract required by the desktop shell. It acts as the process supervisor bridging multiple `serve.Server` instances under a unified hub architecture (`serve.Hub`) [internal/frontend/serve/inprocess.go:52-54].

For implementation details on workspace trees, session sweeping, and the desktop surface contract, see [Studio Host & Workspace Hub](#7.2).

Sources: [internal/frontend/serve/serve.go:41-97](), [internal/frontend/serve/inprocess.go:52-54]()

---

## 7.3 ACP Protocol (Agent Client Protocol)

The `internal/frontend/acp` package implements Agent Client Protocol v1 over standard input and output as an NDJSON JSON-RPC 2.0 agent [docs/ACP.md:9-12]. It manages session initialization, execution lifecycles (`session/new`, `session/prompt`, `session/cancel`) [docs/ACP.md:92-101], shell prompt forwarding [internal/frontend/acp/shell_prompt.go:17-34], and permission request translation [internal/frontend/acp/service.go:29-56].

For editor integration instructions, session configuration state [docs/ACP.md:113-120], MCP server status reporting, and locking behavior, see [ACP Protocol (Agent Client Protocol)](#7.3).

Sources: [docs/ACP.md:9-102](), [internal/frontend/acp/service.go:29-56](), [internal/frontend/acp/shell_prompt.go:17-34]()

---

## 7.4 Provider Setup & Model Management APIs

The serve provider endpoints (`providers.go`, `provider_edit`, `provider_check`) handle dynamic credential configuration, connection testing, reasoning effort switches [internal/frontend/serve/settings.go:176-189], and model catalog synchronization with vendor presets. These APIs power both headless setups and the desktop connection management views.

For deep dives into vendor presets, effort toggle wiring, and connection validation endpoints, see [Provider Setup & Model Management APIs](#7.4).

Sources: [internal/frontend/serve/settings.go:176-189](), [internal/frontend/serve/serve.go:1-120]()

---

