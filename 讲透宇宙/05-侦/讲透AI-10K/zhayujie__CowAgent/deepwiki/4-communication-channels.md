<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 4 Communication Channels · fetched 2026-11-19 -->

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [channel/terminal/terminal_channel.py](channel/terminal/terminal_channel.py)
- [common/package_manager.py](common/package_manager.py)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)
- [plugins/banwords/__init__.py](plugins/banwords/__init__.py)
- [plugins/dungeon/__init__.py](plugins/dungeon/__init__.py)
- [plugins/finish/__init__.py](plugins/finish/__init__.py)
- [plugins/godcmd/__init__.py](plugins/godcmd/__init__.py)
- [plugins/hello/__init__.py](plugins/hello/__init__.py)
- [plugins/role/__init__.py](plugins/role/__init__.py)
- [plugins/source.json](plugins/source.json)

</details>



The CowAgent architecture is designed to be multi-channel, allowing the same Agent or Bot logic to interact with users across various platforms simultaneously. This is achieved through a decoupled architecture where specific platform logic is encapsulated in "Channels," while core processing remains platform-agnostic.

## Multi-Channel Architecture

The system manages multiple communication pathways through a centralized `ChannelManager`. This manager handles the lifecycle of various channel instances, ensuring they run concurrently in independent daemon threads.

### Channel Lifecycle and Management
The `ChannelManager` is responsible for initializing, starting, and stopping channels based on the configuration.
- **Concurrent Execution**: Each channel's `startup()` method is executed in its own daemon thread via the `_run_channel` wrapper [app.py:125-128,130-132]().
- **Primary Channel**: The first non-web channel initialized is designated as the `_primary_channel` for backward compatibility with single-channel plugins [app.py:72-78]().
- **Thread Safety**: Access to the channel registry (`self._channels`) is protected by a `threading.Lock` [app.py:54,70]().
- **Graceful Shutdown**: The `stop()` method attempts to call a channel's specific `stop()` implementation before joining its thread with a 5-second timeout [app.py:137-168]().

### Channel Factory
The `channel_factory` serves as the registry and instantiation point for all supported platforms. It maps `channel_type` strings from the configuration to their respective class implementations.

| Channel Type String | Implementation Class | Platform |
| :--- | :--- | :--- |
| `web` | `WebChannel` | Browser-based Console |
| `terminal` | `TerminalChannel` | Local Command Line |
| `wechatmp` | `WechatMPChannel` (Passive) | WeChat Official Account (Passive Reply) |
| `wechatmp_service` | `WechatMPChannel` (Active) | WeChat Official Account (Active Reply) |
| `wechatcom_app` | `WechatComAppChannel` | WeCom (Enterprise WeChat) |
| `feishu` | `FeiShuChanel` | Feishu (Lark) |
| `dingtalk` | `DingTalkChanel` | DingTalk |
| `wecom_bot` | `WecomBotChannel` | WeCom Bot |
| `weixin` / `wx` | `WeixinChannel` | New Personal WeChat API |
| `telegram` | `TelegramChannel` | Telegram |
| `slack` | `SlackChannel` | Slack |
| `discord` | `DiscordChannel` | Discord |

**Sources:** [app.py:43-136](), [channel/channel_factory.py:8-61]()

## Channel Logic Flow

The following diagrams illustrate how the `ChannelManager` and `ChannelFactory` bridge the gap between configuration and runtime execution.

### Channel Initialization Mapping
```mermaid
graph LR
    subgraph "Configuration Space"
        Config["config.json: channel_type"]
    end

    subgraph "Factory Space"
        CF["channel_factory.py:create_channel()"]
    end

    subgraph "Entity Space"
        Terminal["TerminalChannel"]
        Web["WebChannel"]
        Feishu["FeiShuChanel"]
        WechatMP["WechatMPChannel"]
    end

    Config -->|string| CF
    CF -->|"terminal"| Terminal
    CF -->|"web"| Web
    CF -->|"feishu"| Feishu
    CF -->|"wechatmp"| WechatMP
```
**Sources:** [channel/channel_factory.py:15-56]()

