<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 6 Spaces and Harbor · fetched 2026-11-19 -->

# Spaces and Harbor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/apps/renderer/src/components/spaces-view.tsx](apps/x/apps/renderer/src/components/spaces-view.tsx)
- [apps/x/apps/renderer/src/components/spaces/files-tab.tsx](apps/x/apps/renderer/src/components/spaces/files-tab.tsx)
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx](apps/x/apps/renderer/src/components/spaces/general-stream.tsx)
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx](apps/x/apps/renderer/src/components/spaces/message-row.tsx)
- [apps/x/apps/renderer/src/components/spaces/space-rail.tsx](apps/x/apps/renderer/src/components/spaces/space-rail.tsx)
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx](apps/x/apps/renderer/src/components/spaces/thread-pane.tsx)
- [apps/x/apps/renderer/src/hooks/use-space-chat.ts](apps/x/apps/renderer/src/hooks/use-space-chat.ts)
- [apps/x/apps/renderer/src/hooks/use-spaces.ts](apps/x/apps/renderer/src/hooks/use-spaces.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)

</details>



This page provides a high-level overview of Rowboat's collaborative "Spaces" feature and the "Harbor" server that powers it. Spaces are designed for real-time collaboration, allowing users to share and co-edit documents, chat, and manage tasks within a structured environment. The Harbor server acts as the backend, managing data persistence, real-time updates, and user authentication for these collaborative spaces.

For detailed information on specific aspects, please refer to the linked child pages.

## Spaces UI

The Spaces UI, primarily implemented in `SpacesView` [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103](), offers a rich, interactive experience for users. It features a flexible two-column layout that adapts to screen size, allowing users to view chat streams, threads, files, and whiteboards simultaneously or individually. The UI includes a dedicated space rail for navigation, a general stream for main conversations, and thread panes for focused discussions. Users can compose messages with rich markdown, manage files, utilize a whiteboard, and interact with features like search, polls, emojis, and bookmarks. Notification preferences and unread indicators ensure users stay informed.

For a deep dive into the UI components and their interactions, see [Spaces UI](#6.1).

### Spaces UI Layout

The `SpacesView` component [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]() is the root of the Spaces UI, managing the overall layout and state. It dynamically adjusts between a single-column and two-column display based on available width, with a `SPLIT_FLOOR` of 960px [apps/x/apps/renderer/src/components/spaces-view.tsx:61-61]() determining the threshold.

```mermaid
graph TD
    A[SpacesView] --> B{Space Selection}
    B -- "Selected Org & Space" --> C[SpacePane]
    C --> D[SpaceRail]
    C --> E[Chat Column]
    C --> F[Doc Column]

    D -- "Navigation" --> E
    D -- "Navigation" --> F

    E -- "General Stream" --> G[GeneralStream]
    E -- "Thread View" --> H[ThreadPane]

    F -- "File Viewer" --> I[FileColumn]
    F -- "Whiteboard" --> J[WhiteboardPane]

    G -- "Composer" --> K[Composer]
    H -- "Composer" --> K

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/x/apps/renderer/src/components/spaces-view.tsx:90-103]()
- [apps/x/apps/renderer/src/components/spaces-view.tsx:61-61]()

### General Stream and Thread Panes

The `GeneralStream` component [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]() displays the main conversation flow within a space, showing root messages and handling message loading, presence indicators, and read states. The `ThreadPane` component [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]() provides a focused view for discussions, displaying a root message and its replies. Both utilize the `Composer` [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:4-4]() for message input and `MessageRow` [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-26]() for rendering individual messages.

```mermaid
graph TD
    A[GeneralStream] --> B[MessageRow]
    A --> C[Composer]
    A --> D[TypingIndicator]
    A --> E[NewDivider]

    F[ThreadPane] --> B
    F --> C
    F --> D
    F --> E
    F --> G[ArtifactsSummary]

    B -- "Reactions" --> H[ReactionChips]
    B -- "Link Previews" --> I[MessageLinkPreview]
    B -- "Polls" --> J[PollCard]

    C -- "Markdown Input" --> K[Tiptap Editor]
    C -- "Mentions" --> L[resolveMentions]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:46-66]()
