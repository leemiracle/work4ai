<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 4 Communication Channels · fetched 2026-11-16 -->

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/mimi.c](main/mimi.c)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



## Overview

MimiClaw supports four primary communication channels for external interaction with the AI agent. All channels run as FreeRTOS tasks on Core 0 and share a common pattern: receive messages from external sources, normalize them into `mimi_msg_t` structures, push them to the inbound message bus, and dispatch responses from the outbound queue.

| Channel | Protocol | Endpoint | Task Function | Stack/Priority | Use Case |
|---------|----------|----------|---------------|----------------|----------|
| **Telegram Bot** | HTTPS Long Polling (30s) | api.telegram.org | `telegram_poll_task()` | 12KB / Pri 5 | Remote messaging |
| **Feishu Bot** | WebSocket + Webhook | open.feishu.cn | `feishu_ws_task()` | 12KB / Pri 5 | Enterprise messaging (China) |
| **WebSocket Gateway** | WebSocket | Port 18789 | HTTP server task | 8KB / Pri 5 | LAN clients (max 4) |
| **Serial CLI** | UART (115200 baud) | USB/UART port | `serial_cli_task()` | 4KB / Pri 3 | Configuration and debugging |

All network channels are initialized during the system startup sequence in `app_main` [main/mimi.c:132-141](). The Serial CLI is started early to allow configuration even without WiFi [main/mimi.c:141](). For detailed channel-specific documentation, see pages 4.1-4.4.

**Sources:** [main/mimi.c:132-141](), [main/mimi.c:66-103]()

## System Architecture

**Communication Channels and Message Routing**

```mermaid
graph TB
    subgraph External["External Interfaces"]
        TG_API["api.telegram.org<br/>Long polling 30s"]
        FS_API["open.feishu.cn<br/>WebSocket + REST"]
        WS_CLIENT["LAN WebSocket Clients<br/>Port 18789"]
        UART["Serial Terminal<br/>115200 baud"]
    end
    
    subgraph Core0["ESP32-S3 Core 0 - I/O Tasks"]
        TG_TASK["telegram_poll_task()<br/>channels/telegram/telegram_bot.c"]
        FS_TASK["feishu_ws_task()<br/>channels/feishu/feishu_bot.c"]
        WS_TASK["httpd server task<br/>gateway/ws_server.c"]
        CLI_TASK["serial_cli_task()<br/>cli/serial_cli.c"]
        DISPATCH["outbound_dispatch_task()<br/>main/mimi.c:66-103"]
    end
    
    subgraph Bus["Message Bus - main/bus/message_bus.c"]
        INBOUND["s_inbound_queue<br/>QueueHandle_t<br/>Depth: 16"]
        OUTBOUND["s_outbound_queue<br/>QueueHandle_t<br/>Depth: 16"]
    end
    
    subgraph Core1["ESP32-S3 Core 1 - Agent Processing"]
        AGENT["agent_loop_task()<br/>agent/agent_loop.c"]
    end
    
    TG_API <--> TG_TASK
    FS_API <--> FS_TASK
    WS_CLIENT <--> WS_TASK
    UART <--> CLI_TASK
    
    TG_TASK -->|"message_bus_push_inbound()"| INBOUND
    FS_TASK -->|"message_bus_push_inbound()"| INBOUND
    WS_TASK -->|"message_bus_push_inbound()"| INBOUND
    CLI_TASK -->|"message_bus_push_inbound()"| INBOUND
    
    INBOUND -->|"message_bus_pop_inbound()"| AGENT
    AGENT -->|"message_bus_push_outbound()"| OUTBOUND
    
    OUTBOUND -->|"message_bus_pop_outbound()"| DISPATCH
    DISPATCH -->|"telegram_send_message()"| TG_TASK
    DISPATCH -->|"feishu_send_message()"| FS_TASK
    DISPATCH -->|"ws_server_send()"| WS_TASK
```

