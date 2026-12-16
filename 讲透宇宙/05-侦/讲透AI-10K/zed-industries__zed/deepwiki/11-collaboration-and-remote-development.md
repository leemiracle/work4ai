<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 11 Collaboration and Remote Development · fetched 2026-11-19 -->

# Collaboration and Remote Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/channel/src/channel_buffer.rs](crates/channel/src/channel_buffer.rs)
- [crates/channel/src/channel_store.rs](crates/channel/src/channel_store.rs)
- [crates/collab/src/api.rs](crates/collab/src/api.rs)
- [crates/collab/src/db/queries/contributors.rs](crates/collab/src/db/queries/contributors.rs)
- [crates/collab/src/rpc/connection_pool.rs](crates/collab/src/rpc/connection_pool.rs)
- [crates/collab/src/services.rs](crates/collab/src/services.rs)
- [crates/collab/tests/integration/channel_buffer_tests.rs](crates/collab/tests/integration/channel_buffer_tests.rs)
- [crates/collab/tests/integration/channel_guest_tests.rs](crates/collab/tests/integration/channel_guest_tests.rs)
- [crates/collab/tests/integration/collab_panel_tests.rs](crates/collab/tests/integration/collab_panel_tests.rs)
- [crates/collab/tests/integration/collab_tests.rs](crates/collab/tests/integration/collab_tests.rs)
- [crates/collab/tests/integration/random_project_collaboration_tests.rs](crates/collab/tests/integration/random_project_collaboration_tests.rs)
- [crates/collab_ui/src/collab_panel.rs](crates/collab_ui/src/collab_panel.rs)
- [crates/collab_ui/src/collab_panel/channel_modal.rs](crates/collab_ui/src/collab_panel/channel_modal.rs)
- [crates/collab_ui/src/collab_panel/contact_finder.rs](crates/collab_ui/src/collab_panel/contact_finder.rs)
- [crates/collab_ui/src/notifications/incoming_call_notification.rs](crates/collab_ui/src/notifications/incoming_call_notification.rs)
- [crates/collab_ui/src/notifications/project_shared_notification.rs](crates/collab_ui/src/notifications/project_shared_notification.rs)
- [crates/outline_panel/src/outline_panel.rs](crates/outline_panel/src/outline_panel.rs)

</details>



This document provides a high-level overview of Zed's real-time collaboration and remote editing features. These systems enable multi-user co-editing sessions, remote development environments across various transport layers, and integrated audio/video communication.