- [apps/x/apps/renderer/src/components/spaces/thread-pane.tsx:44-73]()
- [apps/x/apps/renderer/src/components/spaces/general-stream.tsx:4-4]()
- [apps/x/apps/renderer/src/components/spaces/message-row.tsx:24-26]()

## Spaces Client and IPC

The `@x/core` spaces client handles the client-side logic for interacting with Harbor. This includes managing organizations (`OrgWithSpaces` [apps/x/apps/renderer/src/hooks/use-spaces.ts:10-10]()), live presence (`SpacePresence` [apps/x/apps/renderer/src/hooks/use-space-chat.ts:20-20]()), and a blob cache. It also manages mention watching and notification preferences, scheduling updates as needed. The main Electron process exposes an IPC surface (`window.ipc.invoke` [apps/x/apps/renderer/src/components/spaces/files-tab.tsx:109-111]()) for renderer processes to communicate with the backend, including functionality for link previews.

For a detailed explanation of the client-side architecture and inter-process communication, see [Spaces Client and IPC](#6.2).

## Harbor Server

Harbor is the reference server implementation for the Spaces Protocol [apps/harbor/CONTRACT.md:1-3](). It provides the backend services for collaborative spaces, including message storage, file management, and real-time event delivery. The server exposes three main "doors": HTTP for RESTful API calls (`http.ts` [apps/harbor/packages/server/src/http.ts:1-1]()), WebSocket for live updates (`ws.ts`), and MCP for agent interactions (`mcp.ts`). Data is persisted using a PostgreSQL database (`pg-store.ts` [apps/harbor/packages/server/src/pg-store.ts:28-30]()) or an in-memory store (`memory-store.ts` [apps/harbor/packages/server/src/memory-store.ts:1-1]()) for development. It includes a merge engine (`merge.ts` [apps/harbor/packages/server/src/merge.ts:1-1]()) for conflict resolution, robust authentication drivers (dev and OIDC), and blob storage for binary assets. Database schema changes are managed through versioned migrations (`migrations.ts` [apps/harbor/packages/server/src/migrations.ts:20-20]()).

For an in-depth look at the server's architecture and components, see [Harbor Server](#6.3).

### Harbor Service Core

The `HarborService` class [apps/harbor/packages/server/src/service.ts:106-110]() is the central component of the Harbor server, implementing the core business logic for all Spaces operations. It interacts with the `Store` interface [apps/harbor/packages/server/src/store.ts:1-1]() for data persistence and the `SpaceHub` [apps/harbor/packages/server/src/hub.ts:1-1]() for real-time event publishing.

```mermaid
graph TD
    A[HarborService] --> B[Store Interface]
    A --> C[SpaceHub]
    A --> D[BlobStore]
    A --> E[Merge Engine]

    B -- "PostgreSQL" --> F[PgStore]
    B -- "In-Memory" --> G[MemoryStore]

    F --> H[migrations.ts]

    C -- "WebSocket" --> I[ws.ts]
    C -- "HTTP" --> J[http.ts]
    C -- "MCP" --> K[mcp.ts]

    E --> L[merge3]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [apps/harbor/packages/server/src/service.ts:106-110]()
- [apps/harbor/packages/server/src/store.ts:1-1]()
- [apps/harbor/packages/server/src/hub.ts:1-1]()
- [apps/harbor/packages/server/src/pg-store.ts:28-30]()
- [apps/harbor/packages/server/src/memory-store.ts:1-1]()
- [apps/harbor/packages/server/src/migrations.ts:20-20]()
- [apps/harbor/packages/server/src/merge.ts:1-1]()
- [apps/harbor/packages/server/src/http.ts:1-1]()

---

