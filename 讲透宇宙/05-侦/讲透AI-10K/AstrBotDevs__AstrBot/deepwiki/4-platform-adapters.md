<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 4 Platform Adapters · fetched 2026-11-19 -->

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/manager.py](astrbot/core/platform/manager.py)
- [astrbot/core/platform/platform.py](astrbot/core/platform/platform.py)
- [astrbot/core/star/filter/platform_adapter_type.py](astrbot/core/star/filter/platform_adapter_type.py)
- [dashboard/src/assets/images/platform_logos/matrix.svg](dashboard/src/assets/images/platform_logos/matrix.svg)
- [dashboard/src/assets/images/platform_logos/onebot.png](dashboard/src/assets/images/platform_logos/onebot.png)
- [dashboard/src/utils/platformUtils.js](dashboard/src/utils/platformUtils.js)
- [docs/zh/platform/matrix.md](docs/zh/platform/matrix.md)

</details>



Platform adapters serve as the integration layer between AstrBot and external messaging services such as QQ, Telegram, Discord, WeChat, Lark, and DingTalk [astrbot/core/star/filter/platform_adapter_type.py:9-29](). They translate platform-specific message payloads into AstrBot's unified `AstrBotMessage` and `AstrMessageEvent` abstractions, and convert outgoing `MessageChain` objects back into platform-native formats. 

This is a parent page providing a high-level overview of the platform adapter subsystem. For deep technical details, refer to the child pages linked throughout this document.

---

## Platform Adapter Architecture

All platform adapters inherit from the `Platform` abstract base class [astrbot/core/platform/platform.py:38-185](), which defines the adapter lifecycle, status management via `PlatformStatus` [astrbot/core/platform/platform.py:20-27](), error tracking via `PlatformError` [astrbot/core/platform/platform.py:30-36](), and metadata definition through `PlatformMetadata` [astrbot/core/platform/platform_metadata.py](). The `PlatformManager` [astrbot/core/platform/manager.py:22-38]() handles dynamic loading of adapter classes, task orchestration, and graceful termination [astrbot/core/platform/manager.py:51-87]().

For details on the base class design, registration decorators, and adapter lifecycle management, see [Platform Adapter Architecture](#4.1).

### Diagram: Platform Class Hierarchy and Code Entities
```mermaid
classDiagram
    class ["Platform"] {
        <<abstract>>
        +dict config
        +Queue _event_queue
        +str client_self_id
        +PlatformStatus _status
        +run()* Coroutine
        +terminate() Awaitable
        +meta()* PlatformMetadata
        +send_by_session(session, message_chain) Awaitable
        +commit_event(event)
        +create_event(message) AstrMessageEvent
    }

    class ["PlatformManager"] {
        +list[Platform] platform_insts
        +dict _platform_tasks
        +initialize() Awaitable
        +load_platform(platform_config) Awaitable
        +_start_platform_task(task_name, inst)
        +_terminate_inst_and_tasks(inst) Awaitable
    }

    class ["PlatformMetadata"] {
        +str name
        +str id
        +str adapter_display_name
        +bool support_streaming_message
        +bool support_proactive_message
    }

    class ["PlatformStatus"] {
        <<enumeration>>
        PENDING
        RUNNING
        ERROR
        STOPPED
    }

    ["PlatformManager"] --> ["Platform"] : "manages"
    ["Platform"] ..> ["PlatformMetadata"] : "returns"
    ["Platform"] ..> ["PlatformStatus"] : "uses"
```
Sources: [astrbot/core/platform/platform.py:20-132](), [astrbot/core/platform/manager.py:22-87]()

---

## Connection Modes and Webhook System

Platform adapters utilize various network connection strategies to ingest messages from external services, including WebSocket connections, long-polling, direct HTTP webhooks, and AstrBot's centralized unified webhook system. The `PlatformManager` initiates these connection loops as asynchronous tasks wrapped with error monitoring [astrbot/core/platform/manager.py:51-60]().

For details on WebSocket event streaming, webhook routers, long connection management, and unified webhook endpoints, see [Connection Modes and Webhook System](#4.2).

### Diagram: Natural Language Space to Code Entity Space - Adapter Connection and Event Dispatch Flow
```mermaid
graph TD
    subgraph "ExternalMessagingService"
        [UserPlatformClient] --> |"WebSocket / HTTP POST"| [WebhookRouter]
    end

    subgraph "AstrBotCodeEntitySpace"
        [WebhookRouter] --> |"Platform.webhook_callback()"| [WecomPlatformAdapter]
        [QQOfficialPlatformAdapter] --> |"ManagedBotWebSocket"| [ClientWebSocketResponse]
        [WecomPlatformAdapter] --> |"Platform.commit_event()"| [Queue]
        [QQOfficialPlatformAdapter] --> |"Platform.commit_event()"| [Queue]
        [Queue] == "asyncio.Queue" ==> [EventBus]
    end
```
Sources: [astrbot/core/platform/platform.py:147-185](), [astrbot/core/platform/manager.py:51-60](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:71-95]()

---

## Message Component Transformation

Adapters normalize heterogeneous message structures received from messaging services into a unified internal representation (`AstrBotMessage` and `MessageChain`), and conversely serialize outgoing message components into platform-specific payload formats.

For details on component parsing, schema mapping, and event construction across different protocols, see [Message Component Transformation](#4.3).

Sources: [astrbot/api/platform.py:22](), [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:198-202]()

---

## Platform-Specific Implementations

AstrBot provides built-in adapters for major messaging ecosystems, categorized by platform types such as QQ (`aiocqhttp`, `qq_official`, `qq_official_webhook`), Telegram, Discord, WeChat (`wecom`, `wecom_ai_bot`, `weixin_official_account`, `weixin_oc`), Lark, DingTalk, Slack, Misskey, Satori, KOOK, LINE, Mattermost, and Matrix [astrbot/core/star/filter/platform_adapter_type.py:9-29](). These are exposed via the `PlatformAdapterType` enum and mapped in `ADAPTER_NAME_2_TYPE` [astrbot/core/star/filter/platform_adapter_type.py:33-54](), with metadata and UI icons managed via `dashboard/src/utils/platformUtils.js` [dashboard/src/utils/platformUtils.js:10-76]().

For specific configuration parameters, SDK dependencies, and implementation quirks for each platform, see [Platform-Specific Implementations](#4.4).

Sources: [astrbot/core/star/filter/platform_adapter_type.py:9-54](), [dashboard/src/utils/platformUtils.js:10-76]()

---

## Media Handling and File Service

Platform adapters handle binary media assets (images, audio records, video files, and documents) by downloading them from platform servers, performing necessary format conversions (such as AMR/Opus audio transcoding), and uploading media payloads via platform-specific file APIs or AstrBot's internal file token service.

For details on file resolution, caching, and media upload routines, see [Media Handling and File Service](#4.5).

Sources: [astrbot/core/platform/sources/wecom/wecom_event.py:118-133](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:35]()

---

## Web Chat Platform Adapter

The built-in `WebChatAdapter` [astrbot/core/platform/manager.py:100]() provides a native browser-based chat interface integrated directly with the AstrBot dashboard backend, bypassing external IM gateways for local debugging and management.

For details on the `WebChatAdapter` implementation and its frontend dashboard integration, see [Web Chat Platform Adapter](#4.6).

Sources: [astrbot/core/platform/manager.py:99-102](), [dashboard/src/utils/platformUtils.js:10-120]()

---