All channels operate as independent FreeRTOS tasks pinned to Core 0. The message bus [main/bus/message_bus.c:11-23]() provides thread-safe FreeRTOS queues (`QueueHandle_t`) with a depth defined by `MIMI_BUS_QUEUE_LEN`. Queue operations use 1-second timeouts to prevent indefinite blocking during congestion [main/bus/message_bus.c:27-49]().

The `outbound_dispatch_task()` [main/mimi.c:66-103]() routes responses to the correct channel by matching the `msg.channel` field against predefined channel constants (`MIMI_CHAN_TELEGRAM`, `MIMI_CHAN_FEISHU`, `MIMI_CHAN_WEBSOCKET`, `MIMI_CHAN_SYSTEM`) [main/bus/message_bus.h:8-12]().

**Sources:** [main/mimi.c:66-103](), [main/bus/message_bus.c:11-59](), [main/bus/message_bus.h:8-12]()

## Message Structure and Protocol

**mimi_msg_t Structure**

All channels normalize inputs into the `mimi_msg_t` structure defined in [main/bus/message_bus.h:15-19]():

```c
typedef struct {
    char channel[16];       /* "telegram", "feishu", "websocket", "cli", "system" */
    char chat_id[96];       /* Telegram/Feishu chat_id, open_id, or WS client id */
    char *content;          /* Heap-allocated message text (caller must free) */
} mimi_msg_t;
```

| Field | Type | Size | Purpose | Example Values |
|-------|------|------|---------|----------------|
| `channel` | `char[16]` | 16 bytes | Channel constant | `MIMI_CHAN_TELEGRAM`, `MIMI_CHAN_FEISHU` |
| `chat_id` | `char[96]` | 96 bytes | Session identifier | Telegram: `"123456789"`, Feishu: `"ou_xxx"` |
| `content` | `char*` | Variable | Message text | Heap-allocated string |

**Message Normalization by Channel**

```mermaid
graph TB
    subgraph Inputs["Raw Input Formats"]
        TG_IN["Telegram Update<br/>chat.id + text"]
        FS_IN["Feishu Event<br/>open_id + content"]
        WS_IN["WebSocket frame<br/>Text payload"]
        CLI_IN["UART line<br/>Raw command"]
    end
    
    subgraph Parsers["Normalization Logic"]
        TG_PARSE["telegram_bot.c<br/>Extract chat.id → chat_id"]
        FS_PARSE["feishu_bot.c<br/>Extract open_id → chat_id"]
        WS_PARSE["ws_server.c<br/>Generate fd-based chat_id"]
        CLI_PARSE["serial_cli.c<br/>Fixed MIMI_CHAN_CLI"]
    end
    
    subgraph Output["Unified Message"]
        MSG["mimi_msg_t<br/>{channel, chat_id, *content}"]
    end
    
    TG_IN --> TG_PARSE
    FS_IN --> FS_PARSE
    WS_IN --> WS_PARSE
    CLI_IN --> CLI_PARSE
    
    TG_PARSE -->|"strcpy(MIMI_CHAN_TELEGRAM)"| MSG
    FS_PARSE -->|"strcpy(MIMI_CHAN_FEISHU)"| MSG
    WS_PARSE -->|"strcpy(MIMI_CHAN_WEBSOCKET)"| MSG
    CLI_PARSE -->|"strcpy(MIMI_CHAN_CLI)"| MSG
```

The `chat_id` field is critical as it is used as the key for session history files and context tracking within the agent loop.

**Sources:** [main/bus/message_bus.h:15-19](), [main/mimi.c:76-99]()

## Channel Implementations Summary

Each channel has dedicated documentation in pages 4.1-4.4. This section provides a quick reference.

### Telegram Bot ([Telegram Bot Interface](#4.1))
**Task:** `telegram_poll_task()` - 12KB stack, priority 5, Core 0  
**Protocol:** HTTPS long polling.  
**Key Functions:**
- `telegram_bot_init()`: Loads bot token and initializes internal structures [main/mimi.c:132]().
- `telegram_send_message(chat_id, content)`: Routes outbound text to Telegram API [main/mimi.c:77]().

