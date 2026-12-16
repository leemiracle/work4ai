<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 10 Channels and Messaging · fetched 2026-11-19 -->

# Channels and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/migrations/versions/9f6c2a8d1b43_add_channel_lookup_indexes.py](backend/open_webui/migrations/versions/9f6c2a8d1b43_add_channel_lookup_indexes.py)
- [backend/open_webui/models/channels.py](backend/open_webui/models/channels.py)
- [backend/open_webui/models/messages.py](backend/open_webui/models/messages.py)
- [backend/open_webui/routers/channels.py](backend/open_webui/routers/channels.py)
- [src/lib/apis/channels/index.ts](src/lib/apis/channels/index.ts)
- [src/lib/components/channel/Channel.svelte](src/lib/components/channel/Channel.svelte)
- [src/lib/components/channel/MessageInput.svelte](src/lib/components/channel/MessageInput.svelte)
- [src/lib/components/channel/Messages.svelte](src/lib/components/channel/Messages.svelte)
- [src/lib/components/channel/Messages/Message.svelte](src/lib/components/channel/Messages/Message.svelte)
- [src/lib/components/channel/PinnedMessagesModal.svelte](src/lib/components/channel/PinnedMessagesModal.svelte)
- [src/lib/components/channel/Thread.svelte](src/lib/components/channel/Thread.svelte)

</details>



## Purpose and Scope

Channels provide a collaborative messaging and communication surface in Open WebUI, allowing users to interact via group channels, direct messages, and integrated AI apps. This parent page maps the frontend components, API clients, persistence models, and real-time event loops at a high level. Detailed technical specifications are covered by the child pages below: [src/lib/components/channel/Channel.svelte:19-23]() [backend/open_webui/models/channels.py:41-132]()

