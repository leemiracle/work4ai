<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 7 Backend Integration & Session State · fetched 2026-11-16 -->

# Backend Integration & Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/client.go](internal/api/client.go)
- [internal/app/session.go](internal/app/session.go)

</details>



## Purpose & Scope

This section outlines how BINNY communicates with external infrastructure and maintains live execution state. The backend integration layer provides an authenticated HTTP client (`api.Client`) that interfaces directly with existing OpenBIN and OpenAPK backend controllers without requiring custom server endpoints [internal/api/client.go:1-5]. Concurrently, the session management layer (`app.Session`) serves as the single source of truth for the Terminal UI (TUI) and agent engine, tracking analysis lenses (`Mode`), analyst intervention levels (`Autonomy`), state machine progression (`Phase`), and resource budgets [internal/app/session.go:1-90].

For exhaustive technical specifications, refer to the child pages:
- [OpenBin API Client & Types](#7.1)
- [Session Model](#7.2)

---

## Backend & Session Architecture

BINNY decouples network operations from interactive state management. The `api.Client` uses an injected `TokenSource` to authenticate REST requests, automatically retrying transient errors while propagating caller errors [internal/api/client.go:23-106]. The `app.Session` container aggregates this client alongside active configurations, sample metadata, and phase tracking fields [internal/app/session.go:64-90].

```mermaid
graph TD
    sub5[""Code Entity Space""]
    sub5_session[""app.Session (internal/app/session.go:65)""]
    sub5_client[""api.Client (internal/api/client.go:29)""]
    sub5_tokens[""TokenSource (internal/api/client.go:23)""]
    sub5_do[""do() (internal/api/client.go:56)""]

    sub5_session --> sub5_client
    sub5_client --> sub5_tokens
    sub5_client --> sub5_do
```
*Figure 1: Backend and Session Component Interactions.*

Sources: `[internal/api/client.go:23-106]`, `[internal/app/session.go:64-90]`

---

## OpenBin API Client & Types

The API integration layer communicates with the OpenBIN/OpenAPK platform to fetch projects, traverse file trees, query decompiled code, execute symbol lookups, and retrieve binary analysis blobs [internal/api/client.go:108-205]. It manages connection timeouts and JSON serialization transparently.

For details, see [OpenBin API Client & Types](#7.1).

Sources: `[internal/api/client.go:108-205]`

---

## Session Model

The session model (`app.Session`) encapsulates the live execution state of BINNY [internal/app/session.go:64-90]. It tracks the active analysis lens (`ModeMalware` vs `ModeVuln`) [internal/app/session.go:13-20], automation depth (`Autonomous`, `Supervised`, `Collaborative`) [internal/app/session.go:24-35], state machine progression (`PhaseSelect` through `PhaseReview`) [internal/app/session.go:49-62], and per-project token spending limits [internal/app/session.go:179-192].

For details, see [Session Model](#7.2).

Sources: `[internal/app/session.go:13-90]`, `[internal/app/session.go:179-192]`

---