### Feishu Bot ([Feishu Bot Interface](#4.2))
**Task:** `feishu_ws_task()` - 12KB stack, priority 5, Core 0  
**Protocol:** WebSocket long connection for events + REST API for sending.  
**Key Functions:**
- `feishu_bot_init()`: Initializes credentials and WebSocket client [main/mimi.c:133]().
- `feishu_send_message(chat_id, content)`: Sends messages via Feishu OpenAPI [main/mimi.c:84]().

### WebSocket Gateway ([WebSocket Gateway](#4.3))
**Task:** ESP-IDF `httpd` server task - priority 5, Core 0  
**Protocol:** WebSocket on Port 18789.  
**Key Functions:**
- `ws_server_start()`: Starts the gateway server [main/mimi.c:184]().
- `ws_server_send(chat_id, content)`: Sends data to a specific connected client [main/mimi.c:91]().

### Serial CLI ([Serial CLI](#4.4))
**Task:** `serial_cli_task()` - 4KB stack, priority 3, Core 0  
**Protocol:** UART at 115200 baud.  
**Key Functions:**
- `serial_cli_init()`: Initializes the console interface [main/mimi.c:141]().
- Provides commands for WiFi setup, NVS config, and manual tool execution.

**Sources:** [main/mimi.c:66-184](), [main/bus/message_bus.h:8-12]()

## Autonomous Message Injection

In addition to user-driven channels, the system can inject messages into the `s_inbound_queue` via autonomous services.

- **Cron Service**: The `cron_service` can inject messages into the bus based on scheduled intervals (`CRON_KIND_EVERY`) or specific timestamps (`CRON_KIND_AT`) [main/cron/cron_service.h:8-11](). It uses the `message` field from the `cron_job_t` struct as the content [main/cron/cron_service.h:21]().
- **Heartbeat Service**: Periodically triggers the agent to check for missed tasks or perform maintenance [main/mimi.c:137]().

**Sources:** [main/cron/cron_service.h:8-27](), [main/mimi.c:136-137]()

## Message Bus Protocol

The message bus [main/bus/message_bus.c]() implements a thread-safe producer-consumer pattern using FreeRTOS queues.

**Message Flow Sequence**

```mermaid
sequenceDiagram
    participant Chan as "Channel Task<br/>(Core 0)"
    participant InQ as "s_inbound_queue<br/>message_bus.c"
    participant Agent as "agent_loop_task<br/>(Core 1)"
    participant OutQ as "s_outbound_queue<br/>message_bus.c"
    participant Dispatch as "outbound_dispatch_task<br/>(Core 0)"
    
    Chan->>Chan: "Receive External Event"
    Chan->>InQ: "message_bus_push_inbound(&msg)"
    
    InQ->>Agent: "message_bus_pop_inbound(&msg)"
    Agent->>Agent: "Process AI Logic"
    Agent->>OutQ: "message_bus_push_outbound(&response)"
    
    OutQ->>Dispatch: "message_bus_pop_outbound(&msg)"
    Dispatch->>Chan: "Route to send function"
    Chan->>Chan: "Send External Response"
```

**Message Bus API**

Functions exported by [main/bus/message_bus.h]():

| Function | Signature | Behavior |
|----------|-----------|----------|
| `message_bus_push_inbound()` | `esp_err_t(const mimi_msg_t*)` | Pushes to agent queue; bus takes ownership of content [main/bus/message_bus.h:30](). |
| `message_bus_pop_inbound()` | `esp_err_t(mimi_msg_t*, uint32_t)` | Blocking pop for agent loop [main/bus/message_bus.h:36](). |
| `message_bus_push_outbound()` | `esp_err_t(const mimi_msg_t*)` | Pushes to dispatch queue [main/bus/message_bus.h:42](). |
| `message_bus_pop_outbound()` | `esp_err_t(mimi_msg_t*, uint32_t)` | Blocking pop for dispatcher [main/bus/message_bus.h:48](). |

**Sources:** [main/bus/message_bus.h:24-49](), [main/bus/message_bus.c:25-59]()

---