- [Channel Architecture](#10.1) — Channel data model, types (`group`, `dm`), access control, and API endpoints (`backend/open_webui/routers/channels.py:76-76]`).
- [Message Management](#10.2) — Posting, editing, reactions, threads, and pinned messages (`src/lib/components/channel/Messages.svelte:150-218]`, `backend/open_webui/models/messages.py:38-60]`).
- [Real-time Channel Events](#10.3) — Typing indicators, read receipts, mentions, and presence (`src/lib/components/channel/Channel.svelte:121-141]`, `src/lib/components/channel/Thread.svelte:145-171]`).
- [Apps and Channel Integrations](#10.4) — App registry (`utils/apps.py`, `routers/apps.py`), app channel replies, embeds, and admin app configuration (`src/lib/components/channel/Messages.svelte:52-64]`).

Sources: [src/lib/components/channel/Channel.svelte:19-23]() [backend/open_webui/models/channels.py:41-132]() [backend/open_webui/routers/channels.py:76-76]() [src/lib/components/channel/Messages.svelte:150-218]() [backend/open_webui/models/messages.py:38-60]() [src/lib/components/channel/Thread.svelte:145-171]() [src/lib/components/channel/Messages.svelte:52-64]()

## System Architecture

The channel view is orchestrated by `Channel.svelte`, which loads channel metadata and message lists, composing `Messages.svelte`, `MessageInput.svelte`, and `Thread.svelte`. The frontend API client in `src/lib/apis/channels/index.ts` communicates directly with the FastAPI router (`backend/open_webui/routers/channels.py`), while records are persisted using SQLAlchemy models (`backend/open_webui/models/channels.py` and `backend/open_webui/models/messages.py`). [src/lib/components/channel/Channel.svelte:19-23]() [src/lib/components/channel/Channel.svelte:164-199]() [src/lib/apis/channels/index.ts:15-44]() [backend/open_webui/routers/channels.py:76-76]() [backend/open_webui/models/channels.py:41-67]() [backend/open_webui/models/messages.py:38-60]()

### Diagram: Channel UI and Backend Entities

```mermaid
graph LR
    ChannelView["Channel.svelte"]
    MessageList["Messages.svelte"]
    Composer["MessageInput.svelte"]
    ThreadView["Thread.svelte"]
    Client["src/lib/apis/channels/index.ts"]
    Router["backend/open_webui/routers/channels.py"]
    ChannelModel["backend/open_webui/models/channels.py:Channel"]
    MessageModel["backend/open_webui/models/messages.py:Message"]

    ChannelView --> MessageList
    ChannelView --> Composer
    ChannelView --> ThreadView
    ChannelView --> Client
    ThreadView --> Client
    Client --> Router
    Router --> ChannelModel
    Router --> MessageModel
```

Sources: [src/lib/components/channel/Channel.svelte:19-23]() [src/lib/components/channel/Channel.svelte:164-199]() [src/lib/components/channel/Thread.svelte:7-11]() [src/lib/apis/channels/index.ts:15-44]() [backend/open_webui/routers/channels.py:76-76]() [backend/open_webui/models/channels.py:41-67]() [backend/open_webui/models/messages.py:38-60]()

## Channel and Message Concepts

The backend persistence layer defines core structures for channel management and messaging. `Channel` stores global properties such as name, description, type (`group` or `dm`), and timestamps, while `ChannelMember` tracks user participation, mute status, pin flags, and read state (`backend/open_webui/models/channels.py:98-132]`). Access control is managed via `AccessGrantModel` embedded in channels (`backend/open_webui/models/channels.py:84-84]`). Messages (`Message`) link directly to channels and support threading (`parent_id`), replies (`reply_to_id`), reactions (`MessageReaction`), and embedded app outputs (`backend/open_webui/models/messages.py:19-60]`).

### Diagram: Channel Messaging Entities

```mermaid
graph TD
    Channel["backend/open_webui/models/channels.py:Channel"]
    Grants["AccessGrantModel"]
    Membership["backend/open_webui/models/channels.py:ChannelMember"]
    Message["backend/open_webui/models/messages.py:Message"]
    Reaction["backend/open_webui/models/messages.py:MessageReaction"]
    Reply["reply_to_id"]
    Thread["parent_id"]
    App["app_id"]

    Channel --> Grants
    Channel --> Membership
    Channel --> Message
    Message --> Reaction
    Message --> Reply
    Message --> Thread
    Message --> App
```

Sources: [backend/open_webui/models/channels.py:41-95]() [backend/open_webui/models/channels.py:98-132]() [backend/open_webui/models/messages.py:19-26]() [backend/open_webui/models/messages.py:38-60]()

## Frontend and API Flow

Frontend communication is handled by helper functions in `src/lib/apis/channels/index.ts`, supporting operations like `createNewChannel`, `getChannels`, `getChannelById`, and `sendMessage` [src/lib/apis/channels/index.ts:15-44]() [src/lib/apis/channels/index.ts:47-106](). `Channel.svelte` coordinates data initialization and synchronizes unread states [src/lib/components/channel/Channel.svelte:164-199](), while `MessageInput.svelte` handles rich text, variable interpolation, mentions, and file attachments [src/lib/components/channel/MessageInput.svelte:112-167](). Messages are rendered and managed via `Messages.svelte` and `Message.svelte`, which support inline editing, deletion, pinning, and reactions [src/lib/components/channel/Messages.svelte:150-218]().

Sources: [src/lib/apis/channels/index.ts:15-44]() [src/lib/apis/channels/index.ts:47-106]() [src/lib/components/channel/Channel.svelte:164-199]() [src/lib/components/channel/MessageInput.svelte:112-167]() [src/lib/components/channel/Messages.svelte:150-218]()

## Real-time Events and Integrations

Real-time updates rely on Socket.IO event namespaces. `Channel.svelte` and `Thread.svelte` bind listeners to `events:channel` to handle live message broadcasts, updates, deletions, and typing notifications [src/lib/components/channel/Channel.svelte:201-253]() [src/lib/components/channel/Thread.svelte:90-173](). Additionally, `Messages.svelte` listens for app-specific responses through the `events:app` channel event stream [src/lib/components/channel/Messages.svelte:52-64]().

### Diagram: Message and Event Path

```mermaid
sequenceDiagram
    participant User as "User"
    participant Input as "MessageInput.svelte"
    participant Channel as "Channel.svelte"
    participant API as "src/lib/apis/channels/index.ts"
    participant Router as "backend/open_webui/routers/channels.py"
    participant Model as "backend/open_webui/models/messages.py:Message"
    participant Socket as "Socket.IO events:channel"

    User->>Input: "Compose message"
    Input->>Channel: "Submit callback"
    Channel->>API: "sendMessage"
    API->>Router: "Channel API request"
    Router->>Model: "Persist message"
    Channel->>Socket: "Emit channel event"
```

Sources: [src/lib/components/channel/MessageInput.svelte:63-75]() [src/lib/components/channel/Channel.svelte:19-23]() [src/lib/components/channel/Thread.svelte:172-198]() [src/lib/components/channel/Thread.svelte:200-210]() [backend/open_webui/routers/channels.py:76-76]() [backend/open_webui/models/messages.py:38-60]()

## Child Pages

- [Channel Architecture](#10.1) — Channel data model, types, access control, and API endpoints.
- [Message Management](#10.2) — Posting, editing, reactions, threads, and pinned messages.
- [Real-time Channel Events](#10.3) — Typing indicators, read receipts, mentions, and presence.
- [Apps and Channel Integrations](#10.4) — App registry (`utils/apps.py`, `routers/apps.py`), app channel replies, embeds, and admin app configuration.

Sources: [backend/open_webui/models/channels.py:41-132]() [backend/open_webui/models/messages.py:19-60]() [src/lib/components/channel/Thread.svelte:93-169]() [src/lib/components/channel/Messages.svelte:52-64]() [backend/open_webui/routers/channels.py:54-61]()

---