For deep technical details, see the following child pages:
- [Collaboration Architecture](#11.1) — Document the collab server, API/auth layers, host/guest model, entity synchronization, connection pool, and the collab database schema and migrations.
- [RPC and Protocol Buffers](#11.2) — Document the proto crate wire definitions (`zed.proto`, `git.proto`, `lsp.proto`, `call.proto`), the `rpc` crate, `AnyProtoClient` message routing, and entity message handlers.
- [Remote Editing](#11.3) — Explain SSH-based remote development, WSL support, Docker/devcontainer integration, remote server architecture, trusted worktrees/security modal, and worktree synchronization.
- [Calls, Audio and Screen Sharing](#11.4) — Document the `call` crate `Room` model, LiveKit client integration (audio playback/capture, video tracks), `livekit_api`, the audio crate pipeline, and screen sharing UI.

## Collaboration Architecture

The `collab` crate implements the central server backend, managing user authentication, channel state, and project sharing [crates/collab/src/api.rs:1-3](). Clients connect via authenticated WebSockets managed through `collab::rpc::Server` [crates/collab/tests/integration/test_server.rs:25](). The host/guest model allows multiple clients to join a shared project session, synchronizing buffers and workspace state securely. The `ConnectionPool` [crates/collab/src/rpc/connection_pool.rs:10-15]() manages active client connections and their associated users and channels. The `ChannelStore` [crates/channel/src/channel_store.rs:36-53]() on the client side manages channel invitations, participants, and states, while `CollabPanel` [crates/collab_ui/src/collab_panel.rs:55]() provides the UI representation.

Title: "Collaboration Server and Client Bridge"
```mermaid
graph TD
    subgraph "ServerSpace"
        CollabServer["collab::rpc::Server"]
        ConnectionPool["collab::rpc::connection_pool::ConnectionPool"]
        CollabApi["collab::api"]
    end

    subgraph "ClientSpace"
        Client["client::Client"]
        ChannelStore["channel::ChannelStore"]
        CollabPanel["collab_ui::collab_panel::CollabPanel"]
    end

    Client -- "RPC Messages" --> CollabServer
    CollabServer -- "Manages" --> ConnectionPool
    CollabServer -- "Uses" --> CollabApi
    Client -- "Manages" --> ChannelStore
    CollabPanel -- "Interacts with" --> ChannelStore

    style CollabServer stroke-width:2px
    style Client stroke-width:2px
```

Sources: [crates/collab/src/api.rs:1-3](), [crates/collab/tests/integration/test_server.rs:25](), [crates/collab/src/rpc/connection_pool.rs:10-15](), [crates/channel/src/channel_store.rs:36-53](), [crates/collab_ui/src/collab_panel.rs:55]()

For details, see [Collaboration Architecture](#11.1).

## RPC and Protocol Buffers

Communication between clients, remote servers, and the collab backend relies on the `rpc` crate and protobuf wire definitions. Messages are encapsulated inside `TypedEnvelope` structs [crates/rpc/src/lib.rs:16-17]() and routed via `AnyProtoClient` [crates/channel/src/channel_buffer.rs:17]() to specific entity message handlers. For example, `ChannelBuffer::handle_update_channel_buffer` [crates/channel/src/channel_buffer.rs:163-182]() processes updates for channel buffers.

Title: "RPC Message Routing Bridge"
```mermaid
graph LR
    subgraph "ProtocolSpace"
        TypedEnvelope["rpc::TypedEnvelope"]
        AnyProtoClient["rpc::AnyProtoClient"]
        ProtoMessage["rpc::proto::Message"]
    end

    subgraph "HandlerSpace"
        ChannelBufferHandler["channel::channel_buffer::ChannelBuffer::handle_update_channel_buffer"]
        ChannelBufferCollaboratorsHandler["channel::channel_buffer::ChannelBuffer::handle_update_channel_buffer_collaborators"]
    end

    AnyProtoClient -- "Sends/Receives" --> TypedEnvelope
    TypedEnvelope -- "Contains" --> ProtoMessage
    AnyProtoClient -- "Routes to" --> ChannelBufferHandler
    AnyProtoClient -- "Routes to" --> ChannelBufferCollaboratorsHandler

    style AnyProtoClient stroke-width:2px
    style ChannelBufferHandler stroke-width:2px
```

Sources: [crates/rpc/src/lib.rs:16-17](), [crates/channel/src/channel_buffer.rs:17](), [crates/channel/src/channel_buffer.rs:163-182](), [crates/channel/src/channel_buffer.rs:184-195]()

For details, see [RPC and Protocol Buffers](#11.2).

## Remote Editing

Remote development enables local instances of Zed to drive a headless `zed-remote-server` across different transport mechanisms, such as SSH, WSL, and Docker containers. Connection settings are managed through `RemoteConnectionOptions`, while worktree security and authorization are enforced via `TrustedWorktreesStore` and `SecurityModal`. The `OutlinePanel` [crates/outline_panel/src/outline_panel.rs:115-152]() can display file system entries (`FsEntry`) [crates/outline_panel/src/outline_panel.rs:127]() from remote worktrees.

Sources: [crates/outline_panel/src/outline_panel.rs:115-152](), [crates/outline_panel/src/outline_panel.rs:127]()

For details, see [Remote Editing](#11.3).

## Calls, Audio and Screen Sharing

Real-time audio, video communication, and room management are handled by the `call` crate integrated with LiveKit client services. The `ActiveCall` entity [crates/collab_ui/src/collab_panel.rs:7]() coordinates user state within call rooms [crates/collab/tests/integration/collab_tests.rs:1](), managing audio capture/playback pipelines and video track sharing. Incoming calls are presented via `IncomingCallNotification` [crates/collab_ui/src/notifications/incoming_call_notification.rs:62-64](), and shared projects trigger `ProjectSharedNotification` [crates/collab_ui/src/notifications/project_shared_notification.rs:81-86]().

Title: "Call and Audio Room Bridge"
```mermaid
graph TD
    subgraph "AudioCallSpace"
        ActiveCall["call::ActiveCall"]
        Room["call::Room"]
        IncomingCallNotification["collab_ui::notifications::incoming_call_notification::IncomingCallNotification"]
        ProjectSharedNotification["collab_ui::notifications::project_shared_notification::ProjectSharedNotification"]
    end

    subgraph "ClientStateSpace"
        CollabPanel["collab_ui::collab_panel::CollabPanel"]
        ChannelModal["collab_ui::collab_panel::channel_modal::ChannelModal"]
        ContactFinder["collab_ui::collab_panel::contact_finder::ContactFinder"]
    end

    ActiveCall -- "Manages" --> Room
    ActiveCall -- "Triggers" --> IncomingCallNotification
    Room -- "Emits" --> ProjectSharedNotification
    CollabPanel -- "Interacts with" --> ActiveCall
    CollabPanel -- "Opens" --> ChannelModal
    CollabPanel -- "Opens" --> ContactFinder

    style ActiveCall stroke-width:2px
    style CollabPanel stroke-width:2px
```

Sources: [crates/collab_ui/src/collab_panel.rs:7](), [crates/collab/tests/integration/collab_tests.rs:1](), [crates/collab_ui/src/notifications/incoming_call_notification.rs:62-64](), [crates/collab_ui/src/notifications/project_shared_notification.rs:81-86](), [crates/collab_ui/src/collab_panel.rs:43-44](), [crates/collab_ui/src/collab_panel/channel_modal.rs:32-36](), [crates/collab_ui/src/collab_panel/contact_finder.rs:12-14]()

For details, see [Calls, Audio and Screen Sharing](#11.4).

---

