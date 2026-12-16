<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [bridge/bridge.py](bridge/bridge.py)
- [bridge/reply.py](bridge/reply.py)
- [channel/channel_factory.py](channel/channel_factory.py)
- [channel/chat_channel.py](channel/chat_channel.py)
- [common/const.py](common/const.py)
- [config-template.json](config-template.json)
- [config.py](config.py)
- [docs/channels/index.mdx](docs/channels/index.mdx)
- [docs/ja/channels/index.mdx](docs/ja/channels/index.mdx)

</details>



CowAgent is designed as a modular, layered system that abstracts the complexities of multi-platform communication and diverse Large Language Model (LLM) interfaces. The architecture ensures that a single bot implementation can serve multiple channels (WeChat, Feishu, Web, etc.) while leveraging a unified plugin and event system.

### System Overview Diagram

The following diagram illustrates the flow of a message from a physical platform through the internal processing layers and back to the user.

**Message Flow and Layered Interaction**
```mermaid
graph TD
    subgraph "External Platforms"
        User["User/Client"]
    end

    subgraph "Channel Layer (Natural Language Space)"
        CF["channel_factory.py"]
        CM["ChannelManager (app.py)"]
        CC["ChatChannel (channel/chat_channel.py)"]
        WC["WeixinChannel"]
        FC["FeishuChannel"]
        WebC["WebChannel"]
    end

    subgraph "Bridge & Logic Layer"
        B["Bridge (bridge/bridge.py)"]
        PM["PluginManager (plugins/plugin_manager.py)"]
        Ctx["Context (bridge/context.py)"]
    end

    subgraph "Model Layer (Code Entity Space)"
        BF["BotFactory (models/bot_factory.py)"]
        Bot["Bot (Base Class)"]
        GPT["ChatGPTBot"]
        Claude["ClaudeAPIBot"]
        Agent["AgentBridge (bridge/agent_bridge.py)"]
    end

    User <--> WC
    User <--> FC
    User <--> WebC
    
    WC -- "1. _compose_context()" --> CC
    FC -- "1. _compose_context()" --> CC
    WebC -- "1. _compose_context()" --> CC

    CC -- "2. emit_event(ON_RECEIVE_MESSAGE)" --> PM
    PM -- "3. process" --> Ctx
    Ctx -- "4. fetch_reply_content()" --> B
    B -- "5. create_bot()" --> BF
    BF --> Bot
    Bot -- "6. API Call" --> GPT
    Bot -- "6. API Call" --> Claude
    B -- "7. get_agent_bridge()" --> Agent
    
    Bot -- "8. Reply (bridge/reply.py)" --> B
    B --> CC
    CC -- "9. _send_reply()" --> WC
    CC -- "9. _send_reply()" --> FC
    CC -- "9. _send_reply()" --> WebC
```
**Sources:** [app.py:43-56](), [channel/channel_factory.py:8-61](), [bridge/bridge.py:13-22](), [channel/chat_channel.py:25-41](), [bridge/bridge.py:150-151]()

---

### 1. Communication Channels
The **Channel Layer** is the entry and exit point for all messages. The `ChannelManager` manages the lifecycle of multiple concurrent channels, each running in its own daemon thread [app.py:43-56]().

- **ChannelFactory**: Maps configuration strings (e.g., `weixin`, `feishu`, `web`) to specific class implementations [channel/channel_factory.py:8-61]().
- **ChatChannel**: An abstract base class that implements common logic like message deduplication, session-based queuing, and the producer-consumer model via `self.consume()` for handling concurrency [channel/chat_channel.py:25-41]().

For details, see [Message Pipeline](#2.1).

### 2. The Bridge and Bot Factory
The `Bridge` acts as a singleton router that decouples the communication channels from specific LLM or media processing implementations [bridge/bridge.py:12-13]().

- **Bot Routing**: Based on the `model` or `bot_type` in `config.json`, the `Bridge` determines which specialized Bot class to instantiate (e.g., `DEEPSEEK`, `CLAUDEAPI`, `GEMINI`) [bridge/bridge.py:24-81]().
- **Multi-Modal Support**: The `Bridge` also routes requests for Voice-to-Text (STT), Text-to-Voice (TTS), and Translation services to their respective factories using `get_bot()` [bridge/bridge.py:134-145](). It can automatically pick providers based on available API keys [bridge/bridge.py:113-131]().

For details, see [Bridge and Bot Factory](#2.2).

### 3. Context and Reply Objects
To maintain a consistent interface across the entire codebase, CowAgent uses two primary data structures defined in the `bridge` module:

- **Context**: Wraps the incoming message content and session metadata. It tracks the `ContextType` (e.g., `TEXT`, `VOICE`, `IMAGE`) and maintains state through the pipeline [channel/chat_channel.py:44-50]().
- **Reply**: The standardized output from a Bot or Plugin, containing the content and a `ReplyType` (e.g., `TEXT`, `IMAGE`, `VOICE`, `ERROR`) [bridge/reply.py:6-31]().

For details, see [Context and Reply Objects](#2.4).

### 4. Plugin Event Bus
The system features a powerful **Plugin System** built on an event-driven architecture. The `PluginManager` intercepts the message flow at various stages, such as when a message is first received [channel/chat_channel.py:97-98]().

**Event Flow and Code Associations**
```mermaid
sequenceDiagram
    participant C as ChatChannel (channel/chat_channel.py)
    participant P as PluginManager (plugins/plugin_manager.py)
    participant B as Bridge (bridge/bridge.py)
    
    C->>P: emit_event(Event.ON_RECEIVE_MESSAGE)
    Note over P: Check filters / White-lists
    P-->>C: EventAction.CONTINUE
    
    C->>P: emit_event(Event.ON_HANDLE_CONTEXT)
    Note over P: Plugins handle logic
    P-->>C: EventAction.BREAK_PASS (Optional)
    
    rect rgb(240, 240, 240)
    Note right of C: If not intercepted by plugin
    C->>B: fetch_reply_content(query, context)
    end
    
    B->>P: emit_event(Event.ON_DECORATE_REPLY)
    P-->>C: Final Reply Object
```
**Sources:** [channel/chat_channel.py:97-98](), [bridge/bridge.py:150-151](), [app.py:83-92]()

For details, see [Plugin System](#2.3).

---

### Core Components Association Table

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Channel Entry** | `channel/channel_factory.py` | Instantiates specific channel drivers based on `channel_type` [channel/channel_factory.py:8-13](). |
| **Message Handling** | `ChatChannel.consume()` | A background thread loop that processes messages from the internal queue [channel/chat_channel.py:39-41](). |
| **Logic Routing** | `Bridge.fetch_reply_content()` | Routes a query and context to the configured chat bot [bridge/bridge.py:150-151](). |
| **Bot Creation** | `models/bot_factory.py` | Maps provider strings (e.g., `openai`, `gemini`) to Bot implementations [bridge/bridge.py:142](). |
| **Config Management** | `config.py` | Manages global settings, model selection, and provider keys [config.py:16-110](). |
| **System Startup** | `app.py` | Orchestrates the launch of multiple channels and the plugin manager [app.py:65-129](). |

**Sources:** [channel/channel_factory.py:8-13](), [channel/chat_channel.py:39-41](), [bridge/bridge.py:150-151](), [config.py:16-110](), [app.py:65-129]()

---

