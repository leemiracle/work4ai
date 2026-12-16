<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/TODO.md](docs/TODO.md)
- [main/mimi.c](main/mimi.c)

</details>



This page covers the high-level firmware architecture of MimiClaw: its FreeRTOS task model, module organization, message-bus-driven data flow, startup sequence, and flash partition layout. It is the entry point for understanding how the subsystems fit together before diving into individual components.

For detailed coverage of each area, see: [System Initialization](#3.1), [Message Bus Pattern](#3.2), [Dual-Core Task Distribution](#3.3), [Memory Architecture](#3.4), and [Component Structure](#3.5). For the AI agent subsystem specifically, see [AI Agent System](#5).

---

## Design Principles

MimiClaw runs on bare-metal FreeRTOS with no Linux kernel. The architecture is shaped by four core design decisions:

| Principle | Implementation | Rationale |
|-----------|---------------|-----------|
| **Message-bus-driven** | All inbound events enter `message_bus_push_inbound()` [main/bus/message_bus.c:45-65](); all outbound replies exit via `message_bus_push_outbound()` [main/bus/message_bus.c:67-87](). | Decouples I/O channels from processing logic; enables multiple communication channels (Telegram, Feishu, WebSocket, Serial CLI) to share a single agent loop. |
| **Dual-core split** | Core 0 runs all I/O tasks (`tg_poll`, `outbound`, `serial_cli`). Core 1 is dedicated to `agent_loop_task()` [main/agent/agent_loop.c:200-350](). | Prevents LLM HTTP round-trips (1-30s blocking) from stalling message ingestion; ensures network polls occur on schedule. |
| **PSRAM for large buffers** | Internal SRAM reserved for FreeRTOS task stacks. All large buffers (`MIMI_LLM_STREAM_BUF_SIZE`, `MIMI_CONTEXT_BUF_SIZE`) allocated via `MALLOC_CAP_SPIRAM`. | 8 MB PSRAM allows 32 KB LLM response buffers and 16 KB system prompts without exhausting the 512 KB internal SRAM. |
| **SPIFFS for AI state** | All AI data (`MEMORY.md`, session JSONL files, `SOUL.md`, `cron.json`) stored in 12 MB SPIFFS partition at `/spiffs` [main/mimi.c:43-63](). | Enables easy inspection/editing of AI memory; SPIFFS supports larger files and directory structures compared to NVS. |

**Sources:** [main/mimi.c:120-139](), [docs/ARCHITECTURE.md:167-185](), [main/mimi.c:43-63]()

---

## Component Architecture

All subsystems are initialized in `app_main()` [main/mimi.c:105-190](). The architecture is organized into layers, with a central message bus facilitating communication between I/O channels and the AI processing core.

**MimiClaw Component Architecture and Data Flow**

```mermaid
graph TB
    subgraph External["External APIs"]
        TG_API["Telegram API<br/>api.telegram.org"]
        FS_API["Feishu API<br/>open.feishu.cn"]
        LLM_API["LLM APIs<br/>Anthropic/OpenAI"]
        SEARCH_API["Search APIs<br/>Brave/Tavily"]
    end

    subgraph Core0["ESP32-S3 Core 0 — I/O Tasks"]
        TG_BOT["telegram_bot_task()<br/>telegram_bot.c:350-450<br/>Priority 5"]
        FS_BOT["feishu_ws_task()<br/>feishu_bot.c:607-663<br/>Priority 5"]
        WS_SRV["ws_server_start()<br/>ws_server.c:100-200<br/>Port 18789"]
        CLI["serial_cli_task()<br/>serial_cli.c:400-600<br/>Priority 3"]
        OUTBOUND["outbound_dispatch_task()<br/>mimi.c:66-103<br/>Priority 5"]
    end

    subgraph MessageBus["Message Bus Infrastructure"]
        INBOUND_Q["Inbound Queue<br/>message_bus_push_inbound()<br/>message_bus.c:45-65"]
        OUTBOUND_Q["Outbound Queue<br/>message_bus_push_outbound()<br/>message_bus.c:67-87"]
    end

    subgraph Core1["ESP32-S3 Core 1 — Agent Processing"]
        AGENT["agent_loop_task()<br/>agent_loop.c:200-350<br/>Priority 6"]
        CTX["context_build_system_prompt()<br/>context_builder.c:50-150"]
        LLM["llm_chat_tools()<br/>llm_proxy.c:200-400"]
        TOOLS["tool_registry_execute()<br/>tool_registry.c:100-200"]
    end

    subgraph ToolImpl["Tool Implementations"]
        T_SEARCH["tool_web_search_execute()<br/>tool_web_search.c:150-300"]
        T_GPIO["tool_gpio_write_execute()"]
        T_FILES["tool_read_file_execute()"]
        T_CRON["tool_cron_add_execute()"]
    end

    subgraph Autonomous["Autonomous Services"]
        CRON_SVC["cron_task_main()<br/>cron_service.c:200-350"]
        HEARTBEAT["heartbeat_timer_cb()<br/>heartbeat.c:100-200"]
    end

    subgraph Memory["Memory & Sessions"]
        MEM_STORE["memory_store_read()<br/>memory_store.c:50-150"]
        SESS_MGR["session_mgr_load()<br/>session_mgr.c:100-200"]
        SKILL_LDR["skill_loader_init()<br/>skill_loader.c:50-100"]
    end

    subgraph Storage["Persistent Storage"]
        SPIFFS["SPIFFS /spiffs/<br/>SOUL.md, USER.md<br/>MEMORY.md, YYYY-MM-DD.md<br/>sessions/tg_*.jsonl"]
        NVS["NVS Flash<br/>wifi_config, tg_config<br/>llm_config, proxy_config"]
    end

    TG_API <-->|"Long poll"| TG_BOT
    FS_API <-->|"WebSocket"| FS_BOT
    LLM_API <-->|"HTTPS POST"| LLM
    SEARCH_API <-->|"HTTPS GET"| T_SEARCH

    TG_BOT -->|"push"| INBOUND_Q
    FS_BOT -->|"push"| INBOUND_Q
    WS_SRV -->|"push"| INBOUND_Q
    CLI -->|"push"| INBOUND_Q
    CRON_SVC -->|"push"| INBOUND_Q
    HEARTBEAT -->|"push"| INBOUND_Q

    INBOUND_Q -->|"pop blocking"| AGENT

    AGENT --> CTX
    AGENT --> LLM
    AGENT --> TOOLS
    AGENT --> SESS_MGR
    AGENT -->|"push"| OUTBOUND_Q

    CTX --> MEM_STORE
    CTX --> SKILL_LDR

    TOOLS --> T_SEARCH
    TOOLS --> T_GPIO
    TOOLS --> T_FILES
    TOOLS --> T_CRON

    OUTBOUND_Q -->|"pop blocking"| OUTBOUND

    OUTBOUND --> TG_BOT
    OUTBOUND --> FS_BOT
    OUTBOUND --> WS_SRV

    MEM_STORE <--> SPIFFS
    SESS_MGR <--> SPIFFS
    SKILL_LDR <--> SPIFFS
    CRON_SVC <--> SPIFFS

    LLM --> PROXY["http_proxy_connect()<br/>http_proxy.c:50-150"]
```

**Sources:** [main/mimi.c:66-103](), [docs/ARCHITECTURE.md:9-63](), [main/mimi.c:125-139]()

---

## Directory Structure

The `main/` directory is organized into subdirectories by functional concern.

| Directory | Role | Key File |
|-----------|------|----------|
| `agent/` | ReAct loop and system prompt assembly | `agent_loop.c` |
| `bus/` | Inbound and outbound message queues | `message_bus.c` |
| `channels/` | External communication (Telegram, Feishu) | `telegram_bot.c` |
| `llm/` | LLM API proxy (Anthropic/OpenAI) | `llm_proxy.c` |
| `tools/` | Tool registration and execution | `tool_registry.c` |
| `memory/` | SPIFFS storage for sessions and memory | `memory_store.c` |
| `cron/` | Scheduled task management | `cron_service.c` |
| `heartbeat/` | Periodic autonomous checks | `heartbeat.c` |
| `wifi/` | WiFi station management | `wifi_manager.c` |
| `onboard/` | Captive portal for initial WiFi setup | `wifi_onboard.c` |

**Sources:** [docs/ARCHITECTURE.md:94-152](), [main/mimi.c:12-28]()

---

## Message Lifecycle

The `mimi_msg_t` structure [main/bus/message_bus.h:10-25]() is the universal currency of the system. It carries the `channel` name, `chat_id`, and a pointer to the message `content`.

**Message Processing Flow**

```mermaid
sequenceDiagram
    participant User
    participant Channel as "telegram_bot.c"
    participant Bus as "message_bus.c"
    participant Agent as "agent_loop.c"
    participant LLM as "llm_proxy.c"
    participant Dispatch as "mimi.c:outbound_dispatch"

    User->>Channel: Send Message
    Channel->>Bus: message_bus_push_inbound()
    Bus->>Agent: message_bus_pop_inbound()
    
    loop ReAct Iterations
        Agent->>LLM: llm_chat_tools()
        LLM-->>Agent: tool_use or final_text
        Note over Agent: Execute tools if needed
    end
    
    Agent->>Bus: message_bus_push_outbound()
    Bus->>Dispatch: message_bus_pop_outbound()
    Dispatch->>Channel: telegram_send_message()
    Channel->>User: Reply delivered
```

**Sources:** [docs/ARCHITECTURE.md:67-90](), [main/mimi.c:66-103](), [main/mimi.c:71-72]()

---

## Startup Sequence

The `app_main()` function orchestrates a phased startup:

1.  **Phase 1: Core Infrastructure**: Initialize NVS, the default event loop, and SPIFFS [main/mimi.c:121-123]().
2.  **Phase 2: Subsystem Initialization**: Initialize the message bus, memory store, skill loader, and session manager [main/mimi.c:126-129]().
3.  **Phase 3: Connectivity Setup**: Initialize WiFi and HTTP proxy services [main/mimi.c:130-131]().
4.  **Phase 4: Bot & Agent Init**: Initialize Telegram/Feishu bot handlers, LLM proxy, tool registry, and autonomous services (cron/heartbeat) [main/mimi.c:132-138]().
5.  **Phase 5: WiFi Connection**: Start WiFi manager and wait for connection or enter onboarding mode [main/mimi.c:144-164]().
6.  **Phase 6: Service Start**: Launch the `outbound_dispatch_task`, start the agent loop, and activate network-dependent bot services [main/mimi.c:172-185]().

For details, see [System Initialization](#3.1).

**Sources:** [main/mimi.c:105-190]()

---

## Memory and Storage

MimiClaw utilizes a tiered storage strategy:

*   **NVS (Non-Volatile Storage)**: Small key-value pairs for system configuration and WiFi credentials [main/mimi.c:32-41]().
*   **SPIFFS (12 MB)**: Large files for long-term memory (`MEMORY.md`), bot personality (`SOUL.md`), user profile (`USER.md`), and session history [main/mimi.c:43-63]().
*   **PSRAM (8 MB)**: Large heap allocations for HTTP response processing and context building [main/mimi.c:117-118]().

For details, see [Memory Architecture](#3.4) and [Storage and Memory](#6).

**Sources:** [main/mimi.c:32-63](), [docs/ARCHITECTURE.md:49-54]()

---