### System Interaction Diagram
```mermaid
graph TD
    subgraph "Natural Language Space (User/Config)"
        ConfigInput["config.json (channel_type: 'web, feishu')"]
        UserMsg["User Message (Text/Voice)"]
    end

    subgraph "Code Entity Space (System Architecture)"
        CM["ChannelManager (app.py)"]
        CF["channel_factory.py:create_channel()"]
        CC["ChatChannel (channel/chat_channel.py)"]
        
        subgraph "Threaded Implementations"
            Web["WebChannel (channel/web/web_channel.py)"]
            Feishu["FeiShuChanel (channel/feishu/feishu_channel.py)"]
        end
        
        Bridge["Bridge (bridge/bridge.py)"]
    end

    ConfigInput -->|_parse_channel_type| CM
    CM -->|create_channel| CF
    CF -->|instantiate| Web
    CF -->|instantiate| Feishu
    UserMsg -->|receive| CC
    CC -->|_compose_context| Bridge
```
**Sources:** [app.py:28-40](), [app.py:65-129](), [channel/channel_factory.py:8-61](), [channel/chat_channel.py:25-41]()

## Core Implementation: ChatChannel

Most interactive channels inherit from `ChatChannel`, which provides a standardized producer-consumer model for handling messages. This ensures that slow LLM responses do not block the reception of new messages from the platform.

- **Message Queuing**: Each channel instance maintains its own `sessions` and `futures` to manage asynchronous message processing [channel/chat_channel.py:36-37]().
- **Context Composition**: The `_compose_context` method transforms platform-specific raw data into a unified `Context` object. It handles group whitelists (`group_name_white_list`), keyword triggers (`group_chat_keyword`), and prefix stripping [channel/chat_channel.py:44-148]().
- **Daemon Consumer**: A background thread runs the `consume` loop to process queued tasks [channel/chat_channel.py:39-41]().
- **Multi-Channel Concurrency**: Instance-level locks and session queues prevent messages from one channel (e.g., Feishu) from being incorrectly consumed by another channel's thread (e.g., Web) [channel/chat_channel.py:31-38]().

**Sources:** [channel/chat_channel.py:25-41](), [channel/chat_channel.py:44-148]()

## Capability Matrix

The system supports various message types across different channels. The following table summarizes high-level capabilities.

| Channel | Text | Image | File | Voice | Group Chat |
| :--- | :---: | :---: | :---: | :---: | :---: |
| WeChat | ✅ | ✅ | ✅ | ✅ | ✅ |
| Web Console | ✅ | ✅ | ✅ | ✅ | - |
| Feishu | ✅ | ✅ | ✅ | ✅ | ✅ |
| DingTalk | ✅ | ✅ | ✅ | ✅ | ✅ |
| Telegram | ✅ | ✅ | ✅ | ✅ | ✅ |

**Sources:** [docs/channels/index.mdx:12-25]()

## Available Channels

CowAgent supports a wide array of integrations, categorized by their underlying protocols and platforms.

### [Web Console Channel](#4.1)
The `WebChannel` provides a built-in web-based chat interface. It utilizes a `web.py` HTTP server to serve a frontend SPA and handles real-time communication via Server-Sent Events (SSE). It supports file uploads, configuration management, and session history. For details, see [Web Console Channel](#4.1).

### [WeChat Channels](#4.2)
CowAgent offers extensive support for the WeChat ecosystem, including personal accounts, official accounts, and enterprise variants.
- **Personal WeChat**: Integration via `itchat`, `wechaty`, or the newer `weixin` API.
- **Official Accounts**: Supports both passive reply (handling the 5-second timeout) and active reply modes.
- **WeCom**: Support for both Enterprise Applications and Internal Bots.
For details, see [WeChat Channels](#4.2).

### [Enterprise and Other Channels](#4.3)
Integration for professional collaboration tools and debugging interfaces.
- **Feishu (Lark)**: Supports both Webhook and WebSocket (Long Connection) modes.
- **DingTalk**: Implementation using the DingTalk Stream SDK.
- **Terminal**: A local debugging channel that reuses the web channel's event mechanism to render reasoning, tool calls, and streaming text in the console [channel/terminal/terminal_channel.py:39-44]().
For details, see [Enterprise and Other Channels](#4.3).

**Sources:** [channel/channel_factory.py:15-56](), [channel/terminal/terminal_channel.py:39-171]()

---

