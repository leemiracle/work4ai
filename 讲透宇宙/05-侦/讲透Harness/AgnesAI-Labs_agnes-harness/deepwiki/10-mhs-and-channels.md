<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 10 MHS and Channels · fetched 2026-11-13 -->

# MHS and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/base/src/ecosystem.ts](packages/base/src/ecosystem.ts)
- [packages/channels/src/runner/ref-store.ts](packages/channels/src/runner/ref-store.ts)
- [packages/channels/test/boundary.test.ts](packages/channels/test/boundary.test.ts)
- [packages/channels/test/ref-store.test.ts](packages/channels/test/ref-store.test.ts)
- [packages/mhs/test/hub-plugin.slow.test.ts](packages/mhs/test/hub-plugin.slow.test.ts)

</details>



The **MHS and Channels** module encompasses the protocols, device runtimes, and external channel adapters that operate outside the core agent loop. While the core engine [packages/base/src/ecosystem.ts:79-103]() manages sessions, inference, and tool execution, the MHS (Model Hardware Standard) and Channels layers handle external peripheral interaction, hardware device telemetry, and messaging channel delivery bridges.

This parent page provides a high-level summary of device specifications, hub services, messaging runtimes, and persistence mechanisms. For deep technical specifications, see the child pages:
- [Model Hardware Standard (MHS)](#10.1)
- [Channels Package](#10.2)

---

## 10.1 Model Hardware Standard (MHS)

The Model Hardware Standard (MHS) defines the protocol, schema, local server, and Python device SDK required to connect hardware devices and peripherals to Agnes Harness. The local hub plugin manages background listening services, port allocation, and local daemon socket communication [packages/mhs/test/hub-plugin.slow.test.ts:53-70]().

The MHS runtime exposes device tools (such as `list_devices`, `read_device`, `call_device`, `set_device`, `stop_device`, `watch_device`, and `unwatch_device`) and registers context hooks that allow agents to interact with physical sensors and controllers [packages/mhs/test/hub-plugin.slow.test.ts:110-172]().

For details, see [Model Hardware Standard (MHS)](#10.1).

### Diagram: MHS Hub Runtime and Device Tools

```mermaid
graph TD
    Client["ClientWorkspace"] -->|WebSocket| HubServer["startHub"]
    HubServer -->|Lifecycle| HubApply["hub.apply"]
    HubApply -->|Register| ToolList["list_devices / read_device"]
    HubApply -->|IPC Socket| DaemonSock["Daemon Socket owner.json"]
```

Sources: `packages/mhs/test/hub-plugin.slow.test.ts`

---

## 10.2 Channels Package

The `@agnes/channels` package provides external communication channel runners, durable message reference tracking (`RefStore`), boundary contracts, and deployment assets. Channels isolate platform-specific logic and maintain outbound progress across messaging platforms [packages/channels/src/runner/ref-store.ts:26-39]().

Persistence is managed via `RefStore`, a SQLite-backed storage engine configured with WAL journaling and platform-specific fsync tuning (`PRAGMA checkpoint_fullfsync` on macOS) [packages/channels/src/runner/ref-store.ts:26-39](). The package enforces strict boundary checks to ensure that daemon discovery and private credential file dependencies are properly contained within their designated entrypoints [packages/channels/test/boundary.test.ts:40-53]().

For details, see [Channels Package](#10.2).

### Diagram: Channels Persistence and RefStore Architecture

```mermaid
graph TD
    ChannelRunner["ChannelRunner"] -->|Upsert Ref| RefStore["RefStore"]
    RefStore -->|WAL Mode| SQLite["DatabaseSync sessions.db"]
    RefStore -->|Migration| LegacyMigrate["migrate() refs_v2"]
    BoundaryTest["boundary.test.ts"] -->|Inspect Imports| SourceFiles["sourceFiles()"]
```

Sources: `packages/channels/src/runner/ref-store.ts`, `packages/channels/test/boundary.test.ts`

---

