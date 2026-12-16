<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 6 Collaboration & Server · fetched 2026-11-16 -->

# Collaboration & Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/server.md](docs/server.md)

</details>



## Purpose and Scope
FigCraft provides a local-first design environment with optional real-time multiplayer and state synchronization capabilities. The collaboration subsystem coordinates multi-user editing, ephemeral presence, real-time sync, and standalone server hosting without requiring a central account registry. 

This page serves as a high-level overview of the collaboration and server architecture. For deeper technical specifics, refer to the child pages:
- Collab Protocol & CRDT Semantics (`#6.1`)
- Networking: collab-net & Live Sessions (`#6.2`)
- figcraft-server (`#6.3`)
- Online Sharing & Account Features (`#6.4`)

Sources: `[docs/collab-protocol.md:1-27]()`, `[crates/engine/src/live.rs:1-39]()`

---

## 6.1 Collab Protocol & CRDT Semantics

The collaboration protocol relies on state-based changes, property-level last-writer-wins (LWW) resolution, change batches, fractional indexing, and client-server state coordination. Rather than replaying arbitrary commands, clients transmit deterministic state changes ("property P of object O is now V") ordered by a central server authority `[docs/collab-protocol.md:29-60]`. Undo operations are strictly per-user, isolating local edit histories from remote modifications `[crates/engine/src/live.rs:10-18]`.

For detailed information on the diff/merge mechanics, change batch structures, client/server state machines, fractional indexing, and conflict resolution policies, see [Collab Protocol & CRDT Semantics](#6.1).

```mermaid
graph TD
    NLCollab["RealTimeMultiplayer"]
    NLProtocol["CRDTAndStateSync"]
    CodeProtocol["docs/collab-protocol.md"]
    CodeEngineLive["crates/engine/src/live.rs"]
    
    NLCollab --> CodeEngineLive
    NLProtocol --> CodeProtocol
```
Sources: `[docs/collab-protocol.md:1-60]`, `[crates/engine/src/live.rs:1-19]()`

---

## 6.2 Networking: collab-net & Live Sessions

Networking and session orchestration are managed through the `collab-net` library and engine integration points `[crates/engine/src/live.rs:1-8]`. The engine maintains user presence structures (`Presence`, `Peer`), connection statuses (`Status`), and role definitions (`Role::Host`, `Role::Guest`) via `[crates/engine/src/live.rs:89-140]`. The UI layer implements presence visualization, remote cursor gliding, participant avatars, spotlight modes, and cursor chat (`[crates/ui-egui/src/live.rs:1-15]()`).

For details on session hubs, join codes, guest link routing, rate limiting, and the `LiveLink` trait integration, see [Networking: collab-net & Live Sessions](#6.2).

```mermaid
graph TD
    NLSessions["LiveSessionsAndPresence"]
    NLNetwork["CollabNetTransport"]
    CodeLiveEngine["crates/engine/src/live.rs"]
    CodeLiveUi["crates/ui-egui/src/live.rs"]
    
    NLSessions --> CodeLiveEngine
    NLNetwork --> CodeLiveUi
```
Sources: `[crates/engine/src/live.rs:1-156]`, `[crates/ui-egui/src/live.rs:1-35]()`

---

## 6.3 figcraft-server

The standalone server application (`apps/figcraft-server`) handles document persistence, log compaction, share link management, and abuse limiting (`[docs/server.md:1-16]()`). Files published to the server are stored as snapshots combined with an append-only change log, ensuring confirmed modifications survive server restarts (`[docs/server.md:3-8]()`). Access is managed using share links (edit/view) and owner tokens without requiring user accounts (`[docs/server.md:9-15]()`).

For configuration parameters, deployment guides, server storage internals, and hardening scripts, see [figcraft-server](#6.3).

```mermaid
graph TD
    NLServer["StandaloneFigcraftServer"]
    NLPersistence["DiskPersistenceAndCompaction"]
    CodeServerDocs["docs/server.md"]
    
    NLServer --> CodeServerDocs
    NLPersistence --> CodeServerDocs
```
Sources: `[docs/server.md:1-47]()`

---

## 6.4 Online Sharing & Account Features

Online sharing features bridge desktop editing with cloud or self-hosted server publication. Users can publish documents directly from the application interface (`File ▸ Publish to server…`), manage access links via the Share popover, and recover unsaved work or online files through the Home screen's online documents view (`[docs/server.md:48-73]`, `[crates/ui-egui/src/live.rs:1-115]()`).

For detailed UI workflows, sharing permissions, and recovery semantics, see [Online Sharing & Account Features](#6.4).

Sources: `[docs/server.md:48-95]`, `[crates/ui-egui/src/live.rs:77-128]()`

---

