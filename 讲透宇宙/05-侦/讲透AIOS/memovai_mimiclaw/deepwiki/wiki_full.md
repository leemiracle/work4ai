# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [assets/banner.png](assets/banner.png)
- [assets/esp32s3-usb-port.jpg](assets/esp32s3-usb-port.jpg)
- [assets/mimiclaw.png](assets/mimiclaw.png)
- [docs/im-integration/FEISHU_SETUP.md](docs/im-integration/FEISHU_SETUP.md)
- [docs/im-integration/README.md](docs/im-integration/README.md)
- [docs/tool-setup/README.md](docs/tool-setup/README.md)

</details>



This document provides an introduction to MimiClaw, an embedded AI assistant system that runs entirely on $5 ESP32-S3 microcontroller hardware. It covers the system's purpose, high-level architecture, key design principles, and major components.

For hardware specifications and setup procedures, see [Hardware Requirements](#1.2). For build and deployment instructions, see [Getting Started](#2). For architectural details, see [Architecture](#3).

---

## What is MimiClaw?

MimiClaw turns a tiny ESP32-S3 board into a personal AI assistant—no Linux, no Node.js, just pure C on FreeRTOS. The system implements an autonomous agent architecture with persistent memory, multi-channel communication (Telegram, Feishu, WebSocket), and tool-calling capabilities.

**System Specifications:**
- **Hardware**: ESP32-S3 dual-core Xtensa LX7 @ 240MHz, 16MB Flash, 8MB PSRAM [README.md:40-41]()
- **Runtime**: FreeRTOS via ESP-IDF v5.5+, pure C implementation [README.md:18-24]()
- **Storage**: 12MB SPIFFS partition for memory/sessions, NVS for configuration [README.md:118-120](), [README_CN.md:256-260]()
- **Communication**: Telegram Bot API (long polling), Feishu Bot API (Webhook/WebSocket), WebSocket server (port 18789), Serial CLI (UART) [README.md:34-43](), [docs/im-integration/FEISHU_SETUP.md:22-28]()
- **AI Providers**: Anthropic Claude (default), OpenAI GPT (runtime switchable) [README.md:34-43]()
- **Tool System**: Registered tools including `web_search`, `cron_add`, file operations, and GPIO control [README.md:169-194]()
- **Autonomous Services**: `cron_service` (60s interval) and `heartbeat_service` (30min interval) [README.md:191-192]()
- **Networking**: WiFi STA mode with HTTP/SOCKS5 proxy support and captive portal onboarding [README_CN.md:162-176](), [docs/tool-setup/README.md:7-8]()

Sources: [README.md:1-43](), [README_CN.md:1-210](), [docs/im-integration/FEISHU_SETUP.md:22-28]()

---

## High-Level System Architecture

MimiClaw follows a modular architecture where I/O operations are handled on **Core 0** and heavy AI processing is isolated on **Core 1**.

**Diagram: System Architecture - Component Mapping**

```mermaid
graph TB
    subgraph External["External APIs"]
        TelegramAPI["Telegram Bot API<br/>api.telegram.org"]
        FeishuAPI["Feishu API<br/>open.feishu.cn"]
        AnthropicAPI["Anthropic API<br/>api.anthropic.com"]
        OpenAIAPI["OpenAI API<br/>api.openai.com"]
        TavilyAPI["Tavily Search<br/>api.tavily.com"]
    end
    
    subgraph ESP32["ESP32-S3 Device"]
        subgraph Core0["Core 0 - I/O Tasks"]
            WiFiMgr["wifi_manager<br/>wifi_manager.c"]
            TGBot["telegram_bot<br/>telegram_poll_task"]
            FSBot["feishu_bot<br/>feishu_webhook_task"]
            OutboundTask["outbound_dispatch_task"]
        end
        
        subgraph Core1["Core 1 - AI Processing"]
            AgentTask["agent_loop_task"]
            ContextBuilder["context_build_system_prompt"]
            LLMProxy["llm_chat_tools"]
        end
        
        subgraph MessageBus["Message Bus"]
            InboundQ["g_inbound_queue"]
            OutboundQ["g_outbound_queue"]
        end
        
        subgraph Tools["Tool Registry"]
            ToolRegistry["tool_registry_execute"]
            WebSearch["tool_web_search"]
            CronTools["tool_cron_add"]
        end
        
        subgraph Storage["Storage Layer"]
            SPIFFS["SPIFFS Filesystem<br/>/spiffs/"]
            NVS["NVS Flash<br/>Config Namespaces"]
        end
        
        SerialCLI["serial_cli<br/>UART/COM Port"]
    end
    
    TelegramAPI <--> TGBot
    TGBot -->|"message_bus_push_inbound"| InboundQ
    FSBot -->|"message_bus_push_inbound"| InboundQ
    
    InboundQ -->|"message_bus_pop_inbound"| AgentTask
    
    AgentTask --> ContextBuilder
    ContextBuilder --> SPIFFS
    
    AgentTask --> LLMProxy
    LLMProxy <--> AnthropicAPI
    
    AgentTask --> ToolRegistry
    ToolRegistry --> WebSearch
    WebSearch <--> TavilyAPI
    
    AgentTask -->|"message_bus_push_outbound"| OutboundQ
    OutboundQ -->|"message_bus_pop_outbound"| OutboundTask
    OutboundTask --> TGBot
```

**Key Code Entities:**
The system uses a two-tier configuration: build-time constants in `mimi_secrets.h` [README.md:121-136]() are overridden by runtime values in NVS flash, settable via the Serial CLI [README.md:162-180](). The agent loop manages the ReAct cycle, assembling context from SPIFFS files like `SOUL.md` and `MEMORY.md` [README_CN.md:256-265]().

Sources: [README.md:30-35](), [README_CN.md:118-125](), [docs/im-integration/FEISHU_SETUP.md:152-191]()

---

## Message Processing Pipeline

MimiClaw follows a sequence where messages are ingested from various channels, processed by the agent, and dispatched back to the user.

**Diagram: Message Flow - Function Call Flow**

```mermaid
sequenceDiagram
    participant User
    participant Channel as "telegram_poll_task /<br/>feishu_webhook_task"
    participant Bus as "message_bus<br/>g_inbound_queue"
    participant Agent as "agent_loop_task<br/>(Core 1)"
    participant LLM as "llm_chat_tools"
    participant Tools as "tool_registry_execute"
    participant Outbound as "outbound_dispatch_task"
    
    User->>Channel: Send Message
    Channel->>Bus: message_bus_push_inbound()
    Bus->>Agent: message_bus_pop_inbound()
    
    loop ReAct Loop
        Agent->>LLM: llm_chat_tools()
        LLM-->>Agent: tool_call or final_text
        alt is tool_call
            Agent->>Tools: tool_registry_execute()
            Tools-->>Agent: tool_result
        end
    end
    
    Agent->>Bus: message_bus_push_outbound()
    Bus->>Outbound: message_bus_pop_outbound()
    Outbound->>Channel: telegram_send_message()
    Channel->>User: Deliver Reply
```

Channels push messages to the inbound queue. The agent processes these using a ReAct loop, invoking tools as needed [README.md:30-35](). Final responses are routed to the correct channel-specific sender [docs/im-integration/FEISHU_SETUP.md:22-28]().

Sources: [README.md:30-35](), [docs/im-integration/FEISHU_SETUP.md:22-28]()

---

## Core System Components

### Communication Channels
MimiClaw supports multiple interfaces for user interaction:
- **Telegram Bot**: Long polling implementation for reliable messaging [README.md:20-25]().
- **Feishu Bot**: Supports both Webhooks and WebSocket long connections [docs/im-integration/FEISHU_SETUP.md:22-28]().
- **WebSocket Gateway**: Local LAN access on port 18789 [README_CN.md:34-35]().
- **Serial CLI**: Direct hardware access via UART for configuration and debugging [README.md:162-180]().

For details, see [System Capabilities](#1.1).

### AI Agent & Tools
The agent implements the ReAct pattern, allowing the LLM to use tools:
- **LLM Proxy**: Abstraction for Anthropic and OpenAI APIs [README.md:34-43]().
- **Tool Registry**: Dispatcher for tools like `web_search`, `read_file`, and `cron_add` [README.md:169-194]().
- **Skills System**: Loads dynamic behavior instructions from `/spiffs/skills/` [README_CN.md:256-265]().

### Autonomous Services
- **Cron Service**: Executes scheduled tasks defined in `cron.json` [README.md:192]().
- **Heartbeat Service**: Periodically checks `HEARTBEAT.md` for unchecked tasks and triggers the agent proactively [README.md:191]().

### Storage & Network
- **SPIFFS**: Persistent storage for personality (`SOUL.md`), user profile (`USER.md`), and memory (`MEMORY.md`) [README_CN.md:256-265]().
- **WiFi Manager**: Handles connectivity, auto-reconnect, and captive portal onboarding [docs/tool-setup/README.md:7-8]().
- **HTTP Proxy**: Essential support for HTTP/SOCKS5 proxies to bypass network restrictions [README_CN.md:162-176]().

For details, see [Hardware Requirements](#1.2).

---

## Getting Started

To deploy MimiClaw:
1. **Hardware**: Use an ESP32-S3 board with 16MB Flash/8MB PSRAM [README.md:40]().
2. **Secrets**: Configure `main/mimi_secrets.h` with your WiFi and API keys [README.md:121-136]().
3. **Build & Flash**: Use `idf.py build flash monitor`. Note that the **USB** port (JTAG) is for flashing, while the **COM** port (UART) is for the CLI [README.md:150-161]().

For the full guide, see [Getting Started](#2).

---

# Page: System Capabilities

# System Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/banner.png](assets/banner.png)
- [assets/esp32s3-usb-port.jpg](assets/esp32s3-usb-port.jpg)
- [assets/mimiclaw.png](assets/mimiclaw.png)
- [docs/tool-setup/README.md](docs/tool-setup/README.md)

</details>



This page catalogs the functional capabilities of MimiClaw: communication channels, LLM providers, available tools, autonomous behaviors, memory systems, and hardware interfaces. MimiClaw turns a $5 ESP32-S3 board into a persistent AI assistant using pure C and local flash storage.

## Overview of Capabilities

MimiClaw operates as a multi-channel AI assistant with the following core capabilities:

| Capability Category | Description |
|---------------------|-------------|
| **Communication Channels** | 4 independent channels: Telegram, Feishu, WebSocket, Serial CLI |
| **LLM Providers** | Anthropic (Claude) and OpenAI (GPT), runtime-switchable |
| **Tool System** | 12+ tools for web search, file operations, GPIO, scheduling, time |
| **Autonomous Behaviors** | Cron scheduler (60s intervals) + Heartbeat service (30min intervals) |
| **Memory & Context** | Persistent SPIFFS storage, session history, long-term memory |
| **Hardware Control** | Direct ESP32-S3 GPIO access, configurable pin policies |

Sources: [README.md:18-34](), [main/tools/tool_registry.c:55-200]()

---

## Communication Channels

MimiClaw provides four independent communication channels, all feeding into a central message bus pattern. Each channel operates on Core 0, with priority 5 tasks handling network I/O.

### System Channel Data Flow
The following diagram bridges the Natural Language space (Users/Bots) to the Code Entity space (Tasks/Queues).

```mermaid
graph TB
    subgraph "External Clients"
        TG_User["Telegram Users"]
        FS_User["Feishu Enterprise Users"]
        WS_Client["WebSocket Clients<br/>(LAN, Port 18789)"]
        UART_User["Serial Terminal<br/>(USB/JTAG or UART)"]
    end
    
    subgraph "Core 0 - I/O Tasks"
        TG_Bot["telegram_bot_task<br/>main/channels/telegram_bot.c"]
        FS_Bot["feishu_bot_task<br/>main/channels/feishu_bot.c"]
        WS_Server["ws_server_task<br/>main/channels/ws_server.c"]
        Serial_CLI["serial_cli_task<br/>main/cli/serial_cli.c"]
    end
    
    subgraph "message_bus.c"
        InboundQ["Inbound Queue<br/>mimi_msg_t"]
        OutboundQ["Outbound Queue<br/>mimi_msg_t"]
    end
    
    subgraph "Core 1 - AI Agent"
        AgentLoop["agent_loop_task<br/>main/agent/agent_loop.c"]
    end
    
    TG_User --> TG_Bot
    FS_User --> FS_Bot
    WS_Client --> WS_Server
    UART_User --> Serial_CLI
    
    TG_Bot -->|"message_bus_push_inbound"| InboundQ
    FS_Bot -->|"message_bus_push_inbound"| InboundQ
    WS_Server -->|"message_bus_push_inbound"| InboundQ
    Serial_CLI -.->|"Direct NVS access"| NVS[(NVS Flash)]
    
    InboundQ -->|"message_bus_pop_inbound"| AgentLoop
    AgentLoop -->|"message_bus_push_outbound"| OutboundQ
    
    OutboundQ -->|"outbound_dispatch_task"| TG_Bot
    OutboundQ -->|"outbound_dispatch_task"| FS_Bot
    OutboundQ -->|"outbound_dispatch_task"| WS_Server
```

### Channel Details

| Channel | Protocol | Port | Key Function/File |
|---------|----------|------|-------------------|
| **Telegram** | HTTPS Long Polling | 443 | `telegram_bot_task` in [main/channels/telegram_bot.c]() |
| **Feishu** | WebSocket + Webhook | 18790 | `feishu_bot_task` in [main/channels/feishu_bot.c]() |
| **WebSocket** | Local WebSocket | 18789 | `ws_server_task` in [main/channels/ws_server.c]() |
| **Serial CLI** | UART/USB-JTAG | N/A | `serial_cli_task` in [main/cli/serial_cli.c]() |

**Serial CLI Capabilities:**
- **Runtime Config:** `wifi_set`, `set_tg_token`, `set_api_key`, `set_model_provider`, `set_model`, `set_proxy`.
- **Debug:** `wifi_status`, `heap_info`, `session_list`, `memory_read`.
- **Maintenance:** `session_clear`, `heartbeat_trigger`, `cron_start`, `config_reset`.

Sources: [README.md:162-220](), [main/channels/ws_server.c:1-50](), [main/channels/telegram_bot.c:1-100]()

---

## LLM Integration

MimiClaw supports Anthropic and OpenAI with runtime switching. The `llm_proxy` handles provider-specific API formats and tool-calling protocols.

```mermaid
graph TB
    Agent["agent_loop_task<br/>main/agent/agent_loop.c"]
    
    subgraph "llm_proxy.c"
        LLMProxy["llm_chat_tools()"]
        AnthropicAdapter["Anthropic API<br/>/v1/messages"]
        OpenAIAdapter["OpenAI API<br/>/v1/chat/completions"]
    end
    
    subgraph "Config (NVS)"
        Provider["MIMI_NVS_KEY_MODEL_PROVIDER"]
        ApiKey["MIMI_NVS_KEY_API_KEY"]
    end
    
    Agent --> LLMProxy
    Provider --> LLMProxy
    ApiKey --> LLMProxy
    
    LLMProxy --> AnthropicAdapter
    LLMProxy --> OpenAIAdapter
```

### Supported Providers

- **Anthropic (Default):** Supports native tool-use blocks (e.g., Claude 3.5 Sonnet).
- **OpenAI:** Supports GPT-4o, GPT-4-turbo, etc. Uses standard function-calling format.

**Tool Call Support:**
MimiClaw parses LLM responses into `llm_response_t`, which contains text and an array of `llm_tool_call_t` (max 4 per turn).

Sources: [main/llm/llm_proxy.h:1-62](), [main/llm/llm_proxy.c:1-200](), [README.md:116-136]()

---

## Tool System

MimiClaw provides a suite of tools registered in `tool_registry.c`. These tools allow the LLM to interact with the physical world and the internet.

### Available Tools

| Tool Name | Implementation | Description |
|-----------|----------------|-------------|
| `web_search` | [main/tools/tool_web_search.c]() | Search via Tavily (preferred) or Brave. |
| `get_current_time` | [main/tools/tool_get_time.c]() | Get date/time and sync system clock. |
| `read_file` | [main/tools/tool_files.c]() | Read content from SPIFFS (e.g., `/spiffs/memory/MEMORY.md`). |
| `write_file` | [main/tools/tool_files.c]() | Write/Overwrite content to SPIFFS. |
| `edit_file` | [main/tools/tool_files.c]() | Find and replace text in a SPIFFS file. |
| `list_dir` | [main/tools/tool_files.c]() | List files in a directory with optional prefix. |
| `cron_add` | [main/tools/tool_cron.c]() | Schedule a recurring (`every`) or one-shot (`at`) task. |
| `gpio_write` | [main/tools/tool_gpio.c]() | Set GPIO pin level (HIGH/LOW). |
| `gpio_read` | [main/tools/tool_gpio.c]() | Read current level of a GPIO pin. |

### Web Search Implementation
The `web_search` tool supports **Tavily** and **Brave**. It uses a response accumulator to handle large JSON payloads in the ESP32's PSRAM.
- **Buffer Size:** 16 KB
- **Max Results:** 5

Sources: [main/tools/tool_registry.c:55-200](), [main/tools/tool_web_search.c:1-100](), [main/tools/tool_cron.c:14-117]()

---

## Autonomous Behaviors

MimiClaw does not just wait for user input; it can act autonomously via two services.

### Cron Scheduler
- **Service:** `cron_service_task`
- **Check Interval:** 60 seconds.
- **Persistence:** Jobs are stored in `/spiffs/cron.json`.
- **Capacity:** Max 16 jobs.

### Heartbeat Service
- **Service:** `heartbeat_service_task`
- **Interval:** 30 minutes.
- **Logic:** Scans `HEARTBEAT.md` for unchecked markdown tasks (`- [ ]`). If found, it triggers an agent turn with the unchecked items as the prompt.

Sources: [README.md:191-192](), [main/cron/cron_service.c:1-200]()

---

## Memory and Context System

The agent's "personality" and "knowledge" are built dynamically for every turn using the `context_builder`.

```mermaid
graph LR
    subgraph "SPIFFS Storage (/spiffs/)"
        SOUL["config/SOUL.md<br/>Personality"]
        USER["config/USER.md<br/>User Profile"]
        MEM["memory/MEMORY.md<br/>Long-term facts"]
        DAILY["memory/daily/*.md<br/>Daily logs"]
        SKILLS["skills/*.md<br/>Specialized skills"]
    end
    
    subgraph "Context Builder"
        CB["context_builder.c"]
    end
    
    subgraph "LLM Turn"
        Prompt["System Prompt<br/>(16KB Buffer)"]
    end
    
    SOUL --> CB
    USER --> CB
    MEM --> CB
    DAILY --> CB
    SKILLS --> CB
    CB --> Prompt
```

### Memory Components
- **SOUL.md:** Defines how the bot acts (e.g., "You are MimiClaw...").
- **USER.md:** Information about the user (name, preferences).
- **MEMORY.md:** Facts the bot has learned and wants to persist.
- **Daily Notes:** Logged events for the current day, allowing the bot to remember what happened earlier.

Sources: [README.md:252-276](), [main/agent/context_builder.c:1-100](), [main/tools/tool_files.c:1-50]()

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [assets/esp32s3-usb-port.jpg](assets/esp32s3-usb-port.jpg)
- [assets/mimiclaw.png](assets/mimiclaw.png)
- [docs/im-integration/FEISHU_SETUP.md](docs/im-integration/FEISHU_SETUP.md)
- [docs/im-integration/README.md](docs/im-integration/README.md)
- [partitions.csv](partitions.csv)
- [sdkconfig.defaults.esp32s3](sdkconfig.defaults.esp32s3)

</details>



This page specifies the hardware requirements for running MimiClaw, including microcontroller specifications, memory layout, USB port configuration, and power requirements. MimiClaw is designed to run on a low-cost $5 chip without the need for Linux or Node.js.

## Minimum Specifications

MimiClaw requires an ESP32-S3 microcontroller with specific flash and PSRAM configurations to handle the AI agent loop, tool execution, and encrypted communication channels.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Microcontroller** | ESP32-S3 (Dual-core Xtensa® LX7) | Parallel execution: Core 0 for I/O and networking, Core 1 for AI processing [README.md:18-20](). |
| **Flash Memory** | 16 MB (Quad I/O) | Storage for firmware, NVS configuration, and large SPIFFS data (Memory, Skills, Sessions) [sdkconfig.defaults.esp32s3:5-6](). |
| **PSRAM** | 8 MB (Octal SPI) | Large buffers for LLM context construction, system prompts, and tool outputs [sdkconfig.defaults.esp32s3:11-13](). |
| **USB Ports** | Dual USB-C (Native + UART Bridge) | Dedicated ports for flashing/JTAG and interactive REPL CLI [README.md:211-220](). |
| **Power** | USB 5V (~0.5W typical) | Continuous 24/7 operation at low power consumption [README.md:27-28](). |

**Sources:** [README.md:18-20](), [README.md:38-44](), [sdkconfig.defaults.esp32s3:2-14]()

## Flash Memory Organization

The system uses a custom partition table (`partitions.csv`) to manage the 16 MB flash. This layout supports Over-the-Air (OTA) updates and a large data partition for local AI memory and persistent logs.

```mermaid
graph TD
    subgraph "Flash Memory (16MB)"
        [nvs] -- "0x6000" --> NVS_Data["NVS: WiFi, API Keys, Model Config"]
        [otadata] -- "0x2000" --> OTA_Ctrl["OTA Control Data"]
        [ota_0] -- "2MB" --> App_Slot0["Primary Firmware Slot"]
        [ota_1] -- "2MB" --> App_Slot1["Secondary Firmware Slot (OTA)"]
        [spiffs] -- "11.8MB" --> SPIFFS_Data["/spiffs: Soul, Memory, Skills, Sessions"]
        [coredump] -- "64KB" --> Debug_Data["Panic/Crash Logs"]
    end

    subgraph "Code Entities"
        NVS_Data -.-> nvs_access["nvs_get_string / nvs_set_string"]
        SPIFFS_Data -.-> mimi_fs["mimi_fs_init / esp_vfs_spiffs_register"]
        App_Slot1 -.-> esp_ota["esp_ota_begin / esp_ota_write"]
    end
```

**Flash Allocation Details:**
- **NVS (Non-Volatile Storage)**: Stores runtime overrides for WiFi credentials and API keys. Values here take priority over `mimi_secrets.h` [README.md:116-118]().
- **SPIFFS (File System)**: Occupies the bulk of the flash (~11.8MB) to store `MEMORY.md`, `SOUL.md`, and session history files like `tg_*.jsonl` [partitions.csv:7]().
- **OTA Slots**: Dual 2MB partitions allow for safe remote firmware updates without physical access [partitions.csv:5-6]().

**Sources:** [partitions.csv:1-9](), [README.md:116-118](), [sdkconfig.defaults.esp32s3:34-36]()

## RAM Architecture and PSRAM Utilization

The ESP32-S3's internal DRAM is limited (~512KB). MimiClaw heavily utilizes 8MB of external PSRAM for memory-intensive AI operations and TLS communication.

```mermaid
graph TB
    subgraph "Internal DRAM (SRAM)"
        [Task_Stacks] --> agent_loop_task["agent_loop_task Stack"]
        [Task_Stacks] --> network_tasks["WiFi/HTTP/WS Stacks"]
        [Queues] --> msg_bus_q["Message Bus Queues"]
    end

    subgraph "External PSRAM (8MB)"
        [Buffers] --> sys_prompt_buf["System Prompt Buffer (Context Builder)"]
        [Buffers] --> llm_stream_buf["LLM Response Stream Buffer"]
        [Buffers] --> tool_result_buf["Tool Execution Results"]
        [TLS_Memory] --> mbedtls_ext["MBEDTLS_EXTERNAL_MEM_ALLOC"]
    end

    subgraph "Logic Flow"
        agent_loop_task -- "Assembles Context" --> sys_prompt_buf
        agent_loop_task -- "Parses Stream" --> llm_stream_buf
    end
```

**Memory Management Strategy:**
- **PSRAM Configuration**: Configured for Octal mode at 80MHz for maximum throughput [sdkconfig.defaults.esp32s3:11-14]().
- **MbedTLS Optimization**: TLS buffers (up to 16KB for input) and configuration data are moved to external RAM to save internal DRAM for high-priority task execution [sdkconfig.defaults.esp32s3:25-29]().
- **Dynamic Allocation**: The system reserves internal memory for critical OS functions while offloading large string manipulations (like LLM prompts) to PSRAM using `CONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL=2048` [sdkconfig.defaults.esp32s3:15-16]().

**Sources:** [sdkconfig.defaults.esp32s3:11-17](), [sdkconfig.defaults.esp32s3:25-29]()

## USB Port and Connectivity Requirements

Most compatible ESP32-S3 development boards feature two USB-C ports. Understanding the distinction is critical for flashing and runtime configuration.

| Port | Hardware Connection | Primary Function |
|------|---------------------|------------------|
| **USB (JTAG)** | Native ESP32-S3 USB Pins | `idf.py flash`, JTAG debugging, and primary log output. Supports input/output via native USB [README.md:211-220](), [sdkconfig.defaults.esp32s3:38-41](). |
| **COM (UART)** | External Bridge (CH340/CP2102) | **Interactive CLI (REPL)**. Required for interactive commands like `wifi_set` or `set_api_key` [README.md:211-220](). |

**Connectivity Verification:**
- **Serial Monitor**: Baud rate must be set to `115200` [README.md:247]().
- **Port Detection**: On macOS, ports appear as `/dev/cu.usbmodem*` (JTAG) or `/dev/cu.usbserial-*` (UART) [README.md:236]().
- **Console Configuration**: Firmware defaults to the USB Serial/JTAG controller for primary console output [sdkconfig.defaults.esp32s3:41]().

**Sources:** [README.md:153-160](), [README.md:211-221](), [sdkconfig.defaults.esp32s3:38-41]()

## Power and Environmental Requirements

MimiClaw is optimized for high-availability "always-on" performance in a compact form factor.

- **Power Consumption**: Typically 0.5W. It can be powered by any standard 5V USB wall adapter or computer port [README.md:27]().
- **Thermal Management**: The CPU runs at 240MHz [sdkconfig.defaults.esp32s3:9](). Passive cooling is sufficient for typical operation.
- **Network Requirements**: Requires a stable 2.4GHz WiFi connection. For users in restricted regions, a local HTTP or SOCKS5 proxy (supporting `CONNECT` tunneling) is required for Telegram and LLM API access [README_CN.md:162-175]().
- **Public Reachability**: For Feishu/Lark integration, the device must be reachable from the internet on port 18790 for webhook events [docs/im-integration/FEISHU_SETUP.md:24, 77]().

**Sources:** [README.md:20-28](), [sdkconfig.defaults.esp32s3:9](), [README_CN.md:162-175](), [docs/im-integration/FEISHU_SETUP.md:22-26]()

## Recommended Development Boards

While any ESP32-S3 with 16MB Flash and 8MB PSRAM will work, the following are tested and recommended:

1.  **Xiaozhi AI Development Board**: The primary reference hardware (~$10 USD). Features integrated dual USB ports and the required N16R8 memory configuration [README.md:40]().
2.  **ESP32-S3-DevKitC-1 (N16R8)**: The official Espressif development kit with Octal PSRAM.
3.  **Custom Modules**: Any ESP32-S3-WROOM-1 module with the `N16R8` suffix (16MB Flash, 8MB PSRAM).

**Sources:** [README.md:40](), [sdkconfig.defaults.esp32s3:2-5]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/banner.png](assets/banner.png)
- [docs/tool-setup/README.md](docs/tool-setup/README.md)
- [main/mimi_secrets.h.example](main/mimi_secrets.h.example)

</details>



This page guides you through the initial setup and first interaction with MimiClaw. You will install prerequisites, configure the system, build and flash firmware to an ESP32-S3 board, and verify successful operation.

For detailed configuration options, see [Build-time Configuration](#2.1). For ESP-IDF environment setup and build troubleshooting, see [Building and Flashing](#2.2). For WiFi onboarding, see [First Run and WiFi Setup](#2.3). For interactive CLI usage, see [Runtime Configuration via CLI](#2.4).

---

## Overview

MimiClaw runs on an ESP32-S3 microcontroller with no operating system—just bare-metal C code compiled with ESP-IDF. The setup process involves:

1.  **Hardware preparation** — Obtain an ESP32-S3 board with 16MB flash and 8MB PSRAM [README.md:40-41]().
2.  **Toolchain installation** — Install ESP-IDF v5.5+ and build tools [README.md:48-49]().
3.  **Build-time configuration** — Create `mimi_secrets.h` with credentials [main/mimi_secrets.h.example:1-38]().
4.  **Firmware build** — Compile the project with `idf.py build` [README.md:142]().
5.  **Firmware flash** — Upload to the device via USB using `idf.py flash` [README.md:150]().
6.  **First run verification** — Connect to serial console and verify operation [README.md:150]().
7.  **Runtime configuration** — Use Serial CLI to override build-time settings [README.md:118]().

MimiClaw uses a **two-tier configuration system**: build-time secrets in `mimi_secrets.h` provide defaults, while runtime values stored in NVS flash (via Serial CLI) take priority [README.md:118]().

**Getting Started Workflow**

```mermaid
graph TD
    START["Developer Machine"]
    
    HW["ESP32-S3 Board<br/>16MB Flash<br/>8MB PSRAM"]
    IDF["ESP-IDF v5.5+<br/>Python 3.10+<br/>CMake + Ninja"]
    REPO["mimiclaw Repository<br/>git clone"]
    
    SECRETS["main/mimi_secrets.h<br/>MIMI_SECRET_WIFI_SSID<br/>MIMI_SECRET_TG_TOKEN<br/>MIMI_SECRET_API_KEY"]
    BUILD["idf.py build<br/>CMakeLists.txt<br/>Component compilation"]
    FLASH["idf.py flash<br/>Upload to USB port<br/>NOT COM port"]
    
    BOOT["Device Powers On<br/>app_main() in main/mimi.c"]
    NVS_INIT["nvs_flash_init()<br/>init_nvs()<br/>Load runtime overrides"]
    SPIFFS_INIT["spiffs_init()<br/>Mount /spiffs<br/>SOUL.md, USER.md, MEMORY.md"]
    MODULE_INIT["Sequential Module Init<br/>14 modules in order<br/>message_bus → agent_loop"]
    WIFI_INIT["wifi_manager_init()<br/>wifi_manager_start()<br/>Captive portal if no credentials"]
    AGENT["agent_loop_start()<br/>Core 1, Priority 6<br/>Ready for messages"]
    CLI["serial_cli_init()<br/>Core 0, Priority 3<br/>REPL ready"]
    
    START --> HW
    START --> IDF
    START --> REPO
    
    REPO --> SECRETS
    SECRETS --> BUILD
    IDF --> BUILD
    BUILD --> FLASH
    HW --> FLASH
    
    FLASH --> BOOT
    BOOT --> NVS_INIT
    NVS_INIT --> SPIFFS_INIT
    SPIFFS_INIT --> MODULE_INIT
    MODULE_INIT --> WIFI_INIT
    MODULE_INIT --> AGENT
    MODULE_INIT --> CLI
```

**Sources:** [README.md:36-161](), [README.md:118](), [main/mimi_secrets.h.example:1-38]()

---

## Hardware Requirements

MimiClaw requires an ESP32-S3 development board meeting these specifications:

| Component | Requirement | Verification |
|-----------|-------------|--------------|
| **MCU** | ESP32-S3 (dual-core Xtensa) | Check board specifications |
| **Flash** | 16 MB minimum | Required for SPIFFS filesystem |
| **PSRAM** | 8 MB minimum | Required for LLM response buffers |
| **USB Ports** | USB (JTAG) + UART (COM) | Most dev boards have both |
| **Power** | USB Type-C, ~0.5W | Standard USB power sufficient |

**Recommended boards:**
- Xiaozhi AI Board (~$10) [README.md:40]()
- ESP32-S3-DevKitC-1 (16MB/8MB variant)
- Any ESP32-S3 board with 16MB flash and 8MB PSRAM [README.md:40]()

**Important:** Boards often have two USB ports. Use the one labeled **USB** (native JTAG) for flashing and native serial monitoring, not **COM** (UART bridge) [README.md:153-161]().

```mermaid
graph LR
    subgraph "ESP32-S3 Board Physical Ports"
        USB_PORT["USB Port<br/>Native Serial/JTAG<br/>/dev/ttyACM0 Linux<br/>/dev/cu.usbmodem* macOS"]
        COM_PORT["COM Port<br/>UART Bridge CP2102<br/>/dev/ttyUSB0 Linux<br/>/dev/cu.usbserial* macOS"]
    end
    
    subgraph "Developer Machine Operations"
        FLASH_CMD["idf.py flash<br/>Firmware Upload"]
        MONITOR_CMD["idf.py monitor<br/>Serial Console"]
        CLI_REPL["Serial CLI<br/>Interactive Commands"]
    end
    
    FLASH_CMD --> USB_PORT
    MONITOR_CMD -.-> USB_PORT
    MONITOR_CMD --> COM_PORT
    CLI_REPL --> COM_PORT
```

**Sources:** [README.md:38-41](), [README.md:153-161](), [README.md:196-234]()

---

## Step 1: Build-time Configuration

MimiClaw uses `main/mimi_secrets.h` to store sensitive credentials like WiFi passwords and API keys. This file is excluded from git for security [.gitignore:18]().

1.  Copy the example: `cp main/mimi_secrets.h.example main/mimi_secrets.h` [README.md:121]().
2.  Fill in your `MIMI_SECRET_WIFI_SSID`, `MIMI_SECRET_TG_TOKEN`, and `MIMI_SECRET_API_KEY` [main/mimi_secrets.h.example:14-25]().

For a full list of available secrets and build-time options, see [Build-time Configuration](#2.1).

**Sources:** [README.md:121-136](), [main/mimi_secrets.h.example:1-38](), [.gitignore:18]()

---

## Step 2: Building and Flashing

MimiClaw is built using the standard ESP-IDF toolchain.

1.  Set the target: `idf.py set-target esp32s3` [README.md:54]().
2.  Perform a clean build: `idf.py fullclean && idf.py build` [README.md:142]().
3.  Flash the device: `idf.py -p PORT flash monitor` [README.md:150]().

For detailed environment setup (Ubuntu/macOS) and flashing instructions, see [Building and Flashing](#2.2).

**Sources:** [README.md:48-55](), [README.md:142-151]()

---

## Step 3: First Run and WiFi Setup

Upon first boot, MimiClaw attempts to connect to the WiFi network specified in your secrets. If connection fails or no credentials are provided, it can enter a captive portal mode for onboarding.

-   **Captive Portal:** Connect to the `MimiClaw-XXXX` AP to configure WiFi via a web browser [docs/tool-setup/README.md:7]().
-   **Verification:** Look for "WiFi connected" and service initialization logs in the serial monitor [README.md:150]().

For the complete first-boot experience and captive portal details, see [First Run and WiFi Setup](#2.3).

**Sources:** [docs/tool-setup/README.md:7](), [README.md:150]()

---

## Step 4: Runtime Configuration via CLI

MimiClaw provides a powerful Serial CLI accessible via the USB/UART port. This allows you to modify settings without recompiling the firmware.

-   **Commands:** Use `wifi_set`, `set_tg_token`, `set_api_key`, and `set_model_provider` to update configuration [README.md:169-173]().
-   **Persistence:** All CLI changes are saved to NVS flash and persist across reboots [README.md:118]().

For a full command reference and NVS management details, see [Runtime Configuration via CLI](#2.4).

**Sources:** [README.md:162-180](), [README.md:118]()

---

## Summary

**System Configuration Hierarchy**

```mermaid
graph TB
    subgraph "Configuration Priority (Highest to Lowest)"
        NVS["Priority 1: Runtime NVS Storage<br/>Set via Serial CLI<br/>Stored in flash partitions"]
        SECRETS["Priority 2: Build-Time Secrets<br/>main/mimi_secrets.h<br/>MIMI_SECRET_* defines"]
        DEFAULTS["Priority 3: Compile-Time Defaults<br/>Project Configuration<br/>MIMI_* defines"]
    end
    
    NVS -->|"Overrides"| SECRETS
    SECRETS -->|"Overrides"| DEFAULTS
```

**Sources:** [README.md:118](), [docs/tool-setup/README.md:19-22]()

---

# Page: Build-time Configuration

# Build-time Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [main/mimi_config.h](main/mimi_config.h)
- [main/mimi_secrets.h.example](main/mimi_secrets.h.example)

</details>



Build-time configuration defines default values for MimiClaw's credentials, API keys, and system parameters through C preprocessor macros. These values are compiled directly into the firmware binary and serve as fallback defaults when runtime configuration is not present.

For runtime configuration that can be changed without recompiling, see [Runtime Configuration via CLI](). For the complete initialization sequence including configuration loading, see [System Initialization]().

## Purpose and Scope

This page covers:
- Creating and configuring the `mimi_secrets.h` file.
- Available build-time configuration constants.
- The relationship between build-time defaults and runtime overrides.
- When to use build-time vs runtime configuration.

**Not covered here:**
- Runtime configuration via serial CLI commands ([Runtime Configuration via CLI]()).
- NVS flash storage structure ([Storage and Memory]()).
- WiFi onboarding captive portal ([First Run and WiFi Setup]()).

---

## Configuration System Architecture

MimiClaw implements a two-tier configuration system where build-time defaults can be overridden at runtime through NVS (Non-Volatile Storage) flash.

### Configuration Priority and Loading Flow

```mermaid
graph TD
    Dev["Developer"] -->|"1. Copy template"| Template["mimi_secrets.h.example"]
    Template -->|"2. Create & edit"| Secrets["mimi_secrets.h"]
    Secrets -->|"3. Compile"| Firmware["Firmware Binary"]
    
    Firmware -->|"Flash to device"| Boot["System Boot"]
    
    Boot --> CheckNVS{"NVS namespace\nhas value?"}
    
    CheckNVS -->|"Yes - Use runtime value"| NVS["NVS Flash\n(wifi_config, llm_config,\ntg_config, etc.)"]
    CheckNVS -->|"No - Use build-time"| BuildTime["Build-time Defaults\nfrom mimi_secrets.h"]
    
    NVS --> Runtime["Active Runtime Config"]
    BuildTime --> Runtime
    
    CLI["Serial CLI\nset_* commands"] -->|"Write"| NVS
    
    Runtime --> WiFi["wifi_manager"]
    Runtime --> LLM["llm_proxy"]
    Runtime --> TG["telegram_bot"]
    Runtime --> Feishu["feishu_bot"]
    Runtime --> Proxy["http_proxy"]
    Runtime --> Search["tool_web_search"]
```

**Sources:** [main/mimi_config.h:5-48](), [main/mimi_config.h:135-155]()

### Configuration Inclusion Hierarchy

```mermaid
graph LR
    Main["main/main.c"] --> Config["mimi_config.h"]
    
    Config -->|"#include"| Secrets["mimi_secrets.h\n(user-created)"]
    Config -->|"Defines defaults for"| Fallbacks["Empty string fallbacks\nif secrets not defined"]
    
    Secrets -.->|"Overrides"| Fallbacks
    
    Modules["wifi_manager\ntelegram_bot\nllm_proxy\nfeishu_bot\nhttp_proxy\ntool_web_search"] -->|"#include"| Config
```

**Implementation details:**
- [main/mimi_config.h:6-8]() uses `__has_include()` to conditionally include `mimi_secrets.h`.
- [main/mimi_config.h:10-48]() defines empty string fallbacks using `#ifndef` guards.
- If `mimi_secrets.h` doesn't exist, all secrets default to empty strings or specified defaults like `"anthropic"` [main/mimi_config.h:26]().

**Sources:** [main/mimi_config.h:1-48]()

---

## Creating mimi_secrets.h

### Step-by-Step Setup

The `mimi_secrets.h` file is gitignored and must be created manually from the provided template:

```bash
# From project root
cp main/mimi_secrets.h.example main/mimi_secrets.h
```

**Sources:** [main/mimi_secrets.h.example:8-9](), [.gitignore:18](), [.gitignore:31]()

### File Structure

The `mimi_secrets.h.example` template defines the complete set of configurable secrets:

| Section | Purpose | Reference |
|---------|---------|-------|
| WiFi | Network credentials | [main/mimi_secrets.h.example:14-15]() |
| Telegram Bot | Bot token | [main/mimi_secrets.h.example:18]() |
| Feishu Bot | Enterprise messaging credentials | [main/mimi_secrets.h.example:21-22]() |
| LLM Provider | API key, model, and provider | [main/mimi_secrets.h.example:25-27]() |
| HTTP Proxy | Optional proxy for restricted networks | [main/mimi_secrets.h.example:30-32]() |
| Search APIs | Web search service keys (Brave/Tavily) | [main/mimi_secrets.h.example:35-37]() |

**Sources:** [main/mimi_secrets.h.example:1-38]()

### Example Configuration

```c
#pragma once

/* WiFi */
#define MIMI_SECRET_WIFI_SSID       "YourWiFiName"
#define MIMI_SECRET_WIFI_PASS       "YourWiFiPassword"

/* Telegram Bot */
#define MIMI_SECRET_TG_TOKEN        "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"

/* LLM Provider */
#define MIMI_SECRET_API_KEY         "sk-ant-api03-xxxxx"
#define MIMI_SECRET_MODEL           "claude-3-5-sonnet-20240620"
#define MIMI_SECRET_MODEL_PROVIDER  "anthropic"

/* HTTP Proxy (leave empty or set both) */
#define MIMI_SECRET_PROXY_HOST      "192.168.1.100"
#define MIMI_SECRET_PROXY_PORT      "7890"
#define MIMI_SECRET_PROXY_TYPE      "http"   /* "http" or "socks5" */
```

**Important notes:**
- All secrets are strings, even numeric values like ports.
- Empty string `""` means "not configured" or "use default".
- After any change, a rebuild is required: `idf.py fullclean && idf.py build` [main/mimi_secrets.h.example:6]().

**Sources:** [main/mimi_secrets.h.example:1-38](), [main/mimi_config.h:10-48]()

---

## Available Build-time Secrets

### Complete Secret Reference

| Constant | Type | Purpose | Default | Used By |
|----------|------|---------|---------|---------|
| `MIMI_SECRET_WIFI_SSID` | string | WiFi network SSID | `""` | `wifi_manager` |
| `MIMI_SECRET_WIFI_PASS` | string | WiFi network password | `""` | `wifi_manager` |
| `MIMI_SECRET_TG_TOKEN` | string | Telegram bot token from @BotFather | `""` | `telegram_bot` |
| `MIMI_SECRET_FEISHU_APP_ID` | string | Feishu app ID | `""` | `feishu_bot` |
| `MIMI_SECRET_FEISHU_APP_SECRET` | string | Feishu app secret | `""` | `feishu_bot` |
| `MIMI_SECRET_API_KEY` | string | LLM API key | `""` | `llm_proxy` |
| `MIMI_SECRET_MODEL` | string | LLM model name | `""` | `llm_proxy` |
| `MIMI_SECRET_MODEL_PROVIDER` | string | `"anthropic"` or `"openai"` | `"anthropic"` | `llm_proxy` |
| `MIMI_SECRET_PROXY_HOST` | string | HTTP/SOCKS5 proxy host | `""` | `http_proxy` |
| `MIMI_SECRET_PROXY_PORT` | string | Proxy port number as string | `""` | `http_proxy` |
| `MIMI_SECRET_PROXY_TYPE` | string | `"http"` or `"socks5"` | `""` | `http_proxy` |
| `MIMI_SECRET_SEARCH_KEY` | string | Brave Search API key | `""` | `tool_web_search` |
| `MIMI_SECRET_TAVILY_KEY` | string | Tavily Search API key | `""` | `tool_web_search` |

**Sources:** [main/mimi_config.h:10-48](), [main/mimi_secrets.h.example:11-38]()

### Default Model and Provider

When `MIMI_SECRET_MODEL` is empty, the system uses the default model specified in `mimi_config.h`:

- **Default model:** `"claude-opus-4-5"` [main/mimi_config.h:86]()
- **Default provider:** `"anthropic"` [main/mimi_config.h:87]()
- **Provider fallback:** [main/mimi_config.h:26]() defaults to `"anthropic"` if not defined in secrets.

**Sources:** [main/mimi_config.h:85-87]()

---

## Configuration Categories

### Network Configuration

#### WiFi Credentials

```mermaid
graph LR
    Secret["MIMI_SECRET_WIFI_SSID\nMIMI_SECRET_WIFI_PASS"] --> Check{"Credentials\nempty?"}
    
    Check -->|"Yes"| Portal["Captive Portal Mode\nAP: MimiClaw-XXXX\nHTTP Server on :80"]
    Check -->|"No"| Connect["wifi_manager_start\nSTA mode connection"]
    
    Portal -->|"User configures"| NVS["Save to NVS\nMIMI_NVS_WIFI namespace"]
    NVS -->|"Restart required"| Connect
```

**Key components:**
- **AP prefix:** `"MimiClaw-"` [main/mimi_config.h:158]().
- **Retry parameters:** Max retry of 10 [main/mimi_config.h:51](), with exponential backoff between 1s [main/mimi_config.h:52]() and 30s [main/mimi_config.h:53]().
- **NVS namespace:** `"wifi_config"` [main/mimi_config.h:136]().

**Sources:** [main/mimi_config.h:50-53](), [main/mimi_config.h:136](), [main/mimi_config.h:157-162]()

#### HTTP Proxy Configuration

MimiClaw supports HTTP and SOCKS5 proxies for outbound API calls.

- **Supported types:** `"http"` or `"socks5"` [main/mimi_secrets.h.example:32]().
- **NVS namespace:** `"proxy_config"` [main/mimi_config.h:140]().
- **NVS keys:** `"host"`, `"port"`, `"proxy_type"` [main/mimi_config.h:153-155]().

**Sources:** [main/mimi_config.h:140](), [main/mimi_config.h:153-155](), [main/mimi_secrets.h.example:29-32]()

### Messaging Platform Configuration

#### Telegram Bot
- **Task Config:** Runs on Core 0 [main/mimi_config.h:60]() with priority 5 [main/mimi_config.h:59]().
- **Polling:** 30s timeout [main/mimi_config.h:56]().
- **NVS:** `"tg_config"` namespace [main/mimi_config.h:137]() with key `"bot_token"` [main/mimi_config.h:146]().

**Sources:** [main/mimi_config.h:55-60](), [main/mimi_config.h:137](), [main/mimi_config.h:146]()

#### Feishu Bot
- **Webhook:** Listens on port 18790 [main/mimi_config.h:69]() at path `"/feishu/events"` [main/mimi_config.h:70]().
- **Task Config:** Runs on Core 0 [main/mimi_config.h:68]() with priority 5 [main/mimi_config.h:67]().
- **NVS:** `"feishu_config"` namespace [main/mimi_config.h:138]() with keys `"app_id"` and `"app_secret"` [main/mimi_config.h:147-148]().

**Sources:** [main/mimi_config.h:64-71](), [main/mimi_config.h:138](), [main/mimi_config.h:147-148]()

---

## Relationship to Runtime Configuration

### Configuration Override Hierarchy

Build-time configuration serves as the base layer in a three-tier system:

```mermaid
graph TB
    subgraph "Priority: Highest"
        NVS["NVS Flash Storage\nNamespaces: wifi_config, tg_config,\nfeishu_config, llm_config,\nproxy_config, search_config"]
    end
    
    subgraph "Priority: Medium"
        Secrets["Build-time Defaults\nmimi_secrets.h\nCompiled into firmware"]
    end
    
    subgraph "Priority: Lowest"
        Fallback["Empty String Fallbacks\nmimi_config.h\nUsed if secrets not defined"]
    end
    
    NVS -->|"Overrides if present"| Secrets
    Secrets -->|"Overrides if defined"| Fallback
```

**Configuration loading order:**
1. **Check NVS:** Modules first attempt to load values from the appropriate NVS namespace (e.g., `MIMI_NVS_LLM` [main/mimi_config.h:139]()).
2. **Check build-time:** If NVS is empty, the system uses the compiled `MIMI_SECRET_*` values.
3. **Use fallback:** If no secret was defined in `mimi_secrets.h`, the default values in `mimi_config.h` are used.

**Sources:** [main/mimi_config.h:5-48](), [main/mimi_config.h:135-141]()

### Summary of NVS Namespaces and Keys

| Module | Namespace [main/mimi_config.h]() | Keys [main/mimi_config.h]() |
|--------|-----------|------|
| WiFi | `"wifi_config"` (136) | `"ssid"` (144), `"password"` (145) |
| Telegram | `"tg_config"` (137) | `"bot_token"` (146) |
| Feishu | `"feishu_config"` (138) | `"app_id"` (147), `"app_secret"` (148) |
| LLM | `"llm_config"` (139) | `"api_key"` (149), `"model"` (151), `"provider"` (152) |
| Proxy | `"proxy_config"` (140) | `"host"` (153), `"port"` (154), `"proxy_type"` (155) |
| Search | `"search_config"` (141) | `"tavily_key"` (150) |

**Sources:** [main/mimi_config.h:135-155]()

---

# Page: Building and Flashing

# Building and Flashing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [partitions.csv](partitions.csv)
- [scripts/build_macos.sh](scripts/build_macos.sh)
- [scripts/build_ubuntu.sh](scripts/build_ubuntu.sh)
- [scripts/setup_idf_macos.sh](scripts/setup_idf_macos.sh)
- [scripts/setup_idf_ubuntu.sh](scripts/setup_idf_ubuntu.sh)
- [sdkconfig.defaults](sdkconfig.defaults)
- [sdkconfig.defaults.esp32s3](sdkconfig.defaults.esp32s3)
- [skills/deploy/SKILL.md](skills/deploy/SKILL.md)
- [skills/deploy/scripts/deploy.sh](skills/deploy/scripts/deploy.sh)
- [skills/deploy/scripts/validate.sh](skills/deploy/scripts/validate.sh)

</details>



This page covers the process of building MimiClaw firmware from source and flashing it to an ESP32-S3 device. It includes setting up the ESP-IDF toolchain, target selection, the build process, and flashing via the native USB Serial/JTAG port.

---

## Overview

MimiClaw is built using **ESP-IDF v5.5.2** [.github/workflows/release.yml:12-12](). The firmware is optimized for ESP32-S3 chips with **16MB Flash** and **8MB Octal PSRAM** [sdkconfig.defaults.esp32s3:5-13](). The build system generates a set of binaries that are flashed to specific offsets defined in the partition table [partitions.csv:1-9]().

### Build and Flash Workflow

Title: Build and Deployment Pipeline
```mermaid
graph TB
    subgraph "Development Environment"
        SRC["Source Code<br/>github.com/memovai/mimiclaw"]
        IDF["ESP-IDF v5.5.2<br/>Toolchain & SDK"]
        SECRETS["main/mimi_secrets.h<br/>Build-time secrets"]
    end
    
    subgraph "Build Process"
        TARGET["idf.py set-target esp32s3"]
        COMPILE["idf.py build"]
        BINARY["build/ artifacts<br/>mimiclaw.bin, bootloader.bin, etc."]
    end
    
    subgraph "Flash Operations"
        MERGE["esptool.py merge_bin<br/>(CI/CD Release)"]
        FLASH_CMD["idf.py flash<br/>OR esptool.py write_flash"]
        
        subgraph "Flash Layout (16MB)"
            BOOT["0x0: bootloader.bin"]
            PT["0x8000: partition-table.bin"]
            OTA_DATA["0xF000: ota_data_initial.bin"]
            APP["0x20000: mimiclaw.bin"]
            FS["0x420000: spiffs.bin"]
        end
    end
    
    SRC --> TARGET
    IDF --> TARGET
    SECRETS --> COMPILE
    TARGET --> COMPILE
    COMPILE --> BINARY
    BINARY --> MERGE
    BINARY --> FLASH_CMD
    
    FLASH_CMD --> BOOT
    FLASH_CMD --> PT
    FLASH_CMD --> OTA_DATA
    FLASH_CMD --> APP
    FLASH_CMD --> FS
```
Sources: [.github/workflows/release.yml:21-41](), [partitions.csv:1-9]()

---

## Environment Setup

MimiClaw provides automated scripts to set up the ESP-IDF environment for macOS and Ubuntu.

### macOS Setup
The script [scripts/setup_idf_macos.sh:1-73]() automates the following:
1. Installs system dependencies via Homebrew (`cmake`, `ninja`, `dfu-util`, etc.) [scripts/setup_idf_macos.sh:41-53]().
2. Clones **ESP-IDF v5.5.2** recursively [scripts/setup_idf_macos.sh:57-63]().
3. Runs the ESP-IDF installer for the `esp32s3` target [scripts/setup_idf_macos.sh:65-65]().

### Ubuntu/Debian Setup
The script [scripts/setup_idf_ubuntu.sh:1-43]() performs similar steps using `apt-get`:
1. Installs prerequisites: `git`, `python3-venv`, `libusb-1.0-0`, etc. [scripts/setup_idf_ubuntu.sh:21-23]().
2. Clones and installs ESP-IDF v5.5.2 [scripts/setup_idf_ubuntu.sh:27-35]().

---

## Build Configuration

### Target Selection
MimiClaw is specifically configured for the `esp32s3` target [sdkconfig.defaults.esp32s3:2-2](). This selection enables critical features like:
- **Octal PSRAM**: 8MB at 80MHz [sdkconfig.defaults.esp32s3:11-14]().
- **Flash Settings**: 16MB Flash in QIO mode [sdkconfig.defaults.esp32s3:5-6]().
- **USB Serial/JTAG**: Configured as the primary console [sdkconfig.defaults.esp32s3:41-41]().

### Build-Time Secrets
Before building, you must create `main/mimi_secrets.h` from the example [skills/deploy/SKILL.md:42-42](). 
The `skills/deploy/scripts/validate.sh` script checks for the existence and configuration of these secrets, including `MIMI_SECRET_WIFI_SSID`, `MIMI_SECRET_TG_TOKEN`, and `MIMI_SECRET_API_KEY` [skills/deploy/scripts/validate.sh:53-82]().

**Important:** A `fullclean` is recommended after modifying secrets to ensure they are correctly compiled into the binary [skills/deploy/SKILL.md:70-70]().

---

## Building the Firmware

### Standard Build Commands
From the project root, use the following sequence:
```bash
. $IDF_PATH/export.sh
idf.py set-target esp32s3
idf.py build
```
Sources: [scripts/build_macos.sh:17-21](), [scripts/build_ubuntu.sh:17-21]()

### CI/CD Release Artifacts
The GitHub Actions workflow [.github/workflows/release.yml:1-97]() generates several artifacts upon a version tag:
- **Individual Binaries**: `mimiclaw.bin`, `spiffs.bin`, etc. [.github/workflows/release.yml:44-48]().
- **Merged Firmware**: A single `mimiclaw-full-v*.bin` containing the entire flash image (Bootloader + Partition Table + App + SPIFFS) [.github/workflows/release.yml:32-41]().

---

## Flashing

### Port Identification
The ESP32-S3 typically presents as a native USB Serial/JTAG device.
- **macOS**: `/dev/cu.usbmodem*` [skills/deploy/SKILL.md:87-87]()
- **Linux**: `/dev/ttyACM*` [skills/deploy/SKILL.md:90-90]()

### Flashing Methods

#### 1. Using idf.py (Recommended for Dev)
This method compiles and flashes only the necessary parts:
```bash
idf.py -p [PORT] flash monitor
```
Sources: [skills/deploy/SKILL.md:105-105]()

#### 2. Flashing Merged Binary (Easiest for Users)
If using a release artifact, the entire 16MB flash can be written in one command using `esptool.py` [.github/workflows/release.yml:32-36]():
```bash
esptool.py --chip esp32s3 -b 460800 write_flash 0x0 mimiclaw-full-vX.X.X.bin
```
Sources: [.github/workflows/release.yml:62-62]()

#### 3. Individual Binary Flashing (Advanced)
If you need to update specific sections (like just the SPIFFS data):
```bash
esptool.py --chip esp32s3 -b 460800 write_flash \
  0x0      bootloader.bin \
  0x8000   partition-table.bin \
  0xf000   ota_data_initial.bin \
  0x20000  mimiclaw.bin \
  0x420000 spiffs.bin
```
Sources: [.github/workflows/release.yml:68-74]()

---

## Flash Layout

The system uses a custom partition table [partitions.csv:1-9]() to manage the 16MB flash.

| Name | Type | Offset | Size | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `nvs` | data | `0x9000` | 24 KB | Runtime configuration storage [partitions.csv:2-2]() |
| `otadata` | data | `0xF000` | 8 KB | OTA state tracking [partitions.csv:3-3]() |
| `ota_0` | app | `0x20000` | 2 MB | Primary firmware slot [partitions.csv:5-5]() |
| `ota_1` | app | `0x220000` | 2 MB | Secondary OTA update slot [partitions.csv:6-6]() |
| `spiffs` | data | `0x420000` | ~11.8 MB | Filesystem for memory, skills, and sessions [partitions.csv:7-7]() |
| `coredump`| data | `0xFF0000` | 64 KB | Crash debugging data [partitions.csv:8-8]() |

### Data Flow: Code to Flash

Title: Code Entity to Flash Partition Mapping
```mermaid
graph LR
    subgraph "Code Entities"
        MIMI_BIN["mimiclaw.bin"]
        SPIFFS_BIN["spiffs.bin"]
        NVS_DATA["NVS (Runtime)"]
    end

    subgraph "Flash Partitions (partitions.csv)"
        OTA0["ota_0 (0x20000)"]
        OTA1["ota_1 (0x220000)"]
        SP_PART["spiffs (0x420000)"]
        NVS_PART["nvs (0x9000)"]
    end

    MIMI_BIN --> OTA0
    MIMI_BIN -.->|OTA Update| OTA1
    SPIFFS_BIN --> SP_PART
    NVS_DATA --> NVS_PART
```
Sources: [partitions.csv:1-9](), [.github/workflows/release.yml:32-41]()

---

## Troubleshooting

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `mimi_secrets.h: No such file` | Header not created | `cp main/mimi_secrets.h.example main/mimi_secrets.h` [skills/deploy/SKILL.md:78-78]() |
| No serial port detected | Wrong cable or port | Use a USB data cable and check native JTAG port [skills/deploy/SKILL.md:97-100]() |
| Build runs out of memory | High resource usage | Ensure ~2GB RAM available for ESP-IDF build [skills/deploy/SKILL.md:81-81]() |
| SPIFFS mount failed | First boot | Normal; system will auto-format on first boot [skills/deploy/SKILL.md:184-184]() |

Sources: [skills/deploy/SKILL.md:74-82](), [skills/deploy/SKILL.md:175-187]()

---

# Page: First Run and WiFi Setup

# First Run and WiFi Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WIFI_ONBOARDING_AP.md](docs/WIFI_ONBOARDING_AP.md)
- [main/onboard/onboard_html.h](main/onboard/onboard_html.h)
- [main/onboard/wifi_onboard.c](main/onboard/wifi_onboard.c)
- [main/onboard/wifi_onboard.h](main/onboard/wifi_onboard.h)

</details>



## Purpose and Scope

This page guides you through the first boot experience of MimiClaw after flashing the firmware. It covers the boot sequence, WiFi connection methods, and the captive portal onboarding flow that activates when no WiFi credentials are configured or connection fails.

For information about build-time configuration, see [Build-time Configuration](2.1). For details on flashing the firmware, see [Building and Flashing](2.2). For runtime configuration via Serial CLI, see [Runtime Configuration via CLI](2.4).

## Initial Boot Sequence

When you power on MimiClaw for the first time, the system initializes in a specific order to ensure dependencies are met. The boot process is synchronous and controlled by `app_main()` in [main/mimi.c:105-190]().

**Boot Sequence Diagram:**

```mermaid
sequenceDiagram
    participant Power as "Power On"
    participant Main as "app_main()"
    participant NVS as "nvs_flash"
    participant SPIFFS as "esp_spiffs"
    participant Subsystems as "Subsystems"
    participant WiFi as "wifi_manager"
    participant Onboard as "wifi_onboard"
    participant Services as "Network Services"

    Power->>Main: Device boots
    Main->>Main: Set log levels
    Main->>Main: Print banner & memory
    
    Note over Main,NVS: Phase 1: Core Infrastructure
    Main->>NVS: nvs_flash_init()
    Main->>Main: esp_event_loop_create_default()
    Main->>SPIFFS: init_spiffs()
    
    Note over Main,Subsystems: Phase 2: Initialize Components
    Main->>Subsystems: message_bus_init()
    Main->>Subsystems: memory_store_init()
    Main->>Subsystems: wifi_manager_init()
    
    Note over Main,WiFi: Phase 3: WiFi Connection
    Main->>WiFi: wifi_manager_start()
    WiFi->>WiFi: Check NVS/Secrets for credentials
    
    alt Credentials Found
        WiFi->>WiFi: esp_wifi_connect()
        WiFi->>WiFi: wifi_manager_wait_connected(30s)
        
        alt Connection Success
            WiFi-->>Main: ESP_OK
            Main->>Services: Start all services (Agent, Bots, WS)
            Main->>Main: System ready
        else Connection Timeout
            WiFi-->>Main: ESP_ERR_TIMEOUT
            Main->>Onboard: wifi_onboard_start(WIFI_ONBOARD_MODE_CAPTIVE)
            Note over Onboard: Starts AP + DNS Hijack + Web Server
        end
    else No Credentials
        WiFi-->>Main: ESP_ERR_NOT_FOUND
        Main->>Onboard: wifi_onboard_start(WIFI_ONBOARD_MODE_CAPTIVE)
        Note over Onboard: Blocks until configured
    end
```

**Key Boot Phases:**

1.  **Core Infrastructure** ([main/mimi.c:121-123]()): Initialize NVS Flash, event loop, and mount SPIFFS filesystem.
2.  **Component Initialization** ([main/mimi.c:126-138]()): Initialize all subsystems in dependency order (message bus, memory, WiFi, bots, tools, etc.).
3.  **Serial CLI Start** ([main/mimi.c:141]()): Start CLI immediately for local configuration access via UART.
4.  **WiFi Connection** ([main/mimi.c:144-158]()): Attempt WiFi connection with a 30-second timeout using `wifi_manager_wait_connected`.
5.  **Onboarding or Services** ([main/mimi.c:160-168]()): If WiFi fails or is missing, enter `wifi_onboard_start(WIFI_ONBOARD_MODE_CAPTIVE)`. Otherwise, start agent and communication channels.

**Sources:** [main/mimi.c:105-190](), [main/wifi/wifi_manager.c:74-91](), [main/wifi/wifi_manager.c:93-132]()

---

## First Boot Scenarios

MimiClaw handles two primary scenarios on first boot, depending on whether WiFi credentials are provided at build-time or saved in NVS.

### Scenario 1: WiFi Credentials Configured

If you set `MIMI_SECRET_WIFI_SSID` and `MIMI_SECRET_WIFI_PASS` in `mimi_secrets.h` before building, or if credentials were previously saved via CLI/Portal, the system attempts automatic connection.

**Connection Logic:**
The `wifi_manager_start()` function first checks NVS for keys `ssid` and `pass` in the `wifi` namespace ([main/wifi/wifi_manager.c:100-108]()). If not found, it falls back to the build-time secrets ([main/wifi/wifi_manager.c:111-117]()).

**Expected Output:**
```text
I (1240) wifi: WiFi manager initialized
I (1245) wifi: Connecting to SSID: MyHomeWiFi
I (3456) wifi: Connected! IP: 192.168.1.105
I (5678) mimi: All services started!
```

**Sources:** [main/wifi/wifi_manager.c:93-132](), [main/wifi/wifi_manager.c:63-71]()

---

### Scenario 2: No WiFi Credentials (Captive Portal)

If no credentials exist, `wifi_manager_start` returns `ESP_ERR_NOT_FOUND` ([main/wifi/wifi_manager.c:121]()), triggering the **Captive Portal**.

**Captive Portal Flow:**

```mermaid
graph TD
    Start["wifi_onboard_start(WIFI_ONBOARD_MODE_CAPTIVE)"] --> StopSTA["wifi_manager_stop()"]
    StopSTA --> StartAP["esp_wifi_set_mode(WIFI_MODE_AP)"]
    StartAP --> DNS["dns_hijack_task (UDP:53)"]
    DNS --> HTTP["httpd_start (TCP:80)"]
    HTTP --> Wait["Wait for User Connection"]
    
    subgraph "User Interaction (onboard_html.h)"
        Connect["Connect to MimiClaw-XXXX"] --> Browser["Browser opens 192.168.4.1"]
        Browser --> Scan["fetch('/scan')"]
        Scan --> Select["User enters credentials"]
        Select --> Save["fetch('/save', POST)"]
    end
    
    Wait --> Connect
    Save --> Store["nvs_set_str(MIMI_NVS_WIFI, ...)"]
    Store --> Reboot["esp_restart()"]
```

**Sources:** [main/onboard/wifi_onboard.c:15-16](), [main/onboard/wifi_onboard.c:76-142](), [docs/WIFI_ONBOARDING_AP.md:21-39]()

---

## WiFi Onboarding Interface

The onboarding portal is a local web server that allows full system configuration without a serial cable.

### Accessing the Portal
1.  **Identify the SSID**: Look for `MimiClaw-XXXX` in your phone's WiFi list ([docs/WIFI_ONBOARDING_AP.md:24]()).
2.  **Captive Redirect**: The `dns_hijack_task` intercepts all DNS queries and returns `192.168.4.1` ([main/onboard/wifi_onboard.c:136-137]()). This triggers the "Sign in to network" prompt on most mobile devices.
3.  **Manual Access**: If the prompt doesn't appear, navigate to `http://192.168.4.1` in a browser ([main/onboard/wifi_onboard.c:157]()).

### Configuration Options
The portal defined in `ONBOARD_HTML` ([main/onboard/onboard_html.h:3-147]()) provides fields for:
*   **WiFi**: SSID scanning and password entry ([main/onboard/onboard_html.h:39-48]()).
*   **LLM**: API Key, Model name, and Provider ([main/onboard/onboard_html.h:51-63]()).
*   **Channels**: Telegram Bot Token ([main/onboard/onboard_html.h:66-71]()) and Feishu App ID/Secret ([main/onboard/onboard_html.h:74-81]()).
*   **Proxy**: Host, Port, and Type ([main/onboard/onboard_html.h:84-97]()).
*   **Search**: Brave/Tavily API Keys ([main/onboard/onboard_html.h:100-107]()).

### Implementation Details
*   **WiFi Scanning**: The `/scan` handler calls `esp_wifi_scan_start` and `esp_wifi_scan_get_ap_records` ([main/onboard/wifi_onboard.c:161-187]()). It returns a JSON array of nearby APs including `ssid`, `rssi`, and `auth` status ([main/onboard/wifi_onboard.c:192-198]()).
*   **Config Retrieval**: The `/config` handler uses `json_add_effective_config` to read current values from NVS or build-time secrets to pre-fill the form ([main/onboard/wifi_onboard.c:210-230]()).
*   **Saving**: The `/save` handler receives a JSON payload via `http_post_save` ([main/onboard/wifi_onboard.c:232-234]()). It parses fields using `cJSON` and writes them to their respective NVS namespaces (e.g., `MIMI_NVS_WIFI`, `MIMI_NVS_LLM`, `MIMI_NVS_PROXY`) ([main/onboard/wifi_onboard.c:250-310]()) before calling `esp_restart()` ([main/onboard/wifi_onboard.c:314]()).

**Sources:** [main/onboard/wifi_onboard.c:161-315](), [main/onboard/onboard_html.h:32-147]()

---

## WiFi Manager Behavior

The `wifi_manager` component handles the lifecycle of the Station (STA) connection.

### Reconnection Logic
MimiClaw implements an **exponential backoff** strategy for disconnections in the `wifi_event_handler` ([main/wifi/wifi_manager.c:48-58]()):
*   Initial delay: 1s (`MIMI_WIFI_RETRY_BASE_MS`).
*   Backoff: Doubling each attempt, capped at 30s (`MIMI_WIFI_RETRY_MAX_MS`).
*   Max retries: Defined by `MIMI_WIFI_MAX_RETRY`.

### Event Handling
The manager uses an Event Group `s_wifi_event_group` to communicate state ([main/wifi/wifi_manager.c:37]()).
*   `WIFI_CONNECTED_BIT`: Set when `IP_EVENT_STA_GOT_IP` is received ([main/wifi/wifi_manager.c:70]()).
*   `WIFI_FAIL_BIT`: Set when max retries are reached ([main/wifi/wifi_manager.c:61]()).

### Manual Control
Credentials can be set manually via CLI using `wifi_manager_set_credentials`, which commits the SSID and Password to NVS namespace `MIMI_NVS_WIFI` ([main/wifi/wifi_manager.c:157-167]()).

**Sources:** [main/wifi/wifi_manager.c:37-72](), [main/wifi/wifi_manager.h:8-9]()

---

## Troubleshooting First Run

### No "MimiClaw-XXXX" Hotspot Appears
*   **Cause**: The device might be successfully connecting to a previously configured network or build-time secret.
*   **Solution**: Check the Serial CLI. Run `wifi_status` to see current IP. If you need to force onboarding, run `config_reset` and restart ([docs/WIFI_ONBOARDING_AP.md:67-80]()).

### WiFi Connection Timeout
*   **Cause**: Incorrect password or 5GHz-only network (ESP32-S3 supports 2.4GHz).
*   **Solution**: Use the Serial CLI `wifi_scan` command to verify signal strength (RSSI) and visibility of your AP ([main/wifi/wifi_manager.c:174-210]()).

### Captive Portal "Save" Fails
*   **Cause**: NVS partition might be full or corrupted.
*   **Solution**: Run `idf.py erase-flash` and re-flash the firmware to clear all persistent data ([docs/WIFI_ONBOARDING_AP.md:73-95]()).

**Sources:** [docs/WIFI_ONBOARDING_AP.md:73-95](), [main/wifi/wifi_manager.c:174-210]()

---

# Page: Runtime Configuration via CLI

# Runtime Configuration via CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/cli/serial_cli.c](main/cli/serial_cli.c)
- [main/cli/serial_cli.h](main/cli/serial_cli.h)

</details>



MimiClaw implements a two-tier configuration system where build-time defaults (defined in `mimi_secrets.h`) can be overridden at runtime via serial CLI commands. Runtime configuration values are persisted to NVS (Non-Volatile Storage) flash and take priority over compiled defaults, allowing users to change critical settings like WiFi credentials, API keys, and LLM providers without recompiling firmware.

---

## Configuration Architecture

MimiClaw's configuration system operates on a priority hierarchy where runtime values stored in NVS flash override build-time defaults. The CLI interface interacts directly with module-specific setter functions which persist data to NVS.

### System Configuration Flow

```mermaid
graph TD
    subgraph "Build_Time_Space"
        [mimi_secrets.h] --> ["idf.py build"]
        ["idf.py build"] --> [Firmware_Binary]
    end
    
    subgraph "Runtime_Space"
        ["serial_cli.c: CLI Commands"] --> ["Module_Setters: llm_set_api_key, etc."]
        ["Module_Setters: llm_set_api_key, etc."] --> ["NVS_Flash: Namespaces"]
        ["NVS_Flash: Namespaces"] --> ["Module_Init: wifi_manager_init, etc."]
        [Firmware_Binary] -.->|"Fallback if NVS empty"| ["Module_Init: wifi_manager_init, etc."]
    end
    
    subgraph "Active_State"
        ["Module_Init: wifi_manager_init, etc."] --> ["Runtime_Config: Active Settings"]
    end
```

**Sources:** [main/cli/serial_cli.c:40-51](), [main/cli/serial_cli.c:126-136](), [main/cli/serial_cli.c:499-572]()

---

## NVS Storage Structure

Runtime configuration is persisted across dedicated NVS namespaces. Each namespace groups related configuration keys, managed by the respective component.

| NVS Namespace | Constant (mimi_config.h) | Keys Stored | Component |
|---------------|--------------------------|-------------|-----------|
| `wifi_config` | `MIMI_NVS_WIFI` | `ssid`, `password` | `wifi_manager.c` |
| `tg_config` | `MIMI_NVS_TG` | `bot_token` | `telegram_bot.c` |
| `feishu_config` | `MIMI_NVS_FEISHU` | `app_id`, `app_secret` | `feishu_bot.c` |
| `llm_config` | `MIMI_NVS_LLM` | `api_key`, `model`, `provider` | `llm_proxy.c` |
| `proxy_config` | `MIMI_NVS_PROXY` | `host`, `port`, `type` | `http_proxy.c` |
| `search_config` | `MIMI_NVS_SEARCH` | `api_key`, `tavily_key` | `tool_web_search.c` |

The `config_show` command iterates through these namespaces to display current values, identifying whether they originated from NVS or build-time defaults.

**Sources:** [main/cli/serial_cli.c:499-572](), [main/cli/serial_cli.c:574-590]()

---

## Configuration Priority and Resolution

Each module initialization function follows a specific resolution order during the boot sequence.

```mermaid
graph LR
    ["Init_Start: Component Init"] --> ["Check_NVS: nvs_get_str"]
    ["Check_NVS: nvs_get_str"] -- "Value Found" --> ["Apply_NVS: Use NVS Value"]
    ["Check_NVS: nvs_get_str"] -- "Key Missing" --> ["Apply_Build: Use MIMI_SECRET_*"]
    ["Apply_NVS: Use NVS Value"] --> ["Ready: Service Active"]
    ["Apply_Build: Use MIMI_SECRET_*"] --> ["Ready: Service Active"]
```

**Implementation Example:**
The `cmd_wifi_set` function [main/cli/serial_cli.c:40-51]() calls `wifi_manager_set_credentials`, which writes to NVS. Upon restart, the WiFi manager's initialization logic attempts to load these keys before falling back to the hardcoded `MIMI_SECRET_WIFI_SSID`.

**Sources:** [main/cli/serial_cli.c:47-49](), [main/cli/serial_cli.c:499-572]()

---

## CLI Configuration Commands

The CLI uses `argtable3` for argument parsing and `esp_console` for command registration.

### WiFi Configuration
| Command | Arguments | Description |
|---------|-----------|-------------|
| `set_wifi` | `<ssid> <password>` | Sets WiFi credentials in NVS [main/cli/serial_cli.c:40-51]() |
| `wifi_status` | - | Displays current IP and connection state [main/cli/serial_cli.c:54-59]() |

### Messaging Platform Configuration
| Command | Arguments | Description |
|---------|-----------|-------------|
| `set_tg_token` | `<token>` | Sets Telegram bot token [main/cli/serial_cli.c:67-77]() |
| `set_feishu_creds` | `<app_id> <app_secret>` | Sets Feishu credentials [main/cli/serial_cli.c:93-104]() |
| `feishu_send` | `<id> <text>` | Test command to send a Feishu message [main/cli/serial_cli.c:106-118]() |

### LLM Configuration
| Command | Arguments | Description |
|---------|-----------|-------------|
| `set_api_key` | `<key>` | Sets the API key for the current provider [main/cli/serial_cli.c:126-136]() |
| `set_model` | `<model>` | Sets the model string (e.g., `gpt-4o`) [main/cli/serial_cli.c:144-154]() |
| `set_model_provider` | `<provider>` | Sets provider (`openai` or `anthropic`) [main/cli/serial_cli.c:162-172]() |

### System and Memory Diagnostics
| Command | Arguments | Description |
|---------|-----------|-------------|
| `heap_info` | - | Shows free Internal and PSRAM memory [main/cli/serial_cli.c:239-248]() |
| `config_show` | - | Lists all current config and their sources [main/cli/serial_cli.c:499-572]() |
| `config_reset` | - | Erases all configuration in NVS [main/cli/serial_cli.c:574-590]() |
| `restart` | - | Performs a software reset of the ESP32-S3 [main/cli/serial_cli.c:278-281]() |

**Sources:** [main/cli/serial_cli.c:40-281](), [main/cli/serial_cli.c:499-590]()

---

## Accessing the Serial CLI

### Port Configuration
The ESP32-S3 typically features two USB interfaces. MimiClaw's CLI is configured to run on the **UART (COM)** port, not the native USB-JTAG port.

| Interface | Usage |
|-----------|-------|
| **UART (COM)** | **Interactive CLI (REPL)**, System Logs |
| **USB (JTAG)** | Flashing, JTAG Debugging |

### Connection Sequence

```mermaid
sequenceDiagram
    participant User
    participant Host as Host PC (Terminal)
    participant ESP as ESP32-S3 (UART Port)
    
    User->>Host: Connect USB to COM port
    User->>Host: idf.py monitor (115200 baud)
    Host->>ESP: Open Serial
    ESP-->>Host: Boot Logs...
    User->>Host: Press Enter
    Host->>ESP: \n
    ESP-->>Host: mimi> 
```

**Sources:** [main/cli/serial_cli.c:786-799]()

---

## Configuration Data Flow

The following sequence illustrates the lifecycle of a configuration change, from user input to persistent storage.

```mermaid
sequenceDiagram
    participant CLI as serial_cli.c
    participant Proxy as llm_proxy.c
    participant NVS as nvs_flash
    
    Note over CLI: cmd_set_api_key("sk-...")
    CLI->>Proxy: llm_set_api_key("sk-...")
    Proxy->>NVS: nvs_open("llm_config")
    Proxy->>NVS: nvs_set_str("api_key", "sk-...")
    Proxy->>NVS: nvs_commit()
    NVS-->>Proxy: ESP_OK
    Proxy-->>CLI: Success
    Note over CLI: Print "API key saved."
```

**Sources:** [main/cli/serial_cli.c:126-136](), [main/cli/serial_cli.c:499-572]()

---

## Implementation Details

### Command Registration
Commands are registered in `serial_cli_init()` [main/cli/serial_cli.c:779]() using the `esp_console_cmd_register` function. Each command defines its help text, argument table, and callback function.

```c
// Example: Registering set_api_key
api_key_args.key = arg_str1(NULL, NULL, "<key>", "API Key");
api_key_args.end = arg_end(1);

const esp_console_cmd_t set_api_key_cmd = {
    .command = "set_api_key",
    .help = "Set LLM API Key",
    .hint = NULL,
    .func = &cmd_set_api_key,
    .argtable = &api_key_args
};
esp_console_cmd_register(&set_api_key_cmd);
```

### Persistence Logic
The system does not automatically apply changes to running services to avoid inconsistent states. Most `set_*` commands output a message indicating that a **restart** is required to apply the new configuration [main/cli/serial_cli.c:49]().

**Sources:** [main/cli/serial_cli.c:804-1040](), [main/cli/serial_cli.h:9]()

---

# Page: Architecture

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

# Page: System Initialization

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/mimi.c](main/mimi.c)
- [main/mimi_config.h](main/mimi_config.h)

</details>



## Purpose and Scope

This document details the startup sequence and initialization logic of MimiClaw, focusing on the `app_main()` entry point and the sequential initialization of system components. It covers the order of subsystem initialization, dependency management, task creation, and core pinning strategy.

For information about the overall system architecture and component organization, see [Architecture](). For details about the dual-core task distribution strategy, see [Dual-Core Task Distribution](). For configuration management during initialization, see [Build-time Configuration]().

---

## Initialization Overview

MimiClaw follows a strict initialization sequence in `app_main` [main/mimi.c:105-190]() to ensure dependencies are satisfied before dependent components start. The initialization process is divided into three main phases:

1.  **Core Infrastructure** — NVS, event loop, and filesystem setup.
2.  **Subsystem Initialization** — Component initialization without network activity.
3.  **Network Services** — WiFi connection and network-dependent service startup (including captive portal fallback).

The system uses an "initialize then start" pattern: all components are initialized during boot, but network-dependent services only start after a successful WiFi connection.

---

## Initialization Phases

### Initialization Sequence Diagram

Title: MimiClaw Boot Sequence
```mermaid
sequenceDiagram
    participant Boot as "ESP32-S3 Boot"
    participant Main as "app_main()"
    participant NVS as "nvs_flash"
    participant SPIFFS as "esp_vfs_spiffs"
    participant WiFi as "wifi_manager"
    participant Onboard as "wifi_onboard"
    participant Services as "Network Services"
    
    Boot->>Main: System startup
    
    Note over Main,SPIFFS: Phase 1: Core Infrastructure
    Main->>NVS: init_nvs()
    Note over NVS: Initialize or erase if corrupted
    Main->>Main: esp_event_loop_create_default()
    Main->>SPIFFS: init_spiffs()
    Note over SPIFFS: Mount /spiffs (MIMI_SPIFFS_BASE)
    
    Note over Main,WiFi: Phase 2: Subsystem Initialization
    Main->>Main: message_bus_init()
    Main->>Main: memory_store_init()
    Main->>Main: skill_loader_init()
    Main->>Main: session_mgr_init()
    Main->>WiFi: wifi_manager_init()
    Main->>Main: http_proxy_init()
    Main->>Main: telegram_bot_init()
    Main->>Main: feishu_bot_init()
    Main->>Main: llm_proxy_init()
    Main->>Main: tool_registry_init()
    Main->>Main: serial_cli_init()
    
    Note over Main,Services: Phase 3: Network & Services
    Main->>WiFi: wifi_manager_start()
    
    alt WiFi Credentials Exist
        Main->>WiFi: wifi_manager_wait_connected(30s)
        alt Connected
            Main->>Main: xTaskCreatePinnedToCore(outbound_dispatch_task)
            Main->>Main: agent_loop_start()
            Main->>Services: Start Bots/Cron/WS
        else Timeout
            Main->>Onboard: wifi_onboard_start(CAPTIVE)
        end
    else No Credentials
        Main->>Onboard: wifi_onboard_start(CAPTIVE)
    end
```
**Sources:** [main/mimi.c:105-190]()

---

## Phase 1: Core Infrastructure

### NVS Flash Initialization
The first step is setting up NVS (Non-Volatile Storage), which stores runtime configuration overrides. The `init_nvs()` [main/mimi.c:32-41]() function handles initialization and automatic recovery from corruption (e.g., `ESP_ERR_NVS_NO_FREE_PAGES` or `ESP_ERR_NVS_NEW_VERSION_FOUND`) [main/mimi.c:35-39]().

### SPIFFS Filesystem Mounting
The `init_spiffs()` [main/mimi.c:43-63]() function mounts the SPIFFS filesystem at `MIMI_SPIFFS_BASE` (`/spiffs`) [main/mimi_config.h:103](). This partition stores critical application data including `SOUL.md`, `USER.md`, and the `skills/` directory.

| Setting | Value | Source |
|---------|-------|--------|
| Base Path | `/spiffs` | [main/mimi_config.h:103]() |
| Max Files | 10 | [main/mimi.c:48]() |
| Format on Fail | true | [main/mimi.c:49]() |

**Sources:** [main/mimi.c:32-63](), [main/mimi_config.h:103-109]()

---

## Phase 2: Subsystem Initialization

Components are initialized in a specific order to satisfy dependencies. Each `*_init()` function prepares internal state and mutexes without spawning network tasks.

### Component Initialization Order

Title: Code Entity Initialization Map
```mermaid
graph TD
    subgraph "Foundation"
        MB["message_bus_init()"]
        MS["memory_store_init()"]
        SM["session_mgr_init()"]
    end
    
    subgraph "Logic"
        SL["skill_loader_init()"]
        TR["tool_registry_init()"]
        AL["agent_loop_init()"]
    end
    
    subgraph "Connectivity"
        WM["wifi_manager_init()"]
        HP["http_proxy_init()"]
        TB["telegram_bot_init()"]
        FB["feishu_bot_init()"]
        LP["llm_proxy_init()"]
    end

    MB --> MS
    MS --> SL
    SL --> AL
    WM --> HP
    HP --> LP
    LP --> AL
    TR --> AL
```

| Order | Function | Component | Role |
|-------|----------|-----------|------|
| 1 | `message_bus_init()` | Message Bus | Setup inbound/outbound queues [main/mimi.c:126]() |
| 2 | `memory_store_init()` | Memory Store | Init `MEMORY.md` access [main/mimi.c:127]() |
| 3 | `skill_loader_init()` | Skill Loader | Load skills from `/spiffs/skills/` [main/mimi.c:128]() |
| 4 | `session_mgr_init()` | Session Manager | Init chat history management [main/mimi.c:129]() |
| 5 | `wifi_manager_init()` | WiFi Manager | Load NVS credentials [main/mimi.c:130]() |
| 6 | `http_proxy_init()` | HTTP Proxy | Setup proxy configurations [main/mimi.c:131]() |
| 7 | `telegram_bot_init()` | Telegram | Load Bot Token [main/mimi.c:132]() |
| 8 | `feishu_bot_init()` | Feishu | Load App ID/Secret [main/mimi.c:133]() |
| 9 | `llm_proxy_init()` | LLM Proxy | Setup LLM provider and keys [main/mimi.c:134]() |
| 10 | `tool_registry_init()` | Tool Registry | Register available tools [main/mimi.c:135]() |
| 11 | `cron_service_init()` | Cron Service | Init scheduled tasks [main/mimi.c:136]() |
| 12 | `heartbeat_init()` | Heartbeat | Init proactive check service [main/mimi.c:137]() |
| 13 | `agent_loop_init()` | Agent Loop | Setup AI task structures [main/mimi.c:138]() |
| 14 | `serial_cli_init()` | Serial CLI | Starts CLI task immediately [main/mimi.c:141]() |

**Sources:** [main/mimi.c:126-141]()

---

## Phase 3: Network and Service Startup

### WiFi Onboarding Logic
If WiFi credentials are missing or connection fails within 30 seconds [main/mimi.c:150](), the system enters `WIFI_ONBOARD_MODE_CAPTIVE` via `wifi_onboard_start()` [main/mimi.c:162](). This blocks execution and restarts the chip upon successful configuration. If connected, it also starts a local admin portal in `WIFI_ONBOARD_MODE_ADMIN` [main/mimi.c:166]().

### Service Startup
Once connected, the system spawns the `outbound_dispatch_task` [main/mimi.c:172-176]() followed by network services:

1.  **Outbound Dispatcher**: Routes messages from the bus to specific channels (Telegram, Feishu, WS) [main/mimi.c:66-103]().
2.  **Agent Loop**: Starts the ReAct AI task on Core 1 [main/mimi.c:179]().
3.  **Bots**: Starts Telegram polling and Feishu long-connections [main/mimi.c:180-181]().
4.  **Automation**: Starts `cron_service` and `heartbeat` tasks [main/mimi.c:182-183]().
5.  **Gateway**: Starts the WebSocket server on port 18789 [main/mimi.c:184]().

**Sources:** [main/mimi.c:144-187](), [main/mimi_config.h:127]()

---

## Task Distribution and Priorities

MimiClaw utilizes the ESP32-S3 dual-core architecture to prevent network I/O from blocking AI reasoning.

| Task Name | Core | Priority | Stack Size | Source |
|-----------|------|----------|------------|--------|
| `outbound` | 0 | 5 | 12 KB | [main/mimi_config.h:98-100]() |
| `agent_loop`| 1 | 6 | 24 KB | [main/mimi_config.h:74-76]() |
| `tg_poll` | 0 | 5 | 12 KB | [main/mimi_config.h:58-60]() |
| `feishu_poll`| 0 | 5 | 12 KB | [main/mimi_config.h:66-68]() |
| `cli` | 0 | 3 | 4 KB | [main/mimi_config.h:131-133]() |

### Outbound Dispatch Task
The `outbound_dispatch_task` [main/mimi.c:66-103]() acts as the central router for all outgoing communication. It:
1.  Pops `mimi_msg_t` from the outbound queue [main/mimi.c:72]().
2.  Identifies the destination channel via `msg.channel` (e.g., `MIMI_CHAN_TELEGRAM`, `MIMI_CHAN_FEISHU`, `MIMI_CHAN_WEBSOCKET`) [main/mimi.c:76-95]().
3.  Calls the channel-specific send function (e.g., `telegram_send_message()`, `feishu_send_message()`, or `ws_server_send()`).
4.  Frees the dynamically allocated `msg.content` [main/mimi.c:101]().

**Sources:** [main/mimi.c:66-103](), [main/mimi_config.h:58-133]()

---

# Page: Message Bus Pattern

# Message Bus Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/mimi.c](main/mimi.c)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



The message bus is the central communication hub in MimiClaw, providing a decoupled architecture where communication channels (Telegram, Feishu, WebSocket, Serial CLI) and the AI agent exchange messages without direct dependencies. It implements a dual-queue pattern: inbound messages flow from channels to the agent, while outbound messages flow from the agent back to channels for delivery.

---

## Architecture Overview

The message bus uses two FreeRTOS queues to separate concerns and enable asynchronous communication between Core 0 (network I/O) and Core 1 (AI processing).

### System Data Flow

```mermaid
graph TB
    subgraph "Core 0 - Network & I/O Tasks"
        TG["telegram_bot_task<br/>(telegram_bot.c)"]
        FS["feishu_ws_task<br/>(feishu_bot.c)"]
        WS["ws_server handlers<br/>(ws_server.c)"]
        CLI["serial_cli handlers<br/>(serial_cli.c)"]
        CRON["cron_service<br/>(cron_service.c)"]
        DISPATCH["outbound_dispatch_task<br/>(mimi.c)"]
    end
    
    subgraph "Message Bus - bus/message_bus.c"
        INBOUND["s_inbound_queue<br/>(MIMI_BUS_QUEUE_LEN)"]
        OUTBOUND["s_outbound_queue<br/>(MIMI_BUS_QUEUE_LEN)"]
    end
    
    subgraph "Core 1 - AI Processing"
        AGENT["agent_loop_task<br/>(agent_loop.c)"]
    end
    
    TG -->|"message_bus_push_inbound()"| INBOUND
    FS -->|"message_bus_push_inbound()"| INBOUND
    WS -->|"message_bus_push_inbound()"| INBOUND
    CLI -->|"message_bus_push_inbound()"| INBOUND
    CRON -->|"message_bus_push_inbound()"| INBOUND
    
    INBOUND -->|"message_bus_pop_inbound()<br/>(blocking)"| AGENT
    
    AGENT -->|"message_bus_push_outbound()"| OUTBOUND
    
    OUTBOUND -->|"message_bus_pop_outbound()<br/>(blocking)"| DISPATCH
    
    DISPATCH -->|"telegram_send_message()"| TG_OUT["Telegram API"]
    DISPATCH -->|"feishu_send_message()"| FS_OUT["Feishu API"]
    DISPATCH -->|"ws_server_send()"| WS_OUT["WebSocket Clients"]
    DISPATCH -->|"ESP_LOGI()"| SYS_OUT["System Log"]
```

**Sources:** [main/bus/message_bus.c:8-14](), [main/mimi.c:66-103](), [main/bus/message_bus.h:7-12]()

---

## Message Structure: mimi_msg_t

The `mimi_msg_t` structure is the universal envelope for all text-based communication within the system.

| Field | Type | Purpose | Example Values |
|-------|------|---------|----------------|
| `channel` | `char[16]` | Routing identifier for the source/destination | `"telegram"`, `"feishu"`, `"websocket"`, `"system"` |
| `chat_id` | `char[96]` | Unique session or user ID for the channel | `"123456"`, `"ou_abc123"`, `"fd:5"` |
| `content` | `char*` | Heap-allocated message text | "Hello, Mimi!", "Searching the web..." |

**Channel Identifiers:**
- `MIMI_CHAN_TELEGRAM` ("telegram") [main/bus/message_bus.h:8-8]()
- `MIMI_CHAN_FEISHU` ("feishu") [main/bus/message_bus.h:9-9]()
- `MIMI_CHAN_WEBSOCKET` ("websocket") [main/bus/message_bus.h:10-10]()
- `MIMI_CHAN_CLI` ("cli") [main/bus/message_bus.h:11-11]()
- `MIMI_CHAN_SYSTEM` ("system") [main/bus/message_bus.h:12-12]()

**Memory Ownership:** The bus takes ownership of `msg->content` upon a successful push [main/bus/message_bus.h:28-28](). The caller must free the content if the push fails. The popping task is always responsible for calling `free()` on the content after processing [main/bus/message_bus.h:34-34]().

**Sources:** [main/bus/message_bus.h:15-19](), [main/bus/message_bus.h:27-48]()

---

## Inbound Message Flow

### Pushing to the Bus
Channels (Telegram, Feishu, etc.) or internal services (Cron) push messages to the inbound queue. The `message_bus_push_inbound` function uses a 1000ms timeout for the FreeRTOS queue send operation [main/bus/message_bus.c:27-27]().

**Example: Cron Service Injection**
The `cron_service` can inject scheduled messages into the inbound queue to trigger autonomous agent actions. Each `cron_job_t` stores the necessary routing information:
[main/cron/cron_service.h:21-23]()
```c
char message[256];     /* Message to inject into inbound queue */
char channel[16];      /* Reply channel (default "system") */
char chat_id[96];      /* Reply chat_id/open_id (default "cron") */
```

### Consuming from the Bus
The `agent_loop_task` (on Core 1) typically calls `message_bus_pop_inbound` with `UINT32_MAX` (`portMAX_DELAY`) to block indefinitely until a message arrives [main/bus/message_bus.c:36-36]().

**Sources:** [main/bus/message_bus.c:25-41](), [main/cron/cron_service.h:21-23]()

---

## Outbound Message Flow

### The Dispatcher Task
The `outbound_dispatch_task` is the central router for responses. It runs on Core 0 to handle network-intensive I/O without interrupting the AI agent on Core 1 [main/mimi.c:66-103]().

```mermaid
graph TD
    subgraph "mimi.c: outbound_dispatch_task"
        POP["message_bus_pop_outbound()"]
        ROUTE{"Match msg.channel"}
        
        T_SEND["telegram_send_message()"]
        F_SEND["feishu_send_message()"]
        W_SEND["ws_server_send()"]
        S_LOG["ESP_LOGI(System)"]
        
        FREE["free(msg.content)"]
    end

    POP --> ROUTE
    ROUTE -->|"telegram"| T_SEND
    ROUTE -->|"feishu"| F_SEND
    ROUTE -->|"websocket"| W_SEND
    ROUTE -->|"system"| S_LOG
    
    T_SEND --> FREE
    F_SEND --> FREE
    W_SEND --> FREE
    S_LOG --> FREE
    FREE --> POP
```

**Implementation Details:**
- **Telegram:** Calls `telegram_send_message(msg.chat_id, msg.content)` [main/mimi.c:77-77]().
- **Feishu:** Calls `feishu_send_message(msg.chat_id, msg.content)` [main/mimi.c:84-84]().
- **WebSocket:** Calls `ws_server_send(msg.chat_id, msg.content)` [main/mimi.c:91-91]().
- **System:** Logs the message content to the serial console [main/mimi.c:96-96]().

**Sources:** [main/mimi.c:66-103]()

---

## Initialization and Task Management

The message bus must be initialized before any tasks attempt to use it. This occurs during the initialization phase of `app_main` [main/mimi.c:126-126]().

```c
ESP_ERROR_CHECK(message_bus_init());
```

The dispatcher task is created with specific stack and priority settings defined in the system configuration:
[main/mimi.c:172-176]():
```c
ESP_ERROR_CHECK((xTaskCreatePinnedToCore(
    outbound_dispatch_task, "outbound",
    MIMI_OUTBOUND_STACK, NULL,
    MIMI_OUTBOUND_PRIO, NULL, MIMI_OUTBOUND_CORE) == pdPASS)
    ? ESP_OK : ESP_FAIL);
```

**Queue Sizing:**
The queues are created with a depth defined by `MIMI_BUS_QUEUE_LEN` [main/bus/message_bus.c:13-14](). If a queue becomes full, `message_bus_push_*` will log a warning and return `ESP_ERR_NO_MEM` [main/bus/message_bus.c:28-29]().

**Sources:** [main/mimi.c:126-176](), [main/bus/message_bus.c:11-23]()

---

# Page: Dual-Core Task Distribution

# Dual-Core Task Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/mimi.c](main/mimi.c)
- [main/mimi_config.h](main/mimi_config.h)

</details>



## Purpose and Scope

This document explains how MimiClaw distributes workload across the ESP32-S3's dual cores to achieve concurrent network I/O and AI processing. It details the FreeRTOS task pinning strategy, priority assignments, stack allocations, and coordination mechanisms that enable Core 0 to handle all network operations while Core 1 focuses exclusively on AI agent processing.

For the message bus architecture that enables inter-core communication, see [3.2 Message Bus Pattern](). For memory allocation strategies across cores, see [3.4 Memory Architecture]().

---

## Core Assignment Strategy

MimiClaw implements a strict functional partitioning model where each core handles a distinct responsibility domain:

| Core | Responsibility | Tasks | Rationale |
|------|----------------|-------|-----------|
| **Core 0** | Network I/O & Dispatch | `tg_poll`, `feishu_poll`, `outbound`, `ws_server`, `serial_cli` | Isolates blocking network operations and I/O-bound work from AI processing. |
| **Core 1** | AI Processing | `agent_loop` (ReAct pattern) | Dedicates maximum CPU time to LLM interaction, tool execution, and context assembly. |

This separation ensures that network latency (Telegram long-polling with 30-second timeouts, LLM API calls) never blocks AI reasoning, and conversely, expensive AI operations (JSON parsing, context building, tool execution) never delay message dispatch.

**Sources:** [main/mimi_config.h:58-68](), [main/mimi_config.h:74-76](), [main/mimi_config.h:98-100]()

---

## Task Inventory

### Diagram: Task Distribution and Priorities

```mermaid
graph TB
    subgraph Core0["Core 0 - Network I/O"]
        TG["tg_poll<br/>Priority: 5<br/>Stack: 12KB<br/>Core: 0"]
        FS["feishu_poll<br/>Priority: 5<br/>Stack: 12KB<br/>Core: 0"]
        OUTBOUND["outbound_dispatch_task<br/>Priority: 5<br/>Stack: 12KB<br/>Core: 0"]
        CLI["serial_cli_task<br/>Priority: 3<br/>Stack: 4KB<br/>Core: 0"]
        WS["ws_server tasks<br/>Priority: varies<br/>Core: 0"]
    end
    
    subgraph Core1["Core 1 - AI Processing"]
        AGENT["agent_loop_task<br/>Priority: 6 (HIGHEST)<br/>Stack: 24KB<br/>Core: 1"]
    end
    
    subgraph Bus["Message Bus (Shared)"]
        INBOUND["inbound_queue<br/>MIMI_BUS_QUEUE_LEN: 16"]
        OUTBOUND_Q["outbound_queue<br/>MIMI_BUS_QUEUE_LEN: 16"]
    end
    
    TG -->|"message_bus_push_inbound"| INBOUND
    FS -->|"message_bus_push_inbound"| INBOUND
    WS -->|"message_bus_push_inbound"| INBOUND
    CLI -->|"message_bus_push_inbound"| INBOUND
    
    INBOUND -->|"message_bus_pop_inbound"| AGENT
    
    AGENT -->|"message_bus_push_outbound"| OUTBOUND_Q
    
    OUTBOUND_Q -->|"message_bus_pop_outbound"| OUTBOUND
    
    OUTBOUND -->|"dispatch"| TG
    OUTBOUND -->|"dispatch"| FS
    OUTBOUND -->|"dispatch"| WS
```

**Task Priority Hierarchy:**

1.  **Priority 6:** `agent_loop_task` (Core 1) - Highest priority ensures AI processing gets maximum CPU time [main/mimi_config.h:75-76]().
2.  **Priority 5:** `tg_poll`, `feishu_poll`, `outbound` (Core 0) - Network I/O tasks at equal priority [main/mimi_config.h:59-60](), [main/mimi_config.h:67-68](), [main/mimi_config.h:99-100]().
3.  **Priority 3:** `serial_cli` (Core 0) - Lower priority for debug interface [main/mimi_config.h:132-133]().

The priority scheme guarantees the agent always runs when ready, while network tasks share Core 0 time fairly. The CLI runs at lowest priority to ensure it never disrupts message processing.

**Sources:** [main/mimi_config.h:58-133](), [main/mimi.c:172-184]()

---

## Task Stack Allocations

### Stack Size Configuration

```c
/* Core 0 Tasks */
#define MIMI_TG_POLL_STACK       (12 * 1024)  // 12KB - Telegram polling
#define MIMI_FEISHU_POLL_STACK   (12 * 1024)  // 12KB - Feishu polling
#define MIMI_OUTBOUND_STACK      (12 * 1024)  // 12KB - Outbound dispatch
#define MIMI_CLI_STACK           (4 * 1024)   // 4KB  - Serial CLI

/* Core 1 Tasks */
#define MIMI_AGENT_STACK         (24 * 1024)  // 24KB - Agent loop (largest)
```

**Rationale for Stack Sizing:**

| Task | Stack | Justification |
|------|-------|---------------|
| `agent_loop_task` | 24KB | Largest allocation due to deep call stacks during context assembly (16KB buffer), JSON parsing, and tool execution [main/mimi_config.h:74](), [main/mimi_config.h:110](). |
| `tg_poll` / `feishu_poll` | 12KB | HTTP client stack frames, TLS overhead, and parsing large JSON updates [main/mimi_config.h:58](), [main/mimi_config.h:66](). |
| `outbound` | 12KB | HTTP POST operations and API calls for Telegram/Feishu [main/mimi_config.h:98](). |
| `serial_cli` | 4KB | Minimal stack for line buffering and command dispatch [main/mimi_config.h:131](). |

The agent's 24KB stack is the critical resource—it must handle context builder allocations [main/mimi_config.h:110](), cJSON parsing of LLM responses, and tool registry execution which may involve further network or file I/O calls.

**Sources:** [main/mimi_config.h:58-131](), [main/mimi.c:172-176]()

---

## Task Creation Sequence

### Diagram: Initialization and Task Spawning from app_main

```mermaid
sequenceDiagram
    participant Main as app_main (startup)
    participant Core0 as Core 0 Scheduler
    participant Core1 as Core 1 Scheduler
    participant Agent as agent_loop_task
    participant TG as tg_poll
    participant OUT as outbound_dispatch_task
    participant CLI as serial_cli
    
    Note over Main: Phase 1: Infrastructure Init
    Main->>Main: init_nvs()
    Main->>Main: init_spiffs()
    Main->>Main: message_bus_init()
    
    Note over Main: Phase 2: CLI Start
    Main->>Core0: serial_cli_init()
    activate CLI
    
    Note over Main: Phase 3: WiFi Start
    Main->>Main: wifi_manager_start()
    
    Note over Main: Phase 4: Network Task Creation
    Main->>Core0: xTaskCreatePinnedToCore(outbound_dispatch_task, CORE=0)
    activate OUT
    Main->>Core1: agent_loop_start()
    activate Agent
    Main->>Core0: telegram_bot_start()
    activate TG
    Main->>Core0: feishu_bot_start()
    
    Note over Agent,TG: Concurrent Processing Active
```

**Key Ordering Decisions:**

1.  **Serial CLI starts early** [main/mimi.c:141](): Initialized before WiFi connection so debug access is available even if network fails or requires manual configuration.
2.  **Outbound dispatcher starts first** [main/mimi.c:171-176](): Critical to prevent message loss if the agent processes a message and pushes a response before the dispatcher is ready to route it.
3.  **Agent and Channels start last** [main/mimi.c:179-181](): Ensures the processing infrastructure is fully ready before incoming messages from Telegram or Feishu are accepted.

**Sources:** [main/mimi.c:105-190]()

---

## Task Creation Code Patterns

### Core Pinning with xTaskCreatePinnedToCore

MimiClaw enforces strict core affinity to avoid task migration overhead and ensure predictable performance for the AI agent loop.

```c
/* Example: Outbound dispatcher pinned to Core 0 [main/mimi.c:172-176] */
ESP_ERROR_CHECK((xTaskCreatePinnedToCore(
    outbound_dispatch_task,           // Task function
    "outbound",                        // Name
    MIMI_OUTBOUND_STACK,              // Stack size (12KB)
    NULL,                             // Task parameters
    MIMI_OUTBOUND_PRIO,               // Priority (5)
    NULL,                             // Task handle
    MIMI_OUTBOUND_CORE                // Core affinity (0)
) == pdPASS) ? ESP_OK : ESP_FAIL);
```

The pinning constants are centralized in `mimi_config.h`:

*   `MIMI_TG_POLL_CORE`: 0 [main/mimi_config.h:60]()
*   `MIMI_FEISHU_POLL_CORE`: 0 [main/mimi_config.h:68]()
*   `MIMI_AGENT_CORE`: 1 [main/mimi_config.h:76]()
*   `MIMI_OUTBOUND_CORE`: 0 [main/mimi_config.h:100]()
*   `MIMI_CLI_CORE`: 0 [main/mimi_config.h:133]()

**Sources:** [main/mimi.c:172-176](), [main/mimi_config.h:60-133]()

---

## Inter-Core Communication

### Message Bus as Synchronization Primitive

The message bus queues act as the sole synchronization mechanism between cores. The agent (Core 1) and dispatcher (Core 0) block on their respective queues, entering a `BLOCKED` state when no work is available.

| Operation | Caller | Core | Blocking Behavior |
|-----------|--------|------|-------------------|
| `message_bus_pop_outbound()` | Outbound dispatcher | 0 | Infinite block (UINT32_MAX) [main/mimi.c:72]() |
| `message_bus_pop_inbound()` | Agent loop | 1 | Blocking wait for new messages |

The `outbound_dispatch_task` routes messages back to the correct source channel based on the `mimi_msg_t.channel` field:

```c
/* Logic in outbound_dispatch_task [main/mimi.c:76-94] */
if (strcmp(msg.channel, MIMI_CHAN_TELEGRAM) == 0) {
    telegram_send_message(msg.chat_id, msg.content);
} else if (strcmp(msg.channel, MIMI_CHAN_FEISHU) == 0) {
    feishu_send_message(msg.chat_id, msg.content);
} else if (strcmp(msg.channel, MIMI_CHAN_WEBSOCKET) == 0) {
    ws_server_send(msg.chat_id, msg.content);
}
```

**Sources:** [main/mimi.c:66-103](), [main/mimi_config.h:96-101]()

---

## Summary of Task Layout

| Task | Core | Priority | Stack | Description |
|------|------|----------|-------|-------------|
| `tg_poll` | 0 | 5 | 12 KB | Telegram long polling (30s timeout) [main/mimi_config.h:58-60]() |
| `feishu_poll`| 0 | 5 | 12 KB | Feishu bot interface [main/mimi_config.h:66-68]() |
| `agent_loop` | 1 | 6 | 24 KB | Message processing + AI ReAct loop [main/mimi_config.h:74-76]() |
| `outbound` | 0 | 5 | 12 KB | Dispatch responses to external channels [main/mimi_config.h:98-100]() |
| `serial_cli` | 0 | 3 | 4 KB | Local USB serial command interface [main/mimi_config.h:131-133]() |

**Sources:** [main/mimi_config.h:58-133](), [main/mimi.c:172-184]()

---

# Page: Memory Architecture

# Memory Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [main/mimi_config.h](main/mimi_config.h)
- [partitions.csv](partitions.csv)
- [sdkconfig.defaults.esp32s3](sdkconfig.defaults.esp32s3)

</details>



This page documents MimiClaw's memory allocation strategy for the ESP32-S3 platform, which utilizes distinct internal DRAM and external PSRAM regions. It covers buffer sizing, heap capabilities API usage, task stack allocation, and memory management patterns for constrained environments.

## Hardware Memory Configuration

The ESP32-S3 provides two distinct memory regions with different performance characteristics, configured via `sdkconfig.defaults.esp32s3` [sdkconfig.defaults.esp32s3:1-15]().

### Internal DRAM (Dynamic RAM)
- **Access speed**: Fast (single-cycle).
- **Capacity**: ~400KB usable.
- **Usage**: Task stacks, interrupt handlers, and DMA buffers.
- **Optimization**: WiFi static and dynamic RX buffers are minimized to preserve DRAM [sdkconfig.defaults.esp32s3:20-22]().

### External PSRAM (Pseudo-Static RAM)
- **Access speed**: Slower (SPI/Octal interface).
- **Capacity**: 8MB (Octal) [sdkconfig.defaults.esp32s3:11-14]().
- **Usage**: Large buffers for system prompts, LLM responses, and tool outputs.
- **Strategy**: Allocations over 2048 bytes are automatically routed to PSRAM via `CONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL=2048` [sdkconfig.defaults.esp32s3:15]().

**Sources**: [sdkconfig.defaults.esp32s3:11-22]()

## Flash Partition Layout

MimiClaw uses a custom partition table defined in `partitions.csv` to manage 16MB of flash storage [sdkconfig.defaults.esp32s3:5-36]().

| Name | Type | SubType | Offset | Size | Purpose |
|------|------|---------|--------|------|---------|
| `nvs` | data | nvs | 0x9000 | 24KB | WiFi/API credentials and config [main/mimi_config.h:135-142]() |
| `otadata`| data | ota | 0xF000 | 8KB | OTA selection state [partitions.csv:3]() |
| `ota_0` | app | ota_0 | 0x20000 | 2MB | Primary firmware slot [partitions.csv:5]() |
| `ota_1` | app | ota_1 | 0x220000| 2MB | Secondary firmware slot (OTA) [partitions.csv:6]() |
| `spiffs` | data | spiffs | 0x420000| 11.8MB | Filesystem for /memory, /skills, /sessions [partitions.csv:7]() |
| `coredump`| data | coredump| 0xFF0000| 64KB | Debugging crash logs [partitions.csv:8]() |

**Sources**: [partitions.csv:1-9](), [main/mimi_config.h:135-142](), [.github/workflows/release.yml:32-41]()

## Heap Capabilities and Allocation Strategy

MimiClaw explicitly controls memory placement using the ESP-IDF `heap_caps` API to balance speed and capacity.

### Buffer Allocation Flow

The following diagram maps high-level data requirements to specific memory regions and the code entities responsible for managing them.

```mermaid
graph TD
    subgraph "DRAM_Internal_Memory"
        Stack["Task Stacks<br/>(xTaskCreatePinnedToCore)"]
        SmallBuf["Small Strings<br/>(cJSON objects)"]
    end

    subgraph "PSRAM_External_8MB"
        SysPrompt["system_prompt<br/>(MIMI_CONTEXT_BUF_SIZE)"]
        History["history_json<br/>(MIMI_AGENT_MAX_HISTORY)"]
        ToolOut["tool_output<br/>(heap_caps_calloc)"]
        StreamBuf["MIMI_LLM_STREAM_BUF_SIZE<br/>(32KB+)"]
    end

    AgentLoop["agent_loop_task"] -->|"MALLOC_CAP_SPIRAM"| SysPrompt
    AgentLoop -->|"session_get_history_json"| History
    
    LLMProxy["llm_proxy_stream_request"] -->|"MALLOC_CAP_SPIRAM"| StreamBuf
    
    FreeRTOS["vTaskStartScheduler"] -->|"Allocates"| Stack
```

**Sources**: [main/mimi_config.h:74-110](), [sdkconfig.defaults.esp32s3:15]()

### Large Buffer Management

1.  **System Prompt Buffer**: A buffer of size `MIMI_CONTEXT_BUF_SIZE` (16KB) is utilized for building the agent's context [main/mimi_config.h:110](). This is typically allocated in PSRAM due to the 2048-byte threshold [sdkconfig.defaults.esp32s3:15]().
2.  **LLM Stream Buffer**: Defined by `MIMI_LLM_STREAM_BUF_SIZE` (32KB), this buffer handles incoming chunks from the LLM provider [main/mimi_config.h:92]().
3.  **TLS Buffers**: MBEDTLS is configured to use external memory for its internal structures and dynamic free of config data to save DRAM [sdkconfig.defaults.esp32s3:26-27](). Input content length is set to 16KB to accommodate full TLS frames [sdkconfig.defaults.esp32s3:28]().

**Sources**: [main/mimi_config.h:92-110](), [sdkconfig.defaults.esp32s3:15-29]()

## Task Stack Allocation

Task stacks reside in DRAM. MimiClaw defines specific stack sizes for different system components to ensure stability while minimizing DRAM usage.

### Stack Sizes by Component

| Task Name | Stack Size | Priority | Core | Configuration Symbol |
|-----------|------------|----------|------|----------------------|
| Agent Loop| 24KB | 6 | 1 | `MIMI_AGENT_STACK` [main/mimi_config.h:74-76]() |
| TG Poll | 12KB | 5 | 0 | `MIMI_TG_POLL_STACK` [main/mimi_config.h:58-60]() |
| Feishu Poll| 12KB | 5 | 0 | `MIMI_FEISHU_POLL_STACK` [main/mimi_config.h:66-68]() |
| Outbound | 12KB | 5 | 0 | `MIMI_OUTBOUND_STACK` [main/mimi_config.h:98-100]() |
| CLI | 4KB | 3 | 0 | `MIMI_CLI_STACK` [main/mimi_config.h:131-133]() |
| Onboarding| 4KB | - | - | `MIMI_ONBOARD_DNS_STACK` [main/mimi_config.h:161]() |

**Sources**: [main/mimi_config.h:58-161]()

## Context Building Data Flow

The context builder assembles the system prompt by reading files from the SPIFFS partition into memory.

```mermaid
graph LR
    subgraph "SPIFFS_Partition"
        SOUL["MIMI_SOUL_FILE"]
        USER["MIMI_USER_FILE"]
        MEM["MIMI_MEMORY_FILE"]
        SKILLS["MIMI_SKILLS_PREFIX"]
    end

    subgraph "Memory_Buffers"
        PSRAM_Buf["System Context Buffer<br/>(PSRAM)"]
    end

    SOUL -->|"File Read"| PSRAM_Buf
    USER -->|"File Read"| PSRAM_Buf
    MEM -->|"File Read"| PSRAM_Buf
    SKILLS -->|"File Read"| PSRAM_Buf
```

**Sources**: [main/mimi_config.h:103-124](), [partitions.csv:7]()

## Network Memory Optimization

To maintain a small DRAM footprint while supporting complex networking (WiFi + TLS + WebSockets), the following optimizations are applied in `sdkconfig.defaults.esp32s3`:

- **WiFi Buffers**: Static RX buffers are limited to 3, and dynamic buffers to 6 [sdkconfig.defaults.esp32s3:20-21]().
- **TCP/IP**: The `LWIP_TCPIP_RECVMBOX_SIZE` is set to 16 to balance memory and throughput [sdkconfig.defaults.esp32s3:23]().
- **WebSocket Support**: Enabled via `CONFIG_HTTPD_WS_SUPPORT` for the Feishu and Gateway interfaces [sdkconfig.defaults.esp32s3:31-32]().

**Sources**: [sdkconfig.defaults.esp32s3:19-32]()

---

# Page: Component Structure

# Component Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main/CMakeLists.txt](main/CMakeLists.txt)
- [main/channels/feishu/feishu_bot.c](main/channels/feishu/feishu_bot.c)
- [main/idf_component.yml](main/idf_component.yml)
- [main/tools/tool_files.c](main/tools/tool_files.c)
- [main/tools/tool_files.h](main/tools/tool_files.h)

</details>



This page maps the modular architecture of MimiClaw, detailing how the message bus, AI agent, memory systems, and communication channels interact within the ESP32-S3 environment.

---

## Modular Architecture Overview

MimiClaw is built as a set of decoupled modules coordinated by a central message bus. The system distinguishes between **I/O Bound** tasks (Channels, Network, CLI) and **CPU/Logic Bound** tasks (Agent Loop, LLM Proxy).

**System Component Map**

```mermaid
graph TD
    subgraph "External World"
        TG["Telegram API"]
        FS["Feishu API"]
        WS["WebSocket Client"]
        User["User (Serial)"]
    end

    subgraph "Core 0: I/O & Dispatch"
        direction TB
        tg_bot["telegram_bot.c"]
        fs_bot["feishu_bot.c"]
        ws_srv["ws_server.c"]
        ser_cli["serial_cli.c"]
        out_disp["outbound_dispatch_task"]
    end

    subgraph "Message Bus"
        in_q[("Inbound Queue")]
        out_q[("Outbound Queue")]
    end

    subgraph "Core 1: AI Logic"
        agent["agent_loop.c"]
        ctx["context_builder.c"]
        llm["llm_proxy.c"]
        tools["tool_registry.c"]
    end

    subgraph "Storage (SPIFFS/NVS)"
        mem["memory_store.c"]
        sess["session_mgr.c"]
        skills["skill_loader.c"]
    end

    TG <--> tg_bot
    FS <--> fs_bot
    WS <--> ws_srv
    User <--> ser_cli

    tg_bot & fs_bot & ws_srv & ser_cli --> in_q
    in_q --> agent
    agent --> ctx & llm & tools
    ctx & agent --> mem & sess & skills
    agent --> out_q
    out_q --> out_disp
    out_disp --> tg_bot & fs_bot & ws_srv & ser_cli
```

Sources: [main/CMakeLists.txt:1-33](), [main/mimi.c:105-190]()

---

## Message Bus Pattern

The `message_bus` is the primary integration point. It uses FreeRTOS queues to pass `mimi_msg_t` structures between the asynchronous communication channels and the synchronous agent loop.

### Data Structure: `mimi_msg_t`
The message structure encapsulates the routing information and payload:
- `channel`: String identifier (e.g., `"telegram"`, `"feishu"`, `"websocket"`, `"system"`).
- `chat_id`: Unique identifier for the conversation session.
- `content`: Heap-allocated string containing the message text.

### Implementation Details
- **Inbound Queue**: Buffers messages from all channels for the agent to process sequentially.
- **Outbound Queue**: Buffers responses from the agent for the `outbound_dispatch_task`.
- **Dispatch Logic**: The `outbound_dispatch_task` in `mimi.c` performs string comparison on the `msg.channel` field to route messages to the correct sender function (e.g., `telegram_send_message` or `feishu_send_message`).

Sources: [main/bus/message_bus.c:1-50](), [main/mimi.c:66-103]()

---

## AI Agent & Context Subsystem

The Agent subsystem is responsible for the ReAct (Reasoning + Acting) loop. It lives on **Core 1** to ensure LLM processing and JSON parsing do not block network keep-alives or UI responsiveness on Core 0.

### Key Components

| Component | File | Role |
|---|---|---|
| **Agent Loop** | `agent_loop.c` | Orchestrates the ReAct cycle (up to 10 iterations). Pops from Inbound Queue, pushes to Outbound. |
| **Context Builder** | `context_builder.c` | Aggregates `SOUL.md`, `USER.md`, `MEMORY.md`, and recent session history into a system prompt. |
| **LLM Proxy** | `llm_proxy.c` | Abstraction for LLM Providers. Handles HTTPS requests and JSON parsing of tool calls. |
| **Tool Registry** | `tool_registry.c` | Central registry for agent capabilities. Generates JSON schemas for the LLM and routes calls to tool implementations. |

**Agent Logic Flow (Natural Language to Code Entities)**

```mermaid
sequenceDiagram
    participant B as "message_bus.c"
    participant A as "agent_loop.c"
    participant C as "context_builder.c"
    participant L as "llm_proxy.c"
    participant T as "tool_registry.c"

    B->>A: "pop mimi_msg_t"
    A->>C: "build_context()"
    C-->>A: "System Prompt + History"
    loop "ReAct Loop (Max 10)"
        A->>L: "llm_chat_tools()"
        L-->>A: "llm_response_t (Text/Tool Calls)"
        alt "is tool_use"
            A->>T: "tool_registry_execute()"
            T-->>A: "tool_result string"
        else "is end_turn"
            A->>B: "push outbound mimi_msg_t"
        end
    end
```

Sources: [main/agent/agent_loop.c:1-150](), [main/agent/context_builder.c:1-100](), [main/llm/llm_proxy.c:1-120](), [main/tools/tool_registry.c:1-80]()

---

## Communication Channels

Channels are modular drivers that translate external protocols into the internal `mimi_msg_t` format.

- **Telegram Bot** (`telegram_bot.c`): Uses HTTPS long-polling to receive updates and `sendMessage` for replies.
- **Feishu Bot** (`feishu_bot.c`): Uses a WebSocket long-connection for receiving events and a REST API for replies. Implements Protobuf frame parsing for the Feishu WS protocol via `pb_parse_frame`. [main/channels/feishu/feishu_bot.c:189-230]()
- **WebSocket Gateway** (`ws_server.c`): A local LAN server on port 18789 allowing direct interaction via JSON frames.
- **Serial CLI** (`serial_cli.c`): Provides a REPL for system maintenance and manual message injection.

Sources: [main/channels/feishu/feishu_bot.c:1-250](), [main/channels/telegram/telegram_bot.c:1-100](), [main/gateway/ws_server.c:1-50](), [main/cli/serial_cli.c:1-100]()

---

## Memory & Storage Structure

The system uses a tiered storage approach across NVS (Non-Volatile Storage) and SPIFFS (Flash Filesystem).

### Storage Hierarchy

| Component | File | Location | Content |
|---|---|---|---|
| **NVS Flash** | `nvs_flash.h` | Partition: `nvs` | WiFi credentials, API keys, Model settings. |
| **Memory Store** | `memory_store.c` | `/spiffs/memory/` | `MEMORY.md` (Long-term), `YYYY-MM-DD.md` (Daily notes). |
| **Session Mgr** | `session_mgr.c` | `/spiffs/sessions/` | `tg_<id>.jsonl` (Chat history, max 20 msgs). |
| **File Tools** | `tool_files.c` | `/spiffs/` | Provides `read_file`, `write_file`, `edit_file`, and `list_dir` to the Agent. |

**File System Interaction (Natural Language to Code Entities)**

```mermaid
graph LR
    subgraph "Agent Tool Calls"
        A["agent_loop.c"] -- "JSON Request" --> TR["tool_registry.c"]
    end
    
    subgraph "File System Operations"
        TR -- "tool_read_file_execute" --> TF["tool_files.c"]
        TR -- "tool_write_file_execute" --> TF
        TF -- "fopen/fwrite" --> SP["SPIFFS Partition"]
    end
    
    subgraph "Memory Logic"
        MS["memory_store.c"] -- "daily notes" --> SP
        SM["session_mgr.c"] -- "jsonl history" --> SP
    end
```

Sources: [main/tools/tool_files.c:35-114](), [main/memory/session_mgr.c:1-80](), [main/memory/memory_store.c:1-50](), [main/mimi.c:32-63]()

---

# Page: Communication Channels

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

# Page: Telegram Bot Interface

# Telegram Bot Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/channels/telegram/telegram_bot.c](main/channels/telegram/telegram_bot.c)
- [main/channels/telegram/telegram_bot.h](main/channels/telegram/telegram_bot.h)

</details>



This page documents the Telegram Bot communication channel, which provides the primary user interface for MimiClaw. It covers the bot's architecture, long polling mechanism, message handling, and configuration management.

## Overview

The Telegram Bot Interface enables users to interact with MimiClaw through Telegram messaging. It implements a long polling mechanism to fetch updates from the Telegram Bot API, normalizes incoming messages into the internal `mimi_msg_t` format, and delivers responses back to users. The bot runs as a dedicated FreeRTOS task on ESP32 Core 0, handling network I/O independently from the AI processing pipeline on Core 1.

**Sources:** [main/channels/telegram/telegram_bot.c:1-16](), [main/mimi_config.h:55-60]()

## System Integration

The Telegram bot operates as a communication channel that interfaces with the central Message Bus. This decouples network I/O from the AI agent's logic.

### Telegram Interface Architecture
```mermaid
graph TB
    subgraph "External"
        USER["User Telegram App"]
        TG_API["api.telegram.org"]
    end
    
    subgraph "ESP32-S3 Core 0 (I/O)"
        TG_TASK["tg_bot_task (telegram_bot.c)"]
        HTTP_CLI["esp_http_client_perform()"]
        PROXY["proxy_conn_open() (http_proxy.c)"]
    end
    
    subgraph "Message Infrastructure"
        MSG_BUS["message_bus_push_inbound() (message_bus.c)"]
    end
    
    subgraph "ESP32-S3 Core 1 (AI)"
        AGENT["agent_loop_task (agent_loop.c)"]
    end
    
    USER <--> TG_API
    TG_API <-->|"Long Polling (getUpdates)"| TG_TASK
    TG_TASK -->|"mimi_msg_t"| MSG_BUS
    MSG_BUS -->|"mimi_msg_t"| AGENT
    AGENT -->|"mimi_msg_t"| MSG_BUS
    MSG_BUS -->|"mimi_msg_t"| TG_TASK
    TG_TASK -->|"sendMessage"| TG_API
```

**Sources:** [main/channels/telegram/telegram_bot.c:132-136](), [main/channels/telegram/telegram_bot.c:199-233](), [main/mimi_config.h:58-60,74-76,98-100]()

## Configuration and Setup

The Telegram bot uses a hierarchical configuration system: build-time secrets and runtime NVS overrides.

### Configuration Parameters

| Parameter | Build-Time Constant | NVS Namespace | NVS Key | Purpose |
|-----------|-------------------|---------------|---------|---------|
| Bot Token | `MIMI_SECRET_TG_TOKEN` | `tg_config` | `bot_token` | Authentication with Telegram API |
| Update Offset | N/A | `MIMI_NVS_TG` | `update_offset` | Tracks last processed message ID |

### Initialization Flow
1.  **`telegram_bot_init()`**: Initializes the bot state and prepares the environment [main/channels/telegram/telegram_bot.h:8]().
2.  **`telegram_bot_start()`**: Spawns the polling task on Core 0 with the stack size defined by `MIMI_TG_POLL_STACK` [main/channels/telegram/telegram_bot.h:13](), [main/mimi_config.h:58-60]().
3.  **`telegram_set_token()`**: Allows runtime updates to the bot token, persisting it to NVS [main/channels/telegram/telegram_bot.h:26]().
4.  **Offset Recovery**: The system attempts to load `TG_OFFSET_NVS_KEY` from the `MIMI_NVS_TG` namespace to resume message processing without duplicates [main/channels/telegram/telegram_bot.c:23,95-107]().

**Sources:** [main/channels/telegram/telegram_bot.c:18-23,95-107](), [main/channels/telegram/telegram_bot.h:5-27](), [main/mimi_config.h:58-60,137,146]()

## Message Handling

### Long Polling Mechanism
The bot uses `getUpdates` with a configurable timeout (`MIMI_TG_POLL_TIMEOUT_S`) [main/mimi_config.h:56](). It supports two connection paths:
*   **Direct**: Uses `esp_http_client` via `tg_api_call_direct` with the ESP-IDF certificate bundle [main/channels/telegram/telegram_bot.c:199-243]().
*   **Proxy**: If a proxy is configured, it uses `tg_api_call_via_proxy` which implements manual HTTP over a CONNECT tunnel via `proxy_conn_open` [main/channels/telegram/telegram_bot.c:132-195]().

### Data Flow: Inbound to Outbound
```mermaid
sequenceDiagram
    participant TG as api.telegram.org
    participant BOT as tg_bot_task
    participant BUS as message_bus.c
    participant AGENT as agent_loop_task

    Note over BOT: Long Polling Loop
    BOT->>TG: GET /getUpdates?offset=s_update_offset
    TG-->>BOT: JSON Updates Array
    
    loop For each update
        BOT->>BOT: cJSON_Parse()
        BOT->>BUS: message_bus_push_inbound(mimi_msg_t)
    end

    Note over BUS, AGENT: Agent processes and generates response
    
    AGENT->>BUS: message_bus_push_outbound(mimi_msg_t)
    
    Note over BOT: Outbound Dispatcher
    BUS->>BOT: message_bus_pop_outbound()
    BOT->>TG: telegram_send_message()
```

**Sources:** [main/channels/telegram/telegram_bot.c:132-155](), [main/channels/telegram/telegram_bot.c:201-231](), [main/channels/telegram/telegram_bot.h:21]()

### Deduplication and Offset Persistence
To prevent processing the same message multiple times (e.g., after a crash or network retry), the bot implements:
1.  **In-Memory Cache**: A hash-based cache `s_seen_msg_keys` of size `TG_DEDUP_CACHE_SIZE` (64) using the `fnv1a64` algorithm to track recent message IDs [main/channels/telegram/telegram_bot.c:24-30,38-71]().
2.  **NVS Persistence**: The `s_update_offset` is saved to NVS via `save_update_offset_if_needed`. To minimize flash wear, it only commits every 10 updates (`TG_OFFSET_SAVE_STEP`) or every 5 seconds (`TG_OFFSET_SAVE_INTERVAL_US`) [main/channels/telegram/telegram_bot.c:23-26,73-107]().

**Sources:** [main/channels/telegram/telegram_bot.c:23-71,73-107]()

## Card UI Features

MimiClaw includes a "Card UI" feature for Telegram, designed to highlight specific system statuses or agent responses.

*   **`MIMI_TG_CARD_SHOW_MS`**: Controls the duration a card-style message is emphasized (default 3000ms) [main/mimi_config.h:61]().
*   **`MIMI_TG_CARD_BODY_SCALE`**: A scaling factor for card content rendering (default 3) [main/mimi_config.h:62]().

## Implementation Details

### Task Constraints
*   **Core Affinity**: Core 0 (to avoid interference with AI inference on Core 1) [main/mimi_config.h:60]().
*   **Stack Size**: 12 KB (`MIMI_TG_POLL_STACK`) [main/mimi_config.h:58]().
*   **Priority**: 5 (`MIMI_TG_POLL_PRIO`) [main/mimi_config.h:59]().

### Message Splitting
Telegram has a 4096-character limit per message. The `telegram_send_message` function automatically splits messages longer than `MIMI_TG_MAX_MSG_LEN` (4000 chars) to ensure full delivery of long AI responses [main/channels/telegram/telegram_bot.h:17,21](), [main/mimi_config.h:57]().

**Sources:** [main/channels/telegram/telegram_bot.c:1-243](), [main/channels/telegram/telegram_bot.h:1-28](), [main/mimi_config.h:55-63]()

---

# Page: Feishu Bot Interface

# Feishu Bot Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/CMakeLists.txt](main/CMakeLists.txt)
- [main/channels/feishu/README.md](main/channels/feishu/README.md)
- [main/channels/feishu/feishu_bot.c](main/channels/feishu/feishu_bot.c)
- [main/channels/feishu/feishu_bot.h](main/channels/feishu/feishu_bot.h)
- [main/idf_component.yml](main/idf_component.yml)

</details>



This document describes the Feishu/Lark instant messaging integration channel, which enables MimiClaw to receive and send messages through Feishu's messaging platform. The Feishu bot interface operates in WebSocket mode, establishing a persistent connection to Feishu's servers for real-time event delivery.

## Architecture Overview

The Feishu bot interface implements a WebSocket-based architecture for real-time interaction. The system manages authentication via tenant access tokens, handles a persistent WebSocket connection, parses custom Protobuf frames, and routes messages to the central message bus.

### Connection and Data Flow

```mermaid
graph TB
    subgraph "Feishu_Open_Platform"
        FS_AUTH["Auth API<br/>/auth/v3/tenant_access_token/internal"]
        FS_WS_CONFIG["WS Config API<br/>/callback/ws/endpoint"]
        FS_WS_SERVER["WebSocket Server<br/>wss://open.feishu.cn/..."]
        FS_MSG_API["Message API<br/>/im/v1/messages"]
    end
    
    subgraph "MimiClaw_ESP32_S3 [main/channels/feishu/feishu_bot.c]"
        FEISHU_INIT["feishu_bot_init()"]
        FEISHU_START["feishu_bot_start()"]
        
        subgraph "Connection_Management"
            WS_TASK["feishu_ws_task<br/>(Core 0, Prio 5)"]
            WS_CLIENT["esp_websocket_client_handle_t<br/>s_ws_client"]
            WS_CONFIG["feishu_pull_ws_config()"]
        end
        
        subgraph "Protocol_Engine"
            FRAME_PARSER["pb_parse_frame()"]
            WS_HANDLER["feishu_ws_event_handler()"]
            DEDUP["dedup_check_and_record()<br/>(FNV-1a Hash)"]
        end
        
        subgraph "Message_Routing"
            MSG_BUS_IN["message_bus_push_inbound()"]
            SEND_API["feishu_send_message()"]
            TOKEN_MGR["feishu_get_tenant_token()"]
        end
    end
    
    FEISHU_START --> WS_TASK
    WS_TASK --> WS_CONFIG
    WS_CONFIG -.-> FS_WS_CONFIG
    WS_TASK --> WS_CLIENT
    WS_CLIENT <==>|"WebSocket (Protobuf)"| FS_WS_SERVER
    
    WS_CLIENT --> WS_HANDLER
    WS_HANDLER --> FRAME_PARSER
    FRAME_PARSER --> DEDUP
    DEDUP --> MSG_BUS_IN
    
    SEND_API --> TOKEN_MGR
    TOKEN_MGR -.-> FS_AUTH
    SEND_API -.->|"POST (JSON)"| FS_MSG_API
```

**Sources:** [main/channels/feishu/feishu_bot.c:53-73](), [main/channels/feishu/feishu_bot.c:607-663](), [main/channels/feishu/README.md:53-70]()

### Component Responsibilities

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `feishu_bot_init()` | [main/channels/feishu/feishu_bot.c:792-817]() | Load `app_id` and `app_secret` from NVS or build-time secrets. |
| `feishu_ws_task` | [main/channels/feishu/feishu_bot.c:607-663]() | Orchestrates the WebSocket lifecycle: config pulling, connection, and heartbeat. |
| `pb_parse_frame()` | [main/channels/feishu/feishu_bot.c:189-226]() | Decodes the custom Feishu Protobuf wire format into `ws_frame_t`. |
| `feishu_send_message()` | [main/channels/feishu/feishu_bot.c:845-924]() | Handles outbound text with 4096-character chunking and ID type detection. |
| `dedup_check_and_record()` | [main/channels/feishu/feishu_bot.c:64-73]() | Prevents duplicate message processing using a 64-slot FNV-1a hash cache. |

**Sources:** [main/channels/feishu/feishu_bot.c:1-991](), [main/channels/feishu/README.md:71-80]()

## Authentication and Token Management

Feishu requires a `tenant_access_token` for all REST API calls. MimiClaw manages this token internally with proactive refreshing.

### Token Lifecycle

1.  **Request:** When `feishu_send_message` or `feishu_api_call` is invoked, it calls `feishu_get_tenant_token` [main/channels/feishu/feishu_bot.c:376-418]().
2.  **Check:** The system checks `s_token_expire_time`. If the token is valid for at least another 5 minutes, the cached `s_tenant_token` is returned [main/channels/feishu/feishu_bot.c:307-310]().
3.  **Refresh:** If expired, it performs a POST to `FEISHU_AUTH_URL` [main/channels/feishu/feishu_bot.c:24]() with the app credentials.
4.  **Storage:** The new token and its expiry (minus a 300s buffer) are stored in memory [main/channels/feishu/feishu_bot.c:355-356]().

**Sources:** [main/channels/feishu/feishu_bot.c:301-373](), [main/channels/feishu/feishu_bot.c:22-28]()

## WebSocket Protocol Implementation

Feishu's "Long Connection" (长连接) mode uses a specific binary framing protocol over WebSockets. Unlike standard JSON WebSockets, this requires a custom Protobuf parser.

### Protobuf Frame Parsing

MimiClaw implements a lightweight Protobuf decoder to handle `ws_frame_t` structures without a full library dependency.

*   **Varint Decoding:** `pb_read_varint` handles base-128 variable-length integers [main/channels/feishu/feishu_bot.c:120-134]().
*   **Field Mapping:** The parser extracts `seq_id` (Field 1), `log_id` (Field 2), `service` (Field 3), `method` (Field 4), and `payload` (Field 8) [main/channels/feishu/feishu_bot.c:198-223]().
*   **Header Handling:** Repeated headers (Field 5) are parsed into a `ws_header_t` array to identify frame types like `ping`, `pong`, or `event` [main/channels/feishu/feishu_bot.c:208-214]().

**Sources:** [main/channels/feishu/feishu_bot.c:104-226]()

### Connection Management Logic

The `feishu_ws_task` maintains the connection on **Core 0** with a priority of **5** [main/channels/feishu/feishu_bot.c:835-842]().

1.  **Pull Config:** It first calls `feishu_pull_ws_config` to get a dynamic WebSocket URL and service ID from `FEISHU_WS_CONFIG_URL` [main/channels/feishu/feishu_bot.c:445-521]().
2.  **Initialize:** Initializes `esp_websocket_client` with the retrieved URL and a 120s ping interval [main/channels/feishu/feishu_bot.c:630-643]().
3.  **Event Loop:** Listens for `WEBSOCKET_EVENT_DATA`. Binary frames are passed to `feishu_handle_ws_frame` [main/channels/feishu/feishu_bot.c:573-605]().
4.  **Heartbeat:** If no activity is detected within the interval, the task sends a manual Protobuf `ping` frame [main/channels/feishu/feishu_bot.c:655-659]().

**Sources:** [main/channels/feishu/feishu_bot.c:607-663](), [main/channels/feishu/feishu_bot.c:279-298]()

## Message Processing Flow

### Inbound (Receive)
When an event frame arrives:
1.  **Parse:** The payload is extracted and parsed as JSON via `cJSON_Parse` [main/channels/feishu/feishu_bot.c:671]().
2.  **Deduplicate:** The `message_id` is hashed using `fnv1a64` and checked against `s_seen_msg_keys` [main/channels/feishu/feishu_bot.c:64-73]().
3.  **Clean:** For text messages, the system extracts the `text` field from the content JSON and strips any bot mention prefixes (e.g., `@_user_1`) [main/channels/feishu/feishu_bot.c:755-769]().
4.  **Dispatch:** The message is pushed to the `message_bus` with channel set to `MIMI_CHAN_FEISHU` [main/channels/feishu/feishu_bot.c:772-784]().
5.  **ACK:** A Protobuf ACK frame is sent back to Feishu to confirm receipt [main/channels/feishu/feishu_bot.c:568]().

**Sources:** [main/channels/feishu/feishu_bot.c:688-786](), [main/channels/feishu/feishu_bot.c:541-571]()

### Outbound (Send)
When sending a response via `feishu_send_message`:
*   **ID Detection:** If the `chat_id` starts with `ou_`, it is treated as an `open_id` (DM); otherwise, it's a `chat_id` (Group) [main/channels/feishu/feishu_bot.c:853-859]().
*   **Chunking:** Messages exceeding 4096 characters are split into multiple chunks [main/channels/feishu/feishu_bot.c:865-870]().
*   **API Call:** Each chunk is sent as a POST request to `FEISHU_SEND_MSG_URL` [main/channels/feishu/feishu_bot.c:904-913]().

**Sources:** [main/channels/feishu/feishu_bot.c:845-924]()

## Configuration and Credentials

Credentials can be configured at build-time or runtime.

| Method | Implementation |
|--------|----------------|
| **Build-time** | Defined in `mimi_secrets.h` as `MIMI_SECRET_FEISHU_APP_ID` and `MIMI_SECRET_FEISHU_APP_SECRET`. |
| **Runtime (CLI)** | Command `set_feishu_creds` calls `feishu_set_credentials`, which saves to NVS namespace `MIMI_NVS_FEISHU` [main/channels/feishu/feishu_bot.c:973-991](). |

**Sources:** [main/channels/feishu/feishu_bot.c:29-31](), [main/channels/feishu/README.md:17-40]()

---

# Page: WebSocket Gateway

# WebSocket Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/gateway/ws_server.c](main/gateway/ws_server.c)
- [main/gateway/ws_server.h](main/gateway/ws_server.h)
- [main/mimi_config.h](main/mimi_config.h)

</details>



The WebSocket Gateway provides local network access to MimiClaw via a WebSocket server running on port 18789. It enables clients on the same LAN to communicate with the AI agent without requiring external messaging platforms like Telegram or Feishu. This channel is optimized for custom applications, local automation scripts, and low-latency development testing.

---

## Purpose and Scope

The WebSocket Gateway serves as a high-speed, local communication channel alongside Telegram, Feishu, and Serial CLI. It allows:

- **Local network access**: Direct communication with the agent via the ESP32-S3 IP address.
- **Custom integrations**: Third-party applications can send and receive JSON-wrapped messages.
- **Low Overhead**: Avoids the latency and dependency of cloud-based bot APIs.
- **Multi-client support**: Supports up to 4 concurrent WebSocket clients.

**Sources**: [main/mimi_config.h:126-128](), [main/gateway/ws_server.h:5-12]()

---

## Configuration

### Build-time Constants

| Constant | Default Value | Description |
|----------|---------------|-------------|
| `MIMI_WS_PORT` | `18789` | TCP port for the WebSocket server. |
| `MIMI_WS_MAX_CLIENTS` | `4` | Maximum concurrent client connections. |

These constants are defined in [main/mimi_config.h:126-128]().

### Runtime Behavior
The server uses the standard ESP-HTTP Server component configured for WebSockets. It initializes an array of `ws_client_t` structures to track active file descriptors (`fd`) and their associated `chat_id`.

**Sources**: [main/gateway/ws_server.c:16-22](), [main/gateway/ws_server.c:147-151]()

---

## Architecture and Data Flow

The WebSocket Gateway acts as a bridge between the physical network socket and the internal `message_bus`.

### Entity Mapping

```mermaid
graph LR
    subgraph "Network Space"
        WS_Client["Remote WebSocket Client"]
    end

    subgraph "Code Entity Space (ws_server.c)"
        WS_Handler["ws_handler()"]
        Client_Struct["ws_client_t"]
        WS_Send["ws_server_send()"]
    end

    subgraph "Message Bus (message_bus.c)"
        Inbound_Q["message_bus_push_inbound()"]
        Outbound_Q["message_bus_push_outbound()"]
    end

    WS_Client -- "JSON Frame" --> WS_Handler
    WS_Handler -- "Populate" --> Client_Struct
    WS_Handler -- "mimi_msg_t" --> Inbound_Q
    Outbound_Q -- "Dispatch" --> WS_Send
    WS_Send -- "JSON Frame" --> WS_Client
```

**Sources**: [main/gateway/ws_server.c:16-20](), [main/gateway/ws_server.c:70-77](), [main/gateway/ws_server.c:135-136](), [main/gateway/ws_server.c:171-172]()

### Message Processing Loop

```mermaid
sequenceDiagram
    participant C as "External Client"
    participant S as "ws_server.c"
    participant B as "message_bus.c"
    participant A as "agent.c (Core 1)"

    C->>S: {"type":"message", "content":"hello", "chat_id":"my_app"}
    S->>S: find_client_by_fd()
    S->>S: Update ws_client_t.chat_id
    S->>B: message_bus_push_inbound(MIMI_CHAN_WEBSOCKET, "my_app")
    B->>A: Pop message for processing
    A->>B: message_bus_push_outbound(MIMI_CHAN_WEBSOCKET, "my_app", "Hi!")
    B->>S: ws_server_send("my_app", "Hi!")
    S->>C: {"type":"response", "content":"Hi!", "chat_id":"my_app"}
```

**Sources**: [main/gateway/ws_server.c:98-140](), [main/gateway/ws_server.c:171-207](), [main/gateway/ws_server.h:9-12]()

---

## Message Protocol

The gateway uses a JSON-based protocol for bidirectional communication.

### Inbound (Client → MimiClaw)
Clients must send a JSON object. If a `chat_id` is provided, the gateway updates the internal mapping for that connection to allow targeted responses.

```json
{
  "type": "message",
  "content": "What is the current system time?",
  "chat_id": "optional_custom_id"
}
```

- **`type`**: Must be `"message"`.
- **`content`**: The string text for the AI Agent.
- **`chat_id`**: (Optional) If omitted, the server defaults to `ws_<fd>`.

**Sources**: [main/gateway/ws_server.c:110-125]()

### Outbound (MimiClaw → Client)
The server wraps agent responses in a JSON structure before transmission.

```json
{
  "type": "response",
  "content": "The current time is 10:30 AM.",
  "chat_id": "my_app"
}
```

**Sources**: [main/gateway/ws_server.c:181-186]()

---

## Implementation Details

### Client Management
The server maintains a static array `s_clients` of size `MIMI_WS_MAX_CLIENTS` [main/gateway/ws_server.c:22](). 
- **`add_client(fd)`**: Called during the HTTP GET handshake. It assigns a default `chat_id` based on the file descriptor [main/gateway/ws_server.c:44-57]().
- **`remove_client(fd)`**: Clears the `active` flag when a connection is dropped or a send fails [main/gateway/ws_server.c:59-68]().
- **`find_client_by_chat_id(chat_id)`**: Used by the outbound dispatcher to locate the correct socket for a response [main/gateway/ws_server.c:34-42]().

### Server Lifecycle
- **`ws_server_start()`**: Configures `httpd_config_t`, sets the port to `MIMI_WS_PORT`, and registers the URI handler for `/` with `is_websocket = true` [main/gateway/ws_server.c:143-169]().
- **`ws_server_send()`**: Serializes the response using `cJSON_PrintUnformatted` and sends it via `httpd_ws_send_frame_async` to ensure non-blocking operation [main/gateway/ws_server.c:171-207]().

---

## Task and Core Assignment

The WebSocket Gateway operates within the `httpd` task context on **Core 0**.

| Component | Core | Priority | Role |
|-----------|------|----------|------|
| `ws_server` | 0 | Default (httpd) | Network I/O, JSON Parsing |
| `message_bus` | 0 | 5 | Dispatching outbound messages |
| `agent_loop` | 1 | 6 | AI logic and tool execution |

**Sources**: [main/mimi_config.h:98-100](), [main/mimi_config.h:74-76](), [main/gateway/ws_server.c:152]()

---

## Summary of Integration

The WebSocket Gateway is initialized in `app_main` via `ws_server_start()` [main/gateway/ws_server.c:143](). Once started, it runs autonomously, feeding messages into the `message_bus_push_inbound` function [main/gateway/ws_server.c:135](). The system's outbound dispatcher monitors the bus and calls `ws_server_send` whenever a message with the `MIMI_CHAN_WEBSOCKET` channel identifier is detected.

**Sources**: [main/gateway/ws_server.c:1-217](), [main/gateway/ws_server.h:1-26]()

---

# Page: Serial CLI

# Serial CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/cli/serial_cli.c](main/cli/serial_cli.c)
- [main/cli/serial_cli.h](main/cli/serial_cli.h)

</details>



The Serial CLI is a local REPL (Read-Eval-Print Loop) interface available via the ESP32-S3's serial port. It provides administrative control over every configurable subsystem — WiFi, LLM, Telegram, Feishu, proxy, memory, sessions, skills, cron, and diagnostics — without requiring a network connection. It is the primary mechanism for first-time setup and runtime debugging.

This page covers all registered commands, their arguments, and which subsystem functions they invoke. For the first-run setup workflow, see page 2.3. For configuration constants referenced by the CLI, see page 10.1.

---

## Architecture

The CLI is implemented in [main/cli/serial_cli.c:1-1031]() and exposed through a single public entry point, `serial_cli_init`, declared in [main/cli/serial_cli.h:9-9](). It uses the ESP-IDF `esp_console` REPL framework with `argtable3` for command argument parsing.

On initialization, `serial_cli_init` [main/cli/serial_cli.c:779-1031]():
1. Creates a REPL instance backed by the configured console transport (UART, USB Serial JTAG, or USB CDC — resolved at build time from `sdkconfig`).
2. Sets the prompt to `mimi>` with a maximum command line length of 256 characters.
3. Registers the built-in `help` command via `esp_console_register_help_command`.
4. Registers all application-specific commands via `esp_console_cmd_register`.
5. Starts the REPL loop with `esp_console_start_repl`.

The CLI uses FreeRTOS task resources managed by the console framework. Console backend selection happens at compile time via `CONFIG_ESP_CONSOLE_*` flags in `sdkconfig`.

Sources: [main/cli/serial_cli.c:1-1031](), [main/cli/serial_cli.h:1-10]()

---

## USB Port Configuration

Most ESP32-S3 development boards expose **two USB-C ports**:

| Port Label | Protocol | Primary Use | CLI Support |
|---|---|---|---|
| **USB** or **JTAG** | Native USB Serial/JTAG | `idf.py flash`, JTAG debugging | Read-only output when USB-JTAG console enabled |
| **COM** or **UART** | External UART bridge (CP2102/CH340) | **Interactive REPL** | Full interactive input/output (default) |

**Important:** The REPL requires **interactive input** capability. By default, MimiClaw configures the console to use UART (`CONFIG_ESP_CONSOLE_UART_DEFAULT=y`), which is exposed on the **COM/UART port**. Plugging a serial monitor into the **USB/JTAG port** will show log output but **will not accept REPL commands** unless the console backend is explicitly reconfigured to `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y` and the firmware is rebuilt.

**Recommended workflow:**
- Use the **USB/JTAG port** for flashing (`idf.py flash`)
- Use the **COM/UART port** for interactive CLI (`idf.py monitor` or any serial terminal at 115200 baud)

On macOS, both ports may appear as `/dev/cu.usbmodem*` or `/dev/cu.usbserial-*`. On Linux, the USB/JTAG port typically appears as `/dev/ttyACM0` and UART as `/dev/ttyUSB0`.

Sources: [main/cli/serial_cli.c:786-799]()

**Diagram: CLI Initialization and Command Dispatch**

```mermaid
flowchart TD
    INIT["serial_cli_init()"]
    REPL["esp_console_repl_t\n(UART / USB-JTAG / USB-CDC)"]
    REG["esp_console_cmd_register()"]
    LOOP["esp_console_start_repl()"]

    INIT --> REPL
    INIT --> REG
    REPL --> LOOP

    REG --> CMD_WIFI["set_wifi\nwifi_status\nwifi_scan"]
    REG --> CMD_LLM["set_api_key\nset_model\nset_model_provider"]
    REG --> CMD_TG["set_tg_token"]
    REG --> CMD_FS["set_feishu_creds\nfeishu_send"]
    REG --> CMD_MEM["memory_read\nmemory_write"]
    REG --> CMD_SESS["session_list\nsession_clear"]
    REG --> CMD_PROXY["set_proxy\nclear_proxy"]
    REG --> CMD_SRCH["set_search_key\nset_tavily_key"]
    REG --> CMD_SKILL["skill_list\nskill_show\nskill_search"]
    REG --> CMD_CRON["cron_start\nheartbeat_trigger"]
    REG --> CMD_CFG["config_show\nconfig_reset"]
    REG --> CMD_DBG["heap_info\ntool_exec\nweb_search"]
    REG --> CMD_SYS["restart"]
```

Sources: [main/cli/serial_cli.c:779-1031](), [main/cli/serial_cli.h:1-10]()

---

**Diagram: CLI Commands Mapped to Subsystem Functions**

```mermaid
flowchart LR
    subgraph WiFi ["wifi_manager.c"]
        FN_WIFI_SET["wifi_manager_set_credentials()"]
        FN_WIFI_IS["wifi_manager_is_connected()"]
        FN_WIFI_IP["wifi_manager_get_ip()"]
        FN_WIFI_SCAN["wifi_manager_scan_and_print()"]
    end

    subgraph LLM ["llm_proxy.c"]
        FN_LLM_KEY["llm_set_api_key()"]
        FN_LLM_MODEL["llm_set_model()"]
        FN_LLM_PROV["llm_set_provider()"]
    end

    subgraph TG ["telegram_bot.c"]
        FN_TG_TOK["telegram_set_token()"]
    end

    subgraph FS ["feishu_bot.c"]
        FN_FS_SET["feishu_set_credentials()"]
        FN_FS_SEND["feishu_send_message()"]
    end

    subgraph MEM ["memory_store.c"]
        FN_MEM_R["memory_read_long_term()"]
        FN_MEM_W["memory_write_long_term()"]
    end

    subgraph SESS ["session_mgr.c"]
        FN_SESS_L["session_list()"]
        FN_SESS_C["session_clear()"]
    end

    subgraph PROXY ["http_proxy.c"]
        FN_PROXY_SET["http_proxy_set()"]
        FN_PROXY_CLR["http_proxy_clear()"]
    end

    subgraph SRCH ["tool_web_search.c"]
        FN_SRCH_KEY["tool_web_search_set_key()"]
        FN_SRCH_TAVILY["tool_web_search_set_tavily_key()"]
        FN_WEB_SEARCH["tool_web_search_execute()"]
    end

    subgraph HB ["heartbeat.c"]
        FN_HB["heartbeat_trigger()"]
    end

    subgraph CRON ["cron_service.c"]
        FN_CRON["cron_service_start()"]
    end

    subgraph TOOLS ["tool_registry.c"]
        FN_TOOL["tool_registry_execute()"]
    end

    subgraph SKILL ["skill_loader.c"]
        FN_SKILL_SUM["skill_loader_build_summary()"]
    end

    CMD_set_wifi["cmd_wifi_set()"] --> FN_WIFI_SET
    CMD_wifi_status["cmd_wifi_status()"] --> FN_WIFI_IS
    CMD_wifi_status --> FN_WIFI_IP
    CMD_wifi_scan["cmd_wifi_scan()"] --> FN_WIFI_SCAN

    CMD_set_api_key["cmd_set_api_key()"] --> FN_LLM_KEY
    CMD_set_model["cmd_set_model()"] --> FN_LLM_MODEL
    CMD_set_provider["cmd_set_model_provider()"] --> FN_LLM_PROV

    CMD_set_tg_token["cmd_set_tg_token()"] --> FN_TG_TOK

    CMD_set_feishu["cmd_set_feishu_creds()"] --> FN_FS_SET
    CMD_feishu_send["cmd_feishu_send()"] --> FN_FS_SEND

    CMD_memory_read["cmd_memory_read()"] --> FN_MEM_R
    CMD_memory_write["cmd_memory_write()"] --> FN_MEM_W

    CMD_session_list["cmd_session_list()"] --> FN_SESS_L
    CMD_session_clear["cmd_session_clear()"] --> FN_SESS_C

    CMD_set_proxy["cmd_set_proxy()"] --> FN_PROXY_SET
    CMD_clear_proxy["cmd_clear_proxy()"] --> FN_PROXY_CLR

    CMD_set_search["cmd_set_search_key()"] --> FN_SRCH_KEY
    CMD_set_tavily["cmd_set_tavily_key()"] --> FN_SRCH_TAVILY
    CMD_web_search["cmd_web_search()"] --> FN_WEB_SEARCH

    CMD_skill_list["cmd_skill_list()"] --> FN_SKILL_SUM
    CMD_skill_show["cmd_skill_show()"] --> SPIFFS_READ["fopen()/fgets()"]
    CMD_skill_search["cmd_skill_search()"] --> SPIFFS_SCAN["opendir()/readdir()"]

    CMD_heartbeat["cmd_heartbeat_trigger()"] --> FN_HB
    CMD_cron["cmd_cron_start()"] --> FN_CRON

    CMD_tool_exec["cmd_tool_exec()"] --> FN_TOOL

    CMD_heap["cmd_heap_info()"] --> HEAP_API["heap_caps_get_free_size()\nesp_get_free_heap_size()"]
    CMD_restart["cmd_restart()"] --> ESP_API["esp_restart()"]
```

Sources: [main/cli/serial_cli.c:40-777]()

---

## Command Reference

### WiFi

| Command | Syntax | Description |
|---|---|---|
| `set_wifi` | `set_wifi <ssid> <password>` | Saves WiFi credentials to NVS. Requires restart to apply. |
| `wifi_status` | `wifi_status` | Prints connection state and current IP address. |
| `wifi_scan` | `wifi_scan` | Scans the air and prints nearby access points. |

**Implementation notes:**

- `set_wifi` calls `wifi_manager_set_credentials()` which writes to the `wifi_config` NVS namespace under keys `ssid` and `password`. [main/cli/serial_cli.c:40-51]()
- `wifi_status` calls `wifi_manager_is_connected()` and `wifi_manager_get_ip()`. [main/cli/serial_cli.c:54-59]()
- `wifi_scan` calls `wifi_manager_scan_and_print()`. [main/cli/serial_cli.c:261-267]()

---

### LLM Configuration

| Command | Syntax | Description |
|---|---|---|
| `set_api_key` | `set_api_key <key>` | Saves the LLM API key to NVS (`llm_config` / `api_key`). |
| `set_model` | `set_model <model>` | Sets the model identifier string (e.g. `claude-3-5-sonnet-20240620`). |
| `set_model_provider` | `set_model_provider <provider>` | Sets the active provider: `anthropic` or `openai`. |

The build-time defaults for model and provider are `MIMI_LLM_DEFAULT_MODEL` and `MIMI_LLM_PROVIDER_DEFAULT`. NVS values override these at runtime. See [LLM Proxy](#5.3) for how the provider selection affects API request formatting.

Sources: [main/cli/serial_cli.c:120-172]()

---

### Telegram

| Command | Syntax | Description |
|---|---|---|
| `set_tg_token` | `set_tg_token <token>` | Saves the Telegram bot token to NVS (`tg_config` / `bot_token`). |

Calls `telegram_set_token()` from the Telegram bot module. [main/cli/serial_cli.c:67-77]()

---

### Feishu

| Command | Syntax | Description |
|---|---|---|
| `set_feishu_creds` | `set_feishu_creds <app_id> <app_secret>` | Saves Feishu app credentials to NVS. |
| `feishu_send` | `feishu_send <receive_id> <text>` | Sends a test message via Feishu API (for debugging). |

- `set_feishu_creds` calls `feishu_set_credentials()` to store `app_id` and `app_secret` in the `feishu_config` NVS namespace. [main/cli/serial_cli.c:93-104]()
- `feishu_send` calls `feishu_send_message()` and reports the ESP error code. The `receive_id` can be an `open_id` or `chat_id`. [main/cli/serial_cli.c:106-118]()

---

### Memory

| Command | Syntax | Description |
|---|---|---|
| `memory_read` | `memory_read` | Prints the contents of `MEMORY.md` (up to 4096 bytes). |
| `memory_write` | `memory_write <content>` | Overwrites `MEMORY.md` with the provided string. |

`MEMORY.md` is the long-term memory file stored at `/spiffs/memory/MEMORY.md`. For a full description of how the agent uses this file, see [Memory Store and Daily Notes](#6.2).

Sources: [main/cli/serial_cli.c:175-207]()

---

### Sessions

| Command | Syntax | Description |
|---|---|---|
| `session_list` | `session_list` | Lists all per-chat session files on SPIFFS. |
| `session_clear` | `session_clear <chat_id>` | Deletes the session file for the given chat ID. |

Sessions are stored as `tg_<chat_id>.jsonl` files under `/spiffs/sessions/`. See [Session Management](#6.3) for the file format.

Sources: [main/cli/serial_cli.c:210-236]()

---

### Proxy

| Command | Syntax | Description |
|---|---|---|
| `set_proxy` | `set_proxy <host> <port> [http\|socks5]` | Saves proxy settings to NVS. Default type is `http`. Requires restart. |
| `clear_proxy` | `clear_proxy` | Clears proxy configuration from NVS. Requires restart. |

The proxy type must be either `http` or `socks5`; any other value is rejected. [main/cli/serial_cli.c:251-285]() Settings are stored in the `proxy_config` NVS namespace. See [HTTP Proxy Support](#8.2) for how these settings are consumed.

---

### Search

| Command | Syntax | Description |
|---|---|---|
| `set_search_key` | `set_search_key <key>` | Saves the Brave Search API key to NVS (`search_config` / `api_key`). |
| `set_tavily_key` | `set_tavily_key <key>` | Saves the Tavily Search API key to NVS (`search_config` / `tavily_key`). |

- `set_search_key` calls `tool_web_search_set_key()` to configure Brave Search (fallback provider). [main/cli/serial_cli.c:293-303]()
- `set_tavily_key` calls `tool_web_search_set_tavily_key()` to configure Tavily Search (preferred provider). [main/cli/serial_cli.c:311-321]()

Sources: [main/cli/serial_cli.c:293-321]()

---

### Skills

| Command | Syntax | Description |
|---|---|---|
| `skill_list` | `skill_list` | Prints a summary of all skill files found under `/spiffs/skills/`. |
| `skill_show` | `skill_show <name>` | Prints the full contents of one skill file. The `.md` extension is optional. |
| `skill_search` | `skill_search <keyword>` | Case-insensitive search across skill filenames and file content. Reports matching file path and line number. |

`skill_list` calls `skill_loader_build_summary()`. [main/cli/serial_cli.c:333-352]()

`skill_show` uses `build_skill_path()` [main/cli/serial_cli.c:360-372]() to construct the path, which rejects `..`, `/`, and `\` to prevent directory traversal.

`skill_search` iterates the SPIFFS directory [main/cli/serial_cli.c:432-497]() using `contains_nocase()` for case-insensitive matching.

Sources: [main/cli/serial_cli.c:333-497]()

---

### Cron and Heartbeat

| Command | Syntax | Description |
|---|---|---|
| `cron_start` | `cron_start` | Starts the cron scheduler FreeRTOS timer if not already running. |
| `heartbeat_trigger` | `heartbeat_trigger` | Immediately reads `HEARTBEAT.md` and prompts the agent if actionable tasks are found. |

`heartbeat_trigger` calls `heartbeat_trigger()` [main/cli/serial_cli.c:503-512]() and reports whether any pending tasks were detected. See [Heartbeat Service](#7.2) and [Cron Scheduler](#7.1) for the full service descriptions.

Sources: [main/cli/serial_cli.c:503-524]()

---

### Configuration Management

| Command | Syntax | Description |
|---|---|---|
| `config_show` | `config_show` | Prints all configurable fields, their current effective values, and whether each comes from NVS or build-time defaults. |
| `config_reset` | `config_reset` | Erases all NVS namespaces, reverting every setting to build-time defaults on the next restart. |

#### `config_show` Output Format

`config_show` calls the internal `print_config()` helper [main/cli/serial_cli.c:537-566]() for each field. It reads the NVS value first; if absent, falls back to the `MIMI_SECRET_*` build-time constant. Sensitive values (API keys, tokens, passwords) are masked: only the first four characters are shown followed by `****`.

**Diagram: config_show Priority Resolution**

```mermaid
flowchart TD
    SHOW["cmd_config_show()"]
    PRINT["print_config() helper"]
    NVS_OPEN["nvs_open(namespace, NVS_READONLY)"]
    NVS_GET["nvs_get_str(key)"]
    HAS_NVS{{"NVS value present?"}}
    USE_NVS["display = NVS value\nsource = 'NVS'"]
    BUILD_VAL{{"Build-time MIMI_SECRET_* non-empty?"}}
    USE_BUILD["display = MIMI_SECRET_*\nsource = 'build'"]
    USE_EMPTY["display = '(empty)'\nsource = 'not set'"]
    MASK{{"mask=true and len > 6?"}}
    MASKED["printf first 4 chars + ****"]
    PLAIN["printf full value"]

    SHOW --> PRINT
    PRINT --> NVS_OPEN
    NVS_OPEN --> NVS_GET
    NVS_GET --> HAS_NVS
    HAS_NVS -- yes --> USE_NVS
    HAS_NVS -- no --> BUILD_VAL
    BUILD_VAL -- yes --> USE_BUILD
    BUILD_VAL -- no --> USE_EMPTY
    USE_NVS --> MASK
    USE_BUILD --> MASK
    USE_EMPTY --> MASK
    MASK -- yes --> MASKED
    MASK -- no --> PLAIN
```

Sources: [main/cli/serial_cli.c:537-606]()

`config_reset` [main/cli/serial_cli.c:609-624]() opens each of the configurable NVS namespaces (`wifi_config`, `tg_config`, `feishu_config`, `llm_config`, `proxy_config`, `search_config`) and calls `nvs_erase_all` followed by `nvs_commit`.

---

### Diagnostics

| Command | Syntax | Description |
|---|---|---|
| `heap_info` | `heap_info` | Prints free internal SRAM, free PSRAM, and total free heap. |
| `tool_exec` | `tool_exec <name> [json]` | Directly invokes a registered tool by name, bypassing the agent loop. JSON defaults to `{}`. |
| `web_search` | `web_search <query>` | Executes a web search via the `tool_web_search` tool and prints results (for debugging). |

**Implementation notes:**

- `heap_info` uses `heap_caps_get_free_size(MALLOC_CAP_INTERNAL)`, `heap_caps_get_free_size(MALLOC_CAP_SPIRAM)`, and `esp_get_free_heap_size()`. [main/cli/serial_cli.c:239-248]()
- `tool_exec` calls `tool_registry_execute(tool_name, input_json, output, 4096)` and prints the result and status code. [main/cli/serial_cli.c:651-672]() This is useful for testing tool behavior in isolation.
- `web_search` spawns a dedicated FreeRTOS task to call `tool_web_search_execute()` with a 20KB stack and 45-second timeout. [main/cli/serial_cli.c:728-803]() The dedicated task is necessary because web search makes blocking HTTP requests that require more stack space than the CLI task provides.

Sources: [main/cli/serial_cli.c:239-248, 651-803]()

---

### System

| Command | Syntax | Description |
|---|---|---|
| `restart` | `restart` | Calls `esp_restart()` to reboot the device. [main/cli/serial_cli.c:641-645]() |
| `help` | `help` | Lists all registered commands with their descriptions. Provided by `esp_console_register_help_command`. |

---

## NVS Namespace Summary

The table below maps CLI commands to the NVS namespace and key they write:

| Command | NVS Namespace | Key |
|---|---|---|
| `set_wifi` (SSID) | `wifi_config` | `ssid` |
| `set_wifi` (password) | `wifi_config` | `password` |
| `set_tg_token` | `tg_config` | `bot_token` |
| `set_api_key` | `llm_config` | `api_key` |
| `set_model` | `llm_config` | `model` |
| `set_model_provider` | `llm_config` | `provider` |
| `set_proxy` (host) | `proxy_config` | `host` |
| `set_proxy` (port) | `proxy_config` | `port` |
| `set_search_key` | `search_config` | `api_key` |

Sources: [main/cli/serial_cli.c:568-582]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)

</details>



This page provides an architectural overview of the AI agent subsystem in MimiClaw: how the ReAct loop, context builder, LLM proxy, tool registry, and skills system assemble to turn an inbound message into a reply. For details on individual components, see the child pages:

- Agent loop and ReAct iteration: [Agent Loop and ReAct Pattern](#5.1)
- System prompt construction: [Context Builder](#5.2)
- LLM HTTP layer: [LLM Proxy](#5.3)
- Tool definitions and dispatch: [Tool System](#5.4)
- Skills instruction files: [Skills System](#5.5)

For the message routing layer that feeds messages into the agent, see [Message Bus Pattern](#3.2). For the persistent storage consumed by the agent, see [Storage and Memory](#6).

---

## Role in the Firmware

The agent subsystem is the cognitive core of the firmware. It sits between the message bus and the LLM API. When a message arrives on the inbound queue, the agent loop picks it up, builds a complete context, calls the LLM, optionally executes tools in a loop, and pushes a final reply to the outbound queue.

All agent code lives under `main/agent/` and depends on `main/llm/`, `main/tools/`, `main/memory/`, and `main/skills/`.

Sources: [main/agent/agent_loop.c:1-17](), [main/agent/agent_loop.c:189-193]()

---

## Component Map

**Component map: agent subsystem modules**

```mermaid
graph TD
    MB["message_bus.c\nmessage_bus_pop_inbound()"]
    AL["agent_loop.c\nagent_loop_task()"]
    CB["context_builder.c\ncontext_build_system_prompt()"]
    LLM["llm_proxy.c\nllm_chat_tools()"]
    TR["tool_registry.c\ntool_registry_execute()"]
    SM["session_mgr.c\nsession_get_history_json()\nsession_append()"]
    MS["memory_store.c\nmemory_read_long_term()\nmemory_read_recent()"]
    SK["skill_loader.c\nskill_loader_build_summary()"]
    SOUL["SPIFFS\nSOUL.md, USER.md"]
    ANT["Anthropic API\nor OpenAI API"]
    TW["tool_web_search.c"]
    TT["tool_get_time.c"]
    TF["tool_files.c"]
    TC["tool_cron.c"]
    OB["message_bus.c\nmessage_bus_push_outbound()"]

    MB -->|"pop message"| AL
    AL -->|"build system prompt"| CB
    CB -->|"append_file()"| SOUL
    CB -->|"read memory"| MS
    CB -->|"summarize skills"| SK
    AL -->|"get session history"| SM
    AL -->|"chat request"| LLM
    LLM <-->|"HTTPS"| ANT
    LLM -->|"llm_response_t"| AL
    AL -->|"execute tool"| TR
    TR --> TW
    TR --> TT
    TR --> TF
    TR --> TC
    AL -->|"persist interaction"| SM
    AL -->|"push reply"| OB
```

Sources: [main/agent/agent_loop.c:188-323](), [main/agent/context_builder.c:28-103]()

---

## Data Flow: Inbound Message to Reply

The following sequence shows the complete path from a received message to a dispatched reply.

**Sequence: message to reply through the agent**

```mermaid
sequenceDiagram
    participant BUS as "message_bus.c"
    participant LOOP as "agent_loop_task()"
    participant CTX as "context_build_system_prompt()"
    participant SESS as "session_get_history_json()"
    participant LLM as "llm_chat_tools()"
    participant TOOL as "tool_registry_execute()"
    participant OUT as "message_bus_push_outbound()"

    BUS->>LOOP: "mimi_msg_t (channel, chat_id, content)"
    LOOP->>CTX: "build system prompt"
    CTX-->>LOOP: "system_prompt (SOUL.md + memory + skills + tools)"
    LOOP->>SESS: "load history for chat_id"
    SESS-->>LOOP: "cJSON messages array"
    LOOP->>LOOP: "append current message to messages"
    loop "ReAct iterations (max MIMI_AGENT_MAX_TOOL_ITER)"
        LOOP->>LLM: "system_prompt, messages, tools_json"
        LLM-->>LOOP: "llm_response_t (text or tool_use)"
        alt "tool_use == true"
            LOOP->>TOOL: "call->name, call->input"
            TOOL-->>LOOP: "tool output string"
            LOOP->>LOOP: "append assistant + tool_result to messages"
        else "tool_use == false"
            LOOP->>LOOP: "save final_text, break"
        end
    end
    LOOP->>SESS: "session_append(user), session_append(assistant)"
    LOOP->>OUT: "mimi_msg_t (channel, chat_id, final_text)"
```

Sources: [main/agent/agent_loop.c:171-323](), [main/agent/context_builder.c:28-103]()

---

## Key Data Structures

The agent system passes data between components using a small set of shared types.

| Type | Defined in | Purpose |
|---|---|---|
| `mimi_msg_t` | `bus/message_bus.h` | Carries `channel`, `chat_id`, `content` across the bus |
| `llm_response_t` | `llm/llm_proxy.h` | LLM reply: `text`, `text_len`, `tool_use` flag, `calls[]`, `call_count` |
| `llm_tool_call_t` | `llm/llm_proxy.h` | Single tool call: `id`, `name`, `input`, `input_len` |

For full field-level documentation see [Message Structures](#10.2) and [Tool Protocol](#10.3).

Sources: [main/agent/agent_loop.c:23-54](), [main/llm/llm_proxy.h:20-40]()

---

## ReAct Loop Summary

The agent loop implements the ReAct pattern: **Re**asoning + **Act**ing. Each iteration calls the LLM and, if the model requests a tool, executes it and feeds the result back before calling the LLM again.

```c
// Simplified logic from agent_loop_task
while (iter < MIMI_AGENT_MAX_TOOL_ITER) {
    llm_chat_tools(system_prompt, messages, tools_json, &resp);
    if (resp.call_count == 0) break; // Final answer reached
    
    // Execute all requested tools
    for (int i = 0; i < resp.call_count; i++) {
        tool_registry_execute(resp.calls[i].name, ...);
        // Append result to messages array
    }
    iter++;
}
```

The loop is bounded by `MIMI_AGENT_MAX_TOOL_ITER` (defined in `mimi_config.h`). If the limit is reached without a final text response, the partial result or an error message is returned.

Sources: [main/agent/agent_loop.c:218-271](), [main/agent/agent_loop.c:235-265]()

---

## System Prompt Construction

Before each agent turn, `context_build_system_prompt()` in `main/agent/context_builder.c` assembles the full system prompt by reading SPIFFS files and hardcoded instructions:

| Section | Source |
|---|---|
| Identity and Behavioral Guidelines | Hardcoded in `context_build_system_prompt` [main/agent/context_builder.c:32-73]() |
| Personality | `MIMI_SOUL_FILE` (`/spiffs/config/SOUL.md`) [main/agent/context_builder.c:76]() |
| User info | `MIMI_USER_FILE` (`/spiffs/config/USER.md`) [main/agent/context_builder.c:77]() |
| Long-term memory | `memory_read_long_term()` (`/spiffs/memory/MEMORY.md`) [main/agent/context_builder.c:81]() |
| Recent daily notes | `memory_read_recent()` (last 3 days) [main/agent/context_builder.c:87]() |
| Skill summaries | `skill_loader_build_summary()` [main/agent/context_builder.c:93]() |

After `context_build_system_prompt()` returns, `append_turn_context_prompt()` injects a `## Current Turn Context` section containing the current `channel` and `chat_id`. This is used to patch `cron_add` tool calls so scheduled jobs target the correct channel and chat.

Sources: [main/agent/context_builder.c:28-103](), [main/agent/agent_loop.c:65-89](), [main/agent/agent_loop.c:196-198]()

---

## Tool Dispatch

When the LLM requests tool use, `agent_loop_task()` calls `build_tool_results()`, which iterates over each `llm_tool_call_t` in `resp.calls` and calls `tool_registry_execute(call->name, tool_input, tool_output, tool_output_size)`.

A special case exists for `cron_add`: `patch_tool_input_with_context()` rewrites the tool's `channel` and `chat_id` fields to match the current turn's source channel and chat ID before execution. This prevents the LLM from accidentally scheduling a cron job that delivers to the wrong channel.

**Tool dispatch flow**

```mermaid
flowchart LR
    A["llm_response_t\nresp.calls[]"] --> B["build_tool_results()"]
    B --> C{"call->name\n== cron_add?"}
    C -->|"yes"| D["patch_tool_input_with_context()\noverwrite channel, chat_id"]
    C -->|"no"| E["use call->input as-is"]
    D --> F["tool_registry_execute(name, input, output)"]
    E --> F
    F --> G["tool_result block\nadded to messages"]
```

Sources: [main/agent/agent_loop.c:91-137](), [main/agent/agent_loop.c:140-169]()

---

## Memory Allocation Strategy

The agent task allocates its working buffers from PSRAM at startup, before entering the message-processing loop:

| Buffer | Size constant | Allocator |
|---|---|---|
| `system_prompt` | `MIMI_CONTEXT_BUF_SIZE` | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |
| `history_json` | `MIMI_LLM_STREAM_BUF_SIZE` | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |
| `tool_output` | `TOOL_OUTPUT_SIZE` (8 KB) | `heap_caps_calloc(MALLOC_CAP_SPIRAM)` |

These buffers are allocated once and reused across all message turns. If any allocation fails at startup, the task deletes itself. Per-turn allocations (e.g., `cJSON` trees, `final_text` strings) use the default allocator, which falls back to PSRAM when internal SRAM is insufficient.

Sources: [main/agent/agent_loop.c:174-184](), [main/agent/agent_loop.c:19-20]()

---

## Session Persistence

After a successful agent turn, the user message and final assistant reply are written to the session file for the current `chat_id`:

- `session_append(msg.chat_id, "user", msg.content)` [main/agent/agent_loop.c:277-281]()
- `session_append(msg.chat_id, "assistant", final_text)` [main/agent/agent_loop.c:284-287]()

At the start of the next turn, `session_get_history_json()` reads back up to `MIMI_AGENT_MAX_HISTORY` entries from the session file, returning them as a JSON array that becomes the initial `messages` array passed to the LLM.

Sources: [main/agent/agent_loop.c:200-206](), [main/memory/session_mgr.h:1-20]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| LLM call returns error | Loop breaks; falls through to error reply [main/agent/agent_loop.c:238-244]() |
| `final_text` is null or empty after loop | Sends `"Sorry, I encountered an error."` [main/agent/agent_loop.c:300-305]() |
| PSRAM buffer allocation failure | Task deletes itself during init [main/agent/agent_loop.c:180-184]() |
| Tool output truncated | `tool_output` is fixed at 8 KB; overflow results in truncation [main/agent/agent_loop.c:19]() |

Sources: [main/agent/agent_loop.c:238-244](), [main/agent/agent_loop.c:300-315]()

---

# Page: Agent Loop and ReAct Pattern

# Agent Loop and ReAct Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/agent_loop.h](main/agent/agent_loop.h)
- [main/agent/context_builder.c](main/agent/context_builder.c)
- [main/agent/context_builder.h](main/agent/context_builder.h)
- [main/tools/tool_get_time.c](main/tools/tool_get_time.c)
- [main/tools/tool_get_time.h](main/tools/tool_get_time.h)

</details>



This document details the implementation of MimiClaw's core AI processing engine: the agent loop task that executes the ReAct (Reasoning and Acting) pattern. It covers the task lifecycle, iteration control, tool execution, and memory management.

For information about how the agent builds its context (system prompt), see [Context Builder](5.2). For details on LLM communication, see [LLM Proxy](5.3). For tool implementations, see [Tool System](5.4).

## Purpose and Scope

The agent loop is a FreeRTOS task running on ESP32 Core 1 that processes incoming messages by:
1. Building context from memory and personality files.
2. Sending prompts to the LLM with available tools.
3. Executing requested tools iteratively.
4. Returning final responses to users.

This document focuses on the loop implementation in [main/agent/agent_loop.c](), the ReAct pattern logic, and the integration with the message bus and tool registry.

**Sources:** [main/agent/agent_loop.c:1-363](), [main/mimi_config.h:73-80]()

## Task Architecture

### Task Configuration

**FreeRTOS Task Creation Flow**

```mermaid
graph TB
    init["agent_loop_init()"]
    start["agent_loop_start()"]
    
    subgraph "Stack Fallback Array"
        s1["stack_candidates[0]<br/>MIMI_AGENT_STACK (24KB)"]
        s2["stack_candidates[1]<br/>20KB"]
        s3["stack_candidates[2]<br/>16KB"]
        s4["stack_candidates[3]<br/>14KB"]
        s5["stack_candidates[4]<br/>12KB"]
    end
    
    task_create["xTaskCreatePinnedToCore(<br/>agent_loop_task,<br/>'agent_loop',<br/>stack_size,<br/>NULL,<br/>MIMI_AGENT_PRIO,<br/>NULL,<br/>MIMI_AGENT_CORE)"]
    
    check{"ret == pdPASS?"}
    success["Task created<br/>ESP_LOGI success"]
    retry["ESP_LOGW retry<br/>Try next smaller stack"]
    fail["ESP_FAIL<br/>All sizes failed"]
    
    task_main["agent_loop_task()"]
    
    subgraph "PSRAM Buffer Allocation"
        alloc1["heap_caps_calloc(1,<br/>MIMI_CONTEXT_BUF_SIZE,<br/>MALLOC_CAP_SPIRAM)<br/>→ system_prompt (16KB)"]
        alloc2["heap_caps_calloc(1,<br/>MIMI_LLM_STREAM_BUF_SIZE,<br/>MALLOC_CAP_SPIRAM)<br/>→ history_json (32KB)"]
        alloc3["heap_caps_calloc(1,<br/>TOOL_OUTPUT_SIZE,<br/>MALLOC_CAP_SPIRAM)<br/>→ tool_output (8KB)"]
    end
    
    init --> start
    start --> s1
    s1 --> task_create
    task_create --> check
    check -->|Yes| success
    check -->|No| retry
    retry --> s2
    s2 --> task_create
    retry --> s3
    s3 --> task_create
    retry --> s4
    s4 --> task_create
    retry --> s5
    s5 --> task_create
    s5 -.->|All fail| fail
    
    success --> task_main
    task_main --> alloc1
    task_main --> alloc2
    task_main --> alloc3
```

The agent loop is initialized as a pinned FreeRTOS task with retry logic for stack allocation [main/agent/agent_loop.c:338-358](). It attempts multiple stack sizes (from `MIMI_AGENT_STACK` = 24KB down to 12KB) until successful creation. The task is pinned to Core 1 (`MIMI_AGENT_CORE` = 1) with priority 6 (`MIMI_AGENT_PRIO`) [main/mimi_config.h:75-76]().

**Sources:** [main/agent/agent_loop.c:326-362](), [main/mimi_config.h:74-80]()

### Stack and Memory Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_AGENT_STACK` | 24KB | Default task stack size (internal DRAM) |
| `MIMI_AGENT_PRIO` | 6 | FreeRTOS priority (highest in system) |
| `MIMI_AGENT_CORE` | 1 | CPU core assignment (AI processing core) |
| `MIMI_CONTEXT_BUF_SIZE` | 16KB | System prompt buffer (PSRAM) |
| `MIMI_LLM_STREAM_BUF_SIZE` | 32KB | LLM response and history buffer (PSRAM) |
| `TOOL_OUTPUT_SIZE` | 8KB | Tool execution result buffer (PSRAM) |
| `MIMI_AGENT_MAX_HISTORY` | 20 | Maximum session messages to load |
| `MIMI_AGENT_MAX_TOOL_ITER` | 10 | Maximum ReAct loop iterations |
| `MIMI_MAX_TOOL_CALLS` | 4 | Maximum tool calls per LLM response |

The task uses PSRAM (external RAM) for large buffers via `heap_caps_calloc()` with `MALLOC_CAP_SPIRAM` to conserve internal DRAM for stack and heap operations [main/agent/agent_loop.c:176-184](). If PSRAM allocation fails, the task deletes itself [main/agent/agent_loop.c:182-183]().

**Sources:** [main/agent/agent_loop.c:176-184](), [main/mimi_config.h:73-80](), [main/agent/agent_loop.c:19]()

## Message Processing Pipeline

### Pipeline Overview

**Message Processing Flow**

```mermaid
sequenceDiagram
    participant MsgBus as "message_bus_pop_inbound()"
    participant AgentTask as "agent_loop_task()"
    participant Context as "context_build_system_prompt()"
    participant TurnCtx as "append_turn_context_prompt()"
    participant Session as "session_get_history_json()"
    participant cJSON as "cJSON_Parse/CreateArray"
    participant React as "ReAct Loop"
    participant SessionSave as "session_append()"
    participant OutQueue as "message_bus_push_outbound()"
    
    MsgBus->>AgentTask: "mimi_msg_t msg (UINT32_MAX wait)"
    AgentTask->>AgentTask: "ESP_LOGI channel:chat_id"
    
    AgentTask->>Context: "system_prompt, MIMI_CONTEXT_BUF_SIZE"
    Context-->>AgentTask: "Prompt with SOUL/USER/MEMORY/skills"
    
    AgentTask->>TurnCtx: "system_prompt, msg"
    TurnCtx-->>AgentTask: "Inject source_channel/source_chat_id"
    
    AgentTask->>Session: "msg.chat_id, history_json, MIMI_AGENT_MAX_HISTORY"
    Session-->>AgentTask: "JSON array string"
    
    AgentTask->>cJSON: "cJSON_Parse(history_json)"
    cJSON-->>AgentTask: "messages (cJSON array)"
    
    AgentTask->>cJSON: "Create user msg object"
    AgentTask->>cJSON: "cJSON_AddItemToArray(messages, user_msg)"
    
    AgentTask->>React: "Enter loop (iteration = 0)"
    React-->>AgentTask: "final_text or NULL"
    
    AgentTask->>SessionSave: "msg.chat_id, 'user', msg.content"
    AgentTask->>SessionSave: "msg.chat_id, 'assistant', final_text"
    SessionSave-->>AgentTask: "ESP_OK or error"
    
    AgentTask->>OutQueue: "mimi_msg_t out (transfer final_text)"
    OutQueue-->>AgentTask: "ESP_OK or ESP_ERR_TIMEOUT"
    
    AgentTask->>AgentTask: "free(msg.content)"
    AgentTask->>AgentTask: "ESP_LOGI Free PSRAM"
    AgentTask->>MsgBus: "Loop back to pop"
```

**Sources:** [main/agent/agent_loop.c:188-323]()

### Message Structure Flow

The agent transforms incoming `mimi_msg_t` structures into LLM-compatible JSON arrays:

```mermaid
graph LR
    subgraph "Input: mimi_msg_t"
        msg_in["msg.channel<br/>msg.chat_id<br/>msg.content"]
    end
    
    subgraph "Context Assembly"
        sys["system_prompt<br/>(SOUL.md, USER.md,<br/>MEMORY.md, skills)"]
        hist["session history<br/>(cJSON array)"]
        turn["turn context<br/>(channel, chat_id)"]
    end
    
    subgraph "LLM Message Array"
        user_msg["role: 'user'<br/>content: msg.content"]
        prev_msgs["Previous turns<br/>(up to MIMI_AGENT_MAX_HISTORY)"]
    end
    
    subgraph "Output: mimi_msg_t"
        msg_out["msg.channel<br/>msg.chat_id<br/>msg.content (final_text)"]
    end
    
    msg_in --> sys
    msg_in --> hist
    msg_in --> turn
    
    sys --> user_msg
    hist --> prev_msgs
    turn --> sys
    
    prev_msgs --> msg_out
    user_msg --> msg_out
```

The `append_turn_context_prompt()` function injects current message metadata into the system prompt to help the LLM use correct channel/chat_id parameters when calling tools like `cron_add` [main/agent/agent_loop.c:65-89]().

**Sources:** [main/agent/agent_loop.c:65-89](), [main/agent/agent_loop.c:196-211]()

## ReAct Pattern Implementation

### Core Loop Structure

The ReAct (Reasoning and Acting) pattern allows the LLM to iteratively reason about a problem and take actions using tools. The loop continues until the LLM provides a final answer without tool calls, or until the maximum iteration limit is reached [main/agent/agent_loop.c:218-271]().

**ReAct Iteration Control Flow**

```mermaid
graph TB
    start["Messages array prepared"]
    init["iteration = 0<br/>final_text = NULL<br/>sent_working_status = false"]
    
    loop_start["while (iteration < MIMI_AGENT_MAX_TOOL_ITER)"]
    
    check_working{"MIMI_AGENT_SEND_WORKING_STATUS<br/>&& !sent_working_status<br/>&& channel != MIMI_CHAN_SYSTEM?"}
    
    send_working["Create mimi_msg_t status<br/>content = '🐱mimi is working...'<br/>message_bus_push_outbound(&status)<br/>sent_working_status = true"]
    
    llm_call["llm_response_t resp<br/>err = llm_chat_tools(<br/>  system_prompt,<br/>  messages,<br/>  tools_json,<br/>  &resp)"]
    
    check_err{"err != ESP_OK?"}
    error_break["ESP_LOGE: LLM call failed<br/>break"]
    
    check_tool_use{"resp.tool_use<br/>== true?"}
    
    final_resp["if (resp.text && resp.text_len > 0)<br/>  final_text = strdup(resp.text)<br/>llm_response_free(&resp)<br/>break"]
    
    log_iter["ESP_LOGI: Tool use iteration<br/>iteration + 1, resp.call_count"]
    
    build_asst["cJSON *asst_msg = CreateObject<br/>AddString(role, 'assistant')<br/>AddItem(content,<br/>  build_assistant_content(&resp))"]
    
    append_asst["cJSON_AddItemToArray(<br/>  messages, asst_msg)"]
    
    exec_tools["cJSON *tool_results =<br/>build_tool_results(<br/>  &resp, &msg,<br/>  tool_output, TOOL_OUTPUT_SIZE)"]
    
    build_result["cJSON *result_msg = CreateObject<br/>AddString(role, 'user')<br/>AddItem(content, tool_results)"]
    
    append_result["cJSON_AddItemToArray(<br/>  messages, result_msg)"]
    
    free_resp["llm_response_free(&resp)"]
    inc["iteration++"]
    
    loop_end["Continue loop"]
    exit["cJSON_Delete(messages)<br/>Exit loop"]
    
    start --> init
    init --> loop_start
    loop_start --> check_working
    
    check_working -->|Yes| send_working
    check_working -->|No| llm_call
    send_working --> llm_call
    
    llm_call --> check_err
    check_err -->|Yes| error_break
    check_err -->|No| check_tool_use
    
    check_tool_use -->|No| final_resp
    final_resp --> exit
    
    check_tool_use -->|Yes| log_iter
    log_iter --> build_asst
    build_asst --> append_asst
    append_asst --> exec_tools
    exec_tools --> build_result
    build_result --> append_result
    append_result --> free_resp
    free_resp --> inc
    inc --> loop_end
    loop_end --> loop_start
    
    error_break --> exit
```

**Sources:** [main/agent/agent_loop.c:213-273]()

### Iteration Limits and Control

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `MIMI_AGENT_MAX_TOOL_ITER` | 10 | Maximum ReAct iterations |
| `MIMI_AGENT_MAX_HISTORY` | 20 | Session history message limit |
| `MIMI_AGENT_SEND_WORKING_STATUS` | 1 | Send "mimi is working..." status |

The loop prevents infinite tool-calling cycles while allowing complex multi-step reasoning.

**Sources:** [main/agent/agent_loop.c:218-271](), [main/mimi_config.h:77-80]()

### Assistant Message Construction

When the LLM requests tool calls, the response includes both text content and tool_use blocks. These are transformed into structured JSON content arrays using `build_assistant_content` [main/agent/agent_loop.c:23-54]().

**build_assistant_content() Function**

```mermaid
graph TB
    input["llm_response_t *resp"]
    
    create["cJSON *content =<br/>cJSON_CreateArray()"]
    
    check_text{"resp->text &&<br/>resp->text_len > 0?"}
    
    text_block["cJSON *text_block =<br/>cJSON_CreateObject()<br/>AddString('type', 'text')<br/>AddString('text', resp->text)<br/>cJSON_AddItemToArray(content, text_block)"]
    
    loop_start["for (i = 0; i < resp->call_count; i++)"]
    
    get_call["llm_tool_call_t *call = &resp->calls[i]"]
    
    tool_block["cJSON *tool_block = CreateObject<br/>AddString('type', 'tool_use')<br/>AddString('id', call->id)<br/>AddString('name', call->name)"]
    
    parse_input["cJSON *input = cJSON_Parse(call->input)"]
    check_parse{"input != NULL?"}
    
    add_input["cJSON_AddItemToObject(<br/>  tool_block, 'input', input)"]
    add_empty["cJSON_AddItemToObject(<br/>  tool_block, 'input',<br/>  cJSON_CreateObject())"]
    
    append_tool["cJSON_AddItemToArray(<br/>  content, tool_block)"]
    
    loop_next["Next i"]
    
    return["return content"]
    
    input --> create
    create --> check_text
    check_text -->|Yes| text_block
    check_text -->|No| loop_start
    text_block --> loop_start
    
    loop_start --> get_call
    get_call --> tool_block
    tool_block --> parse_input
    parse_input --> check_parse
    
    check_parse -->|Yes| add_input
    check_parse -->|No| add_empty
    
    add_input --> append_tool
    add_empty --> append_tool
    append_tool --> loop_next
    
    loop_next -->|i < call_count| get_call
    loop_next -->|i >= call_count| return
```

**Sources:** [main/agent/agent_loop.c:23-54]()

## Tool Execution Cycle

### Tool Call Processing

**build_tool_results() Execution Sequence**

```mermaid
sequenceDiagram
    participant Loop as "ReAct Loop"
    participant Build as "build_tool_results()"
    participant Patch as "patch_tool_input_with_context()"
    participant Registry as "tool_registry_execute()"
    participant Tool as "Tool Implementation"
    participant cJSON as "cJSON_CreateArray/Object"
    
    Loop->>Build: "llm_response_t *resp, mimi_msg_t *msg, tool_output buffer"
    
    Build->>cJSON: "content = cJSON_CreateArray()"
    
    loop For i = 0 to resp->call_count - 1
        Build->>Build: "llm_tool_call_t *call = &resp->calls[i]"
        Build->>Build: "tool_input = call->input ? call->input : '{}'"
        
        Build->>Patch: "patch_tool_input_with_context(call, msg)"
        
        alt call->name == "cron_add"
            Patch->>Patch: "cJSON *root = cJSON_Parse(call->input)"
            Patch->>Patch: "Check channel field"
            Patch->>Patch: "If empty, set to msg->channel"
            Patch->>Patch: "Check chat_id for Telegram"
            Patch->>Patch: "If empty/invalid, set to msg->chat_id"
            Patch->>Patch: "patched = cJSON_PrintUnformatted(root)"
            Patch-->>Build: "Return patched JSON string"
            Build->>Build: "tool_input = patched"
        else Other tools
            Patch-->>Build: "Return NULL"
        end
        
        Build->>Build: "tool_output[0] = '\0'"
        Build->>Registry: "tool_registry_execute(call->name, tool_input, tool_output, tool_output_size)"
        Registry->>Tool: "Execute tool function"
        Tool-->>Registry: "Write to tool_output buffer"
        Registry-->>Build: "void (result in tool_output)"
        
        Build->>Build: "free(patched_input)"
        
        Build->>cJSON: "result_block = cJSON_CreateObject()"
        Build->>cJSON: "AddString(result_block, 'type', 'tool_result')"
        Build->>cJSON: "AddString(result_block, 'tool_use_id', call->id)"
        Build->>cJSON: "AddString(result_block, 'content', tool_output)"
        Build->>cJSON: "cJSON_AddItemToArray(content, result_block)"
    end
    
    Build-->>Loop: "Return content (cJSON array)"
```

**Sources:** [main/agent/agent_loop.c:140-169](), [main/agent/agent_loop.c:91-137]()

### Context Patching for cron_add

The `patch_tool_input_with_context()` function prevents common LLM errors when scheduling tasks by automatically injecting correct routing information [main/agent/agent_loop.c:111-125]().

**patch_tool_input_with_context() Logic**

```mermaid
graph TB
    input["llm_tool_call_t *call<br/>mimi_msg_t *msg"]
    
    check_name{"strcmp(call->name,<br/>'cron_add') == 0?"}
    not_cron["return NULL"]
    
    parse["cJSON *root =<br/>cJSON_Parse(call->input ?: '{}')"]
    check_parse{"root && cJSON_IsObject(root)?"}
    create_new["root = cJSON_CreateObject()"]
    
    changed["bool changed = false"]
    
    get_channel["cJSON *channel_item =<br/>cJSON_GetObjectItem(root, 'channel')<br/>const char *channel = channel_item->valuestring"]
    
    check_channel{"(!channel || channel[0] == '\0')<br/>&& msg->channel[0] != '\0'?"}
    
    set_channel["json_set_string(root, 'channel', msg->channel)<br/>channel = msg->channel<br/>changed = true"]
    
    check_tg{"channel == 'telegram' &&<br/>msg->channel == 'telegram' &&<br/>msg->chat_id[0] != '\0'?"}
    
    get_chat["cJSON *chat_item =<br/>cJSON_GetObjectItem(root, 'chat_id')<br/>const char *chat_id = chat_item->valuestring"]
    
    check_chat{"!chat_id || chat_id[0] == '\0'<br/>|| strcmp(chat_id, 'cron') == 0?"}
    
    set_chat["json_set_string(root, 'chat_id', msg->chat_id)<br/>changed = true<br/>ESP_LOGI: Patched to msg->channel:msg->chat_id"]
    
    check_changed{"changed?"}
    
    print["patched = cJSON_PrintUnformatted(root)"]
    no_patch["patched = NULL"]
    
    cleanup["cJSON_Delete(root)"]
    return["return patched"]
    
    input --> check_name
    check_name -->|No| not_cron
    check_name -->|Yes| parse
    
    parse --> check_parse
    check_parse -->|No| create_new
    check_parse -->|Yes| changed
    create_new --> changed
    
    changed --> get_channel
    get_channel --> check_channel
    
    check_channel -->|Yes| set_channel
    check_channel -->|No| check_tg
    set_channel --> check_tg
    
    check_tg -->|Yes| get_chat
    check_tg -->|No| check_changed
    
    get_chat --> check_chat
    check_chat -->|Yes| set_chat
    check_chat -->|No| check_changed
    
    set_chat --> check_changed
    check_changed -->|Yes| print
    check_changed -->|No| no_patch
    
    print --> cleanup
    no_patch --> cleanup
    cleanup --> return
```

**Sources:** [main/agent/agent_loop.c:91-137]()

## Response Handling

### Session Persistence

After the ReAct loop completes, the agent persists the conversation to SPIFFS and sends the response to the outbound queue [main/agent/agent_loop.c:278-285]().

**Session Save and Response Dispatch**

```mermaid
graph TB
    check_text{"final_text &&<br/>final_text[0] != '\0'?"}
    
    save_user["esp_err_t save_user =<br/>session_append(<br/>  msg.chat_id,<br/>  'user',<br/>  msg.content)"]
    
    save_asst["esp_err_t save_asst =<br/>session_append(<br/>  msg.chat_id,<br/>  'assistant',<br/>  final_text)"]
    
    check_both{"save_user != ESP_OK ||<br/>save_asst != ESP_OK?"}
    
    log_warn["ESP_LOGW: Session save failed"]
    log_ok["ESP_LOGI: Session saved for chat"]
    
    create_out["mimi_msg_t out = {0}<br/>strncpy(out.channel, msg.channel)<br/>strncpy(out.chat_id, msg.chat_id)<br/>out.content = final_text"]
    
    push["err = message_bus_push_outbound(&out)"]
    
    check_push{"err != ESP_OK?"}
    
    drop_final["ESP_LOGW: Outbound queue full<br/>free(final_text)"]
    transfer["final_text = NULL<br/>(ownership transferred)"]
    
    error_path["No final text or error"]
    
    free_final["free(final_text)"]
    
    create_err["mimi_msg_t out = {0}<br/>strncpy channel/chat_id<br/>out.content = strdup(<br/>'Sorry, I encountered an error.')"]
    
    push_err["err = message_bus_push_outbound(&out)"]
    
    cleanup["free(msg.content)<br/>ESP_LOGI: Free PSRAM status"]
    
    check_text -->|Yes| save_user
    check_text -->|No| error_path
    
    save_user --> save_asst
    save_asst --> check_both
    
    check_both -->|Yes| log_warn
    check_both -->|No| log_ok
    
    log_warn --> create_out
    log_ok --> create_out
    
    create_out --> push
    push --> check_push
    
    check_push -->|Yes| drop_final
    check_push -->|No| transfer
    
    drop_final --> cleanup
    transfer --> cleanup
    
    error_path --> free_final
    free_final --> create_err
    create_err --> push_err
    push_err --> cleanup
```

**Sources:** [main/agent/agent_loop.c:276-319]()

## Memory Management

### Buffer Allocation Strategy

**Memory Regions and Lifecycles**

```mermaid
graph TB
    subgraph "PSRAM - Allocated Once at Task Start"
        psram_alloc["heap_caps_calloc(1, size,<br/>MALLOC_CAP_SPIRAM)"]
        
        sys["system_prompt<br/>MIMI_CONTEXT_BUF_SIZE (16KB)<br/>Reused per message"]
        
        hist["history_json<br/>MIMI_LLM_STREAM_BUF_SIZE (32KB)<br/>Reused per message"]
        
        tool["tool_output<br/>TOOL_OUTPUT_SIZE (8KB)<br/>Reused per tool call"]
        
        never_freed["Never freed<br/>(task infinite loop)"]
    end
    
    subgraph "Heap - Dynamic Allocations"
        msg_in["msg.content<br/>From message_bus_pop_inbound()<br/>Freed after processing"]
        
        final["final_text<br/>strdup(resp.text)<br/>Transferred to outbound queue"]
        
        patched["patched_input<br/>cJSON_PrintUnformatted()<br/>Freed after tool_registry_execute()"]
        
        messages_json["messages (cJSON *)<br/>cJSON_Parse(history_json)<br/>cJSON_Delete after ReAct loop"]
    end
    
    subgraph "Stack - FreeRTOS Task Stack"
        local_vars["Local variables:<br/>iteration, sent_working_status,<br/>err, resp, out"]
        
        stack_size["MIMI_AGENT_STACK (24KB)<br/>or fallback sizes<br/>Allocated by FreeRTOS"]
    end
    
    psram_alloc --> sys
    psram_alloc --> hist
    psram_alloc --> tool
    
    sys --> never_freed
    hist --> never_freed
    tool --> never_freed
    
    stack_size --> local_vars
```

**Sources:** [main/agent/agent_loop.c:176-184](), [main/agent/agent_loop.c:214-319]()

## Turn Context Injection

### Context Prompt Format

The `append_turn_context_prompt()` function appends routing metadata to the system prompt to guide tool usage [main/agent/agent_loop.c:76-84](). It includes the `source_channel` and `source_chat_id` and provides specific instructions for the `cron_add` tool [main/agent/agent_loop.c:78-82]().

**Sources:** [main/agent/agent_loop.c:65-89](), [main/agent/agent_loop.c:196-198]()

## Working Status Indicator

### Optional "Working" Status Message

When `MIMI_AGENT_SEND_WORKING_STATUS` is enabled (default = 1), the agent sends a status indicator before the first LLM API call [main/agent/agent_loop.c:220-235](). This message uses the same channel and chat ID as the inbound message [main/agent/agent_loop.c:225-226]().

**Working Status Logic**

```mermaid
graph TB
    loop_start["ReAct loop iteration start"]
    
    check_config{"MIMI_AGENT_SEND_WORKING_STATUS<br/>== 1?"}
    
    check_sent{"!sent_working_status?"}
    
    check_channel{"strcmp(msg.channel,<br/>MIMI_CHAN_SYSTEM) != 0?"}
    
    create_status["mimi_msg_t status = {0}<br/>strncpy(status.channel, msg.channel)<br/>strncpy(status.chat_id, msg.chat_id)"]
    
    alloc_content["status.content =<br/>strdup('🐱mimi is working...')"]
    
    push_status["err = message_bus_push_outbound(&status)"]
    
    set_flag["sent_working_status = true"]
    
    continue["Continue to llm_chat_tools()"]
    
    loop_start --> check_config
    check_config -->|Yes| check_sent
    check_sent -->|Yes| check_channel
    check_channel -->|Yes| create_status
    create_status --> alloc_content
    alloc_content --> push_status
    push_status --> set_flag
    set_flag --> continue
    
    check_config -->|No| continue
    check_sent -->|No| continue
    check_channel -->|No| continue
```

**Sources:** [main/agent/agent_loop.c:220-235](), [main/mimi_config.h:80]()

## Integration Points

### Control Flow Summary

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> Processing: "message_bus_pop_inbound()"
    Processing --> BuildingContext: "context_build_system_prompt()"
    BuildingContext --> LoadingHistory: "session_get_history_json()"
    LoadingHistory --> ReActLoop: "Append user message"
    
    ReActLoop --> CallingLLM: "llm_chat_tools()"
    CallingLLM --> CheckResponse: "Receive llm_response_t"
    CheckResponse --> ExecutingTools: "tool_use=true"
    ExecutingTools --> CallingLLM: "Append results"
    CheckResponse --> SavingSession: "tool_use=false"
    
    SavingSession --> SendingResponse: "session_append()"
    SendingResponse --> Cleanup: "message_bus_push_outbound()"
    Cleanup --> Waiting: "Free msg.content"
```

**Sources:** [main/agent/agent_loop.c:171-324]()

---

# Page: Context Builder

# Context Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)
- [spiffs_data/config/SOUL.md](spiffs_data/config/SOUL.md)
- [spiffs_data/config/USER.md](spiffs_data/config/USER.md)
- [spiffs_data/memory/MEMORY.md](spiffs_data/memory/MEMORY.md)

</details>



This page describes the **Context Builder** component: its role in assembling the LLM system prompt before each agent turn, the sequential sections it produces, and how dynamic turn-specific context is injected. For how the resulting prompt is consumed inside the ReAct loop, see [Agent Loop and ReAct Pattern](5.1). For the tools that are *described* in the prompt, see [Tool System](5.4). For the personality and user files that are *injected* into the prompt, see [Personality and User Files](6.4).

---

## Purpose

The context builder has a single public function, `context_build_system_prompt`, defined in [main/agent/context_builder.c:28-103](). It writes a complete LLM system prompt into a caller-provided buffer. The prompt combines:

- A hardcoded identity and behavioral preamble.
- A tool usage reference section.
- Memory and skills behavioral instructions.
- Dynamic content read from SPIFFS files at call time.

The `agent_loop_task` calls this function once per inbound message, immediately before constructing the LLM request payload [main/agent/agent_loop.c:196-197]().

---

## Buffer and Memory Strategy

The caller is responsible for allocating the output buffer. In the `agent_loop_task`, this buffer is allocated from **PSRAM (SPIRAM)** to preserve internal DRAM [main/agent/agent_loop.c:176-184]().

| Buffer Constant | Value | Source |
|---|---|---|
| `MIMI_CONTEXT_BUF_SIZE` | 16 KB | [main/mimi_config.h:92]() |
| `TOOL_OUTPUT_SIZE` | 8 KB | [main/agent/agent_loop.c:19]() |
| `MIMI_LLM_STREAM_BUF_SIZE` | 32 KB | [main/mimi_config.h:93]() |

The function `context_build_system_prompt` uses local stack buffers for intermediate reads (e.g., `mem_buf` at 4KB, `recent_buf` at 4KB, and `skills_buf` at 2KB) [main/agent/context_builder.c:80-92]().

---

## Assembly Sequence

The prompt is constructed by a single sequential pass. Each section appends to a running byte offset `off`.

**Title: System Prompt Assembly Order**

```mermaid
flowchart TD
    S["context_build_system_prompt(buf, size)"]
    A["1. Static Preamble\n(Identity + Tool Descriptions)"]
    B["2. append_file(MIMI_SOUL_FILE)\nHeader: Personality"]
    C["3. append_file(MIMI_USER_FILE)\nHeader: User Info"]
    D["4. memory_read_long_term()\nHeader: Long-term Memory"]
    E["5. memory_read_recent(days=3)\nHeader: Recent Notes"]
    F["6. skill_loader_build_summary()\nHeader: Available Skills"]
    G["7. append_turn_context_prompt()\n(Injected by agent_loop.c)"]
    H["Final System Prompt Buffer"]

    S --> A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [main/agent/context_builder.c:28-103](), [main/agent/agent_loop.c:65-89](), [main/agent/agent_loop.c:196-197]()

---

## Section Details

### 1. Static Preamble and Tool Registry
[main/agent/context_builder.c:32-73]()

This section defines the agent's identity as **MimiClaw** and provides a manual description of available tools. It instructs the agent on how to use `web_search`, `get_current_time`, and filesystem tools. 

**Note on Time:** The prompt explicitly tells the agent: *"You do NOT have an internal clock — always use this tool [get_current_time] when you need to know the time or date."* [main/agent/context_builder.c:41-42](). This forces the agent to use the time tool to ensure synchronization.

### 2. Personality and User Info
[main/agent/context_builder.c:75-77]()

- **SOUL.md**: Injected from `/spiffs/config/SOUL.md`. Defines the bot's tone (e.g., "Helpful and friendly") [spiffs_data/config/SOUL.md:1-12]().
- **USER.md**: Injected from `/spiffs/config/USER.md`. Contains the user's name and language preferences [spiffs_data/config/USER.md:1-6]().

### 3. Memory and Recent Notes
[main/agent/context_builder.c:79-89]()

- **Long-term Memory**: Reads the contents of `MEMORY.md` via `memory_read_long_term` [main/agent/context_builder.c:81]().
- **Recent Notes**: Reads the last **3 days** of daily notes via `memory_read_recent` [main/agent/context_builder.c:87](). This provides the LLM with context on what happened in the physical world or previous chats recently.

### 4. Turn-Specific Context
[main/agent/agent_loop.c:65-89]()

After the general system prompt is built, the `agent_loop` appends a "Current Turn Context" block. This is critical for the agent to know which channel it is communicating on.

| Field | Source | Purpose |
|---|---|---|
| `source_channel` | `msg->channel` | Tells agent if it's on `telegram` or `websocket`. |
| `source_chat_id` | `msg->chat_id` | Provides the ID needed for `cron_add` or messaging. |

---

## Implementation: The `append_file` Helper

The context builder uses a robust helper to safely read files into the prompt buffer without overflowing.

**Title: append_file Logic (Natural Language to Code Entity)**

```mermaid
flowchart LR
    START["append_file() Call"]
    FOPEN["fopen(path, 'r')"]
    CHECK_F{{"f == NULL?"}}
    HEADER["snprintf(## Header)"]
    FREAD["fread(buf + offset)"]
    NULL_TERM["buf[offset] = '\0'"]
    FCLOSE["fclose(f)"]

    START --> FOPEN
    FOPEN --> CHECK_F
    CHECK_F -- "Yes" --> EXIT["Return Current Offset"]
    CHECK_F -- "No" --> HEADER
    HEADER --> FREAD
    FREAD --> NULL_TERM
    NULL_TERM --> FCLOSE
    FCLOSE --> EXIT
```

Sources: [main/agent/context_builder.c:12-26]()

---

## Context Injection Flow

The following diagram illustrates how the system prompt flows from various SPIFFS files into the `llm_proxy_t` structure.

**Title: Data Flow from SPIFFS to LLM Proxy**

```mermaid
graph TD
    subgraph "SPIFFS Storage"
        SOUL["/config/SOUL.md"]
        USER["/config/USER.md"]
        MEM["/memory/MEMORY.md"]
        DAILY["/memory/daily/YYYY-MM-DD.md"]
        SKILLS["/skills/*.md"]
    end

    subgraph "Code Entity Space"
        CB["context_builder.c\ncontext_build_system_prompt()"]
        AL["agent_loop.c\nagent_loop_task()"]
        SM["session_mgr.c\nsession_get_history_json()"]
        LP["llm_proxy.c\nllm_proxy_chat_completions()"]
    end

    SOUL & USER & MEM & DAILY & SKILLS --> CB
    CB -->|System Prompt| AL
    SM -->|History Messages| AL
    AL -->|llm_request_t| LP
```

Sources: [main/agent/context_builder.c:28-103](), [main/agent/agent_loop.c:196-210](), [main/memory/session_mgr.h:1-20]()

---

## Relationship to Skills System

The Context Builder does not include the *full text* of all skills. Instead, it calls `skill_loader_build_summary` [main/agent/context_builder.c:93]() to list the available skill names and descriptions. The system prompt instructs the agent to use the `read_file` tool to load the full contents of a skill file from `/spiffs/skills/` only when that specific skill is relevant to the user's request [main/agent/context_builder.c:71-73]().

Sources: [main/agent/context_builder.c:70-73](), [main/agent/context_builder.c:91-99](), [main/skills/skill_loader.h:1-10]()

---

# Page: LLM Proxy

# LLM Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/llm/llm_proxy.c](main/llm/llm_proxy.c)
- [main/llm/llm_proxy.h](main/llm/llm_proxy.h)
- [main/tools/tool_web_search.c](main/tools/tool_web_search.c)
- [main/tools/tool_web_search.h](main/tools/tool_web_search.h)

</details>



## Purpose and Scope

The LLM Proxy provides a unified abstraction layer for communicating with Large Language Model APIs. It handles provider-specific message format conversion, HTTP communication (with optional proxy support), and tool-calling protocol translation between Anthropic (Claude) and OpenAI (GPT) formats. The Agent Loop [main/agent/agent_loop.c:116-240]() uses this component to make LLM API calls without needing provider-specific implementation details.

The proxy supports both direct HTTPS connections and proxied connections via a SOCKS5/HTTP CONNECT tunnel, ensuring reliability in restricted network environments.

## Architecture Overview

The LLM Proxy sits between the agent loop (Core 1) and external LLM APIs, translating internal message formats to provider-specific schemas and routing HTTP requests through direct or proxy paths.

### Data Flow and Entity Mapping

The following diagram illustrates how the high-level request flows through specific code entities and functions.

```mermaid
graph TB
    AgentLoop["agent_loop_task<br/>(Core 1)"]
    LLMProxy["llm_chat_tools()<br/>main/llm/llm_proxy.c"]
    ProviderCheck{"provider_is_openai()?"}
    ConvertAnthropic["Use native format<br/>system + messages + tools"]
    ConvertOpenAI["convert_messages_openai()<br/>convert_tools_openai()"]
    BuildRequest["cJSON_CreateObject()<br/>Build POST payload"]
    ProxyCheck{"http_proxy_is_enabled()?"}
    HTTPDirect["llm_http_direct()<br/>esp_http_client"]
    HTTPProxy["llm_http_via_proxy()<br/>proxy_conn_t"]
    APISelect{"s_provider?"}
    Anthropic["api.anthropic.com<br/>/v1/messages"]
    OpenAI["api.openai.com<br/>/v1/chat/completions"]
    ParseResponse["Parse cJSON<br/>Extract text + tool_use blocks"]
    
    AgentLoop -->|"system, messages, tools_json"| LLMProxy
    LLMProxy --> ProviderCheck
    ProviderCheck -->|"false (anthropic)"| ConvertAnthropic
    ProviderCheck -->|"true (openai)"| ConvertOpenAI
    ConvertAnthropic --> BuildRequest
    ConvertOpenAI --> BuildRequest
    BuildRequest --> ProxyCheck
    ProxyCheck -->|"false"| HTTPDirect
    ProxyCheck -->|"true"| HTTPProxy
    HTTPDirect --> APISelect
    HTTPProxy --> APISelect
    APISelect -->|"anthropic"| Anthropic
    APISelect -->|"openai"| OpenAI
    Anthropic --> ParseResponse
    OpenAI --> ParseResponse
    ParseResponse -->|"llm_response_t"| AgentLoop
```

Sources: [main/llm/llm_proxy.c:550-770](), [main/mimi_config.h:85-95]()

## Provider Support

The system supports two LLM providers with automatic format translation:

| Provider | API Endpoint | Default Model | Authentication Header |
|----------|--------------|---------------|----------------------|
| Anthropic | `api.anthropic.com/v1/messages` | `claude-3-5-sonnet-20240620` | `x-api-key: <key>`<br/>`anthropic-version: 2023-06-01` |
| OpenAI | `api.openai.com/v1/chat/completions` | Configurable | `Authorization: Bearer <key>` |

**Provider Selection:**
- Build-time default: `MIMI_LLM_PROVIDER_DEFAULT` in `mimi_config.h` [main/mimi_config.h:86-86]()
- Runtime override: `set_provider <anthropic|openai>` CLI command
- Storage: NVS namespace `MIMI_NVS_LLM` (`"llm_config"`), key `MIMI_NVS_KEY_PROVIDER` (`"provider"`) [main/mimi_config.h:139-152]()
- Runtime state: `s_provider[16]` static variable [main/llm/llm_proxy.c:23-23]()

The active provider is checked via `provider_is_openai()` [main/llm/llm_proxy.c:185-188]() which compares `s_provider` against `"openai"`.

**Provider-specific Functions:**
- `llm_api_url()` - Returns correct API endpoint URL [main/llm/llm_proxy.c:190-193]()
- `llm_api_host()` - Returns hostname for proxy connections [main/llm/llm_proxy.c:195-198]()
- `llm_api_path()` - Returns API path for manual HTTP requests [main/llm/llm_proxy.c:200-203]()

Sources: [main/llm/llm_proxy.c:185-204](), [main/mimi_config.h:85-91]()

## Message Format Conversion

### Anthropic Format (Native)

When using Anthropic, the internal message format maps directly to the API schema. The messages array is deep-copied via `cJSON_Duplicate(messages, 1)` and tools are parsed from the `tools_json` string [main/llm/llm_proxy.c:579-593]().

### OpenAI Format Conversion

When using OpenAI, format conversion occurs via `convert_messages_openai()` and `convert_tools_openai()` [main/llm/llm_proxy.c:366-533]():

**Message Conversion Logic:**
1. The `system_prompt` string is inserted as the first message with `role: "system"` [main/llm/llm_proxy.c:415-420]().
2. Anthropic text blocks are concatenated into a single OpenAI `content` string [main/llm/llm_proxy.c:451-463]().
3. `tool_use` blocks are translated to OpenAI `tool_calls` with nested `function` objects [main/llm/llm_proxy.c:465-492]().
4. `tool_result` blocks are converted to messages with `role: "tool"` and the corresponding `tool_call_id` [main/llm/llm_proxy.c:500-517]().

**Tool Conversion Logic:**
- Anthropic `input_schema` is mapped to OpenAI `parameters` [main/llm/llm_proxy.c:382-382]().
- Each tool is wrapped in a structure containing `{"type": "function", "function": {...}}` [main/llm/llm_proxy.c:387-393]().

Sources: [main/llm/llm_proxy.c:366-533](), [main/llm/llm_proxy.c:568-593]()

## HTTP Communication Paths

### Direct Path (esp_http_client)

When no proxy is enabled, `llm_http_direct()` uses ESP-IDF's standard HTTP client [main/llm/llm_proxy.c:251-284]():

- **Timeout:** 120 seconds [main/llm/llm_proxy.c:260-260]().
- **Buffer Size:** 4096 bytes for TX/RX [main/llm/llm_proxy.c:261-262]().
- **Event Handler:** `http_event_handler()` appends incoming data to a `resp_buf_t` structure [main/llm/llm_proxy.c:174-181]().

### Proxy Path (Manual HTTP)

When `http_proxy_is_enabled()` returns true, `llm_http_via_proxy()` manages the connection [main/llm/llm_proxy.c:288-353]():

1. **Tunneling:** Establishes an HTTPS tunnel using `proxy_conn_open()` [main/llm/llm_proxy.c:296-296]().
2. **Manual Construction:** Manually builds the HTTP POST header string, including provider-specific headers like `x-api-key` or `Authorization` [main/llm/llm_proxy.c:303-322]().
3. **Chunked Decoding:** If the response uses chunked transfer encoding, `resp_buf_decode_chunked()` decodes it in-place within the PSRAM buffer [main/llm/llm_proxy.c:126-170]().

Sources: [main/llm/llm_proxy.c:250-353](), [main/llm/llm_proxy.c:126-170]()

## Memory and Buffer Management

### resp_buf_t Structure

To handle large LLM responses (which can exceed internal RAM), the proxy uses a dynamic buffer allocated in PSRAM [main/llm/llm_proxy.c:86-122]().

```c
typedef struct {
    char *data;    /* Pointer to PSRAM */
    size_t len;    /* Current length */
    size_t cap;    /* Total capacity */
} resp_buf_t;
```

- **Initialization:** `resp_buf_init()` allocates the initial buffer using `MALLOC_CAP_SPIRAM` [main/llm/llm_proxy.c:94-94]().
- **Growth:** `resp_buf_append()` doubles the capacity using `heap_caps_realloc()` when the buffer is full [main/llm/llm_proxy.c:103-108]().
- **Default Size:** `MIMI_LLM_STREAM_BUF_SIZE` is defined as 32KB [main/mimi_config.h:92-92]().

### Response Structure (llm_response_t)

The final parsed response is stored in `llm_response_t` [main/llm/llm_proxy.h:39-45]():

| Field | Type | Description |
|-------|------|-------------|
| `text` | `char*` | Concatenated text content (heap-allocated) |
| `calls` | `llm_tool_call_t[]` | Array of tool calls (max `MIMI_MAX_TOOL_CALLS`) |
| `call_count`| `int` | Number of tools the LLM requested to use |
| `tool_use` | `bool` | True if the LLM requested a tool call |

**Cleanup:** The caller must call `llm_response_free()` to release the `text` and `input` strings allocated on the heap [main/llm/llm_proxy.c:537-548]().

Sources: [main/llm/llm_proxy.c:86-122](), [main/llm/llm_proxy.h:39-45](), [main/mimi_config.h:92]()

## Configuration Management

The proxy initializes its state from build-time secrets and then overrides them with values stored in NVS.

### Initialization Flow

```mermaid
graph LR
    subgraph Storage["Storage Space"]
        Secrets["mimi_config.h / mimi_secrets.h"]
        NVS["NVS Namespace: llm_config"]
    end

    subgraph Logic["llm_proxy_init()"]
        LoadSecrets["Load MIMI_SECRET_API_KEY<br/>Load MIMI_SECRET_MODEL"]
        OpenNVS["nvs_open(MIMI_NVS_LLM)"]
        Override["nvs_get_str(MIMI_NVS_KEY_API_KEY)<br/>nvs_get_str(MIMI_NVS_KEY_MODEL)"]
    end

    subgraph Runtime["Runtime State"]
        s_api_key["s_api_key[320]"]
        s_model["s_model[64]"]
    end

    Secrets --> LoadSecrets
    LoadSecrets --> s_api_key
    LoadSecrets --> s_model
    NVS --> OpenNVS
    OpenNVS --> Override
    Override --> s_api_key
    Override --> s_model
```

Sources: [main/llm/llm_proxy.c:207-247](), [main/mimi_config.h:139-156]()

### Runtime Update Functions

| Function | NVS Key | Description |
|----------|---------|-------------|
| `llm_set_api_key()` | `api_key` | Updates `s_api_key` and persists to NVS [main/llm/llm_proxy.c:774-785](). |
| `llm_set_model()` | `model` | Updates `s_model` and persists to NVS [main/llm/llm_proxy.c:787-798](). |
| `llm_set_provider()` | `provider` | Updates `s_provider` and persists to NVS [main/llm/llm_proxy.c:800-811](). |

Sources: [main/llm/llm_proxy.c:774-811](), [main/mimi_config.h:149-152]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main/agent/agent_loop.h](main/agent/agent_loop.h)
- [main/agent/context_builder.h](main/agent/context_builder.h)
- [main/cron/cron_service.c](main/cron/cron_service.c)
- [main/llm/llm_proxy.h](main/llm/llm_proxy.h)
- [main/tools/tool_cron.c](main/tools/tool_cron.c)
- [main/tools/tool_files.c](main/tools/tool_files.c)
- [main/tools/tool_files.h](main/tools/tool_files.h)
- [main/tools/tool_get_time.c](main/tools/tool_get_time.c)
- [main/tools/tool_get_time.h](main/tools/tool_get_time.h)
- [main/tools/tool_gpio.c](main/tools/tool_gpio.c)
- [main/tools/tool_registry.c](main/tools/tool_registry.c)
- [main/tools/tool_registry.h](main/tools/tool_registry.h)
- [main/tools/tool_web_search.c](main/tools/tool_web_search.c)
- [main/tools/tool_web_search.h](main/tools/tool_web_search.h)

</details>



The Tool System provides extensible capabilities for the AI agent through a centralized registry of executable tools. Tools enable the agent to interact with external services (web search), manipulate files on SPIFFS, control hardware GPIO, schedule tasks, and query system time. The tool system implements the protocol layer between LLM tool calls and actual execution, handling JSON serialization, error handling, and result formatting.

---

## Tool Registry Architecture

The tool registry acts as a centralized dispatcher that maps tool names to execution handlers. It maintains a JSON description of all available tools for presentation to the LLM and routes execution requests to the appropriate implementation via `tool_registry_execute`.

Title: Tool Registry Dispatch Flow
```mermaid
graph TB
    subgraph "Tool Registry Core [tool_registry.c]"
        Registry["s_tools[MAX_TOOLS]"]
        ToolsJSON["s_tools_json<br/>(cached JSON string)"]
        ExecuteDispatch["tool_registry_execute()"]
    end
    
    subgraph "External Tools"
        WebSearch["tool_web_search_execute()"]
        Time["tool_get_time_execute()"]
    end
    
    subgraph "File System Tools [tool_files.c]"
        ReadFile["tool_read_file_execute()"]
        WriteFile["tool_write_file_execute()"]
        EditFile["tool_edit_file_execute()"]
        ListDir["tool_list_dir_execute()"]
    end
    
    subgraph "Scheduling Tools [tool_cron.c]"
        CronAdd["tool_cron_add_execute()"]
        CronList["tool_cron_list_execute()"]
        CronRemove["tool_cron_remove_execute()"]
    end
    
    subgraph "Hardware Tools [tool_gpio.c]"
        GPIOWrite["tool_gpio_write_execute()"]
        GPIORead["tool_gpio_read_execute()"]
        GPIOReadAll["tool_gpio_read_all_execute()"]
    end
    
    Registry --> ToolsJSON
    Registry --> ExecuteDispatch
    
    ExecuteDispatch --> WebSearch
    ExecuteDispatch --> Time
    ExecuteDispatch --> ReadFile
    ExecuteDispatch --> WriteFile
    ExecuteDispatch --> EditFile
    ExecuteDispatch --> ListDir
    ExecuteDispatch --> CronAdd
    ExecuteDispatch --> CronList
    ExecuteDispatch --> CronRemove
    ExecuteDispatch --> GPIOWrite
    ExecuteDispatch --> GPIORead
    ExecuteDispatch --> GPIOReadAll
```

Sources: [main/tools/tool_registry.c:15-29](), [main/tools/tool_registry.c:55-180]()

---

## Tool Protocol and Data Structures

### LLM Tool Call Structure

Tool calls from the LLM are represented by the `llm_tool_call_t` structure, which contains the tool ID, name, and JSON-encoded input parameters:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `char[64]` | Unique identifier (e.g., `"toolu_xxx"`) |
| `name` | `char[32]` | Tool name (e.g., `"web_search"`) |
| `input` | `char*` | Heap-allocated JSON string with parameters |
| `input_len` | `size_t` | Length of input JSON |

Sources: [main/llm/llm_proxy.h:32-37]()

### LLM Response Structure

The `llm_response_t` structure aggregates text responses and tool calls from the LLM:

| Field | Type | Description |
|-------|------|-------------|
| `text` | `char*` | Accumulated text blocks |
| `text_len` | `size_t` | Length of text |
| `calls` | `llm_tool_call_t[]` | Array of tool calls (max `MIMI_MAX_TOOL_CALLS`) |
| `call_count` | `int` | Number of tool calls in response |
| `tool_use` | `bool` | True if stop reason is `"tool_use"` |

Sources: [main/llm/llm_proxy.h:39-45]()

### Tool Execution Protocol

Each tool implements the same execution signature defined in `mimi_tool_t`:

```c
typedef esp_err_t (*mimi_tool_fn)(const char *input_json, char *output, size_t output_size);
```

- **Input:** JSON string with tool-specific parameters.
- **Output:** Human-readable result string written to the provided buffer.
- **Return:** `ESP_OK` on success, error code on failure.

Sources: [main/tools/tool_registry.h:15-22](), [main/tools/tool_web_search.h:12-19]()

---

## Available Tools

### External Service Tools

| Tool | Description | Input Parameters | Output Format |
|------|-------------|------------------|---------------|
| `web_search` | Search the web via Tavily (preferred) or Brave | `{"query": "string"}` | Formatted list of up to 5 results with title, URL, snippet |
| `get_current_time` | Fetch current date/time via HTTP and update system clock | `{}` | Local time string: `YYYY-MM-DD HH:MM:SS TZ (Weekday)` |

**Search Provider Priority:**
1. **Tavily API** (`MIMI_SECRET_TAVILY_KEY`) - preferred for LLM-optimized results.
2. **Brave Search API** (`MIMI_SECRET_SEARCH_KEY`) - fallback provider.

Sources: [main/tools/tool_web_search.c:16-24](), [main/tools/tool_web_search.c:53-95](), [main/tools/tool_get_time.c:160-179]()

### File System Tools

All file operations are constrained to the SPIFFS partition and validated against path traversal (`..`).

| Tool | Description | Input Parameters | Constraints |
|------|-------------|------------------|-------------|
| `read_file` | Read file content from SPIFFS | `{"path": "string"}` | Max 32KB per read |
| `write_file` | Write/overwrite file on SPIFFS | `{"path": "string", "content": "string"}` | Requires absolute path |
| `edit_file` | Find-and-replace first occurrence | `{"path": "string", "old_string": "string", "new_string": "string"}` | Max file size 32KB |
| `list_dir` | List files with optional prefix | `{"prefix": "string"}` | Defaults to all files |

Sources: [main/tools/tool_files.c:15-31](), [main/tools/tool_files.c:35-67](), [main/tools/tool_files.c:118-217]()

### Scheduling Tools

Managed by the `cron_service`, these tools allow the agent to trigger future actions.

| Tool | Description | Input Parameters | Behavior |
|------|-------------|------------------|----------|
| `cron_add` | Schedule a task | `{"name": "string", "schedule_type": "every"|"at", "message": "string", ...}` | Injects message into bus at trigger time |
| `cron_list` | List active jobs | `{}` | Returns IDs, schedules, and last run times |
| `cron_remove` | Delete a job | `{"job_id": "8-char-hex"}` | Persists changes to `cron.json` |

Sources: [main/tools/tool_cron.c:14-117](), [main/cron/cron_service.c:177-212]()

### Hardware Tools

GPIO access is restricted by a policy layer to prevent interference with system pins (Flash, PSRAM, USB).

| Tool | Description | Input Parameters | Policy |
|------|-------------|------------------|--------|
| `gpio_write` | Set pin level | `{"pin": int, "state": 0\|1}` | Only allowed pins in `MIMI_GPIO_ALLOWED_CSV` |
| `gpio_read` | Get pin level | `{"pin": int}` | Switches pin to input mode |
| `gpio_read_all`| Get all allowed pins | `{}` | Iterates through whitelist |

Sources: [main/tools/tool_gpio.c:21-73](), [main/tools/tool_gpio.c:118-194]()

---

## Tool Execution Flow

The following diagram maps the transition from Natural Language intent to the execution of C code entities.

Title: Agent to SPIFFS Execution Flow
```mermaid
sequenceDiagram
    participant LLM as "LLM Proxy [llm_proxy.c]"
    participant Agent as "Agent Loop [agent_loop.c]"
    participant Registry as "Tool Registry [tool_registry.c]"
    participant FileTool as "File Tool [tool_files.c]"
    participant SPIFFS as "SPIFFS Partition"

    LLM->>Agent: Returns tool_use stop_reason
    Agent->>Agent: Parse tool_use blocks from JSON
    Agent->>Registry: tool_registry_execute("read_file", "{\"path\":\"/spiffs/SOUL.md\"}")
    Registry->>Registry: Lookup mimi_tool_t in s_tools
    Registry->>FileTool: tool_read_file_execute(input_json, output_buf)
    FileTool->>FileTool: validate_path("/spiffs/SOUL.md")
    FileTool->>SPIFFS: fopen(), fread()
    SPIFFS-->>FileTool: File Bytes
    FileTool-->>Registry: "I am MimiClaw..." (Result String)
    Registry-->>Agent: Result String
    Agent->>LLM: Next Turn: Tool result context
```

Sources: [main/llm/llm_proxy.h:58-61](), [main/tools/tool_registry.c:198-218](), [main/tools/tool_files.c:35-67]()

---

## Tool Initialization and Registration

During `app_main`, the `tool_registry_init` function is called to populate the internal `s_tools` array.

Title: Tool Registration and Schema Caching
```mermaid
graph LR
    subgraph "Initialization [tool_registry.c]"
        Init["tool_registry_init()"]
        Reg["register_tool()"]
        Build["build_tools_json()"]
    end

    subgraph "Code Entities"
        WS["tool_web_search_init()"]
        GT["tool_get_time_execute"]
        RF["tool_read_file_execute"]
        CA["tool_cron_add_execute"]
    end

    Init --> WS
    Init --> Reg
    Reg --> Build
    Build -->|"Cached String"| JSON["s_tools_json"]
    
    Reg -.->|"Pointer to"| GT
    Reg -.->|"Pointer to"| RF
    Reg -.->|"Pointer to"| CA
```

**Key Implementation Details:**
1. **Registration:** `register_tool` copies the `mimi_tool_t` struct into the static `s_tools` array [main/tools/tool_registry.c:21-29]().
2. **Schema Caching:** `build_tools_json` pre-renders the entire toolset into a single JSON string used in LLM system prompts [main/tools/tool_registry.c:31-53]().
3. **Web Search Setup:** `tool_web_search_init` resolves API keys from NVS or build-time secrets to determine the active provider [main/tools/tool_web_search.c:53-95]().

Sources: [main/tools/tool_registry.c:55-180](), [main/tools/tool_web_search.c:53-95]()

---

## Tool System Summary

The Tool System provides a robust, extensible framework for AI agent capabilities:

- **Unified Interface:** All tools use a standard JSON-in, String-out protocol.
- **Security:** Path validation for files and pin-policy validation for GPIO prevent unauthorized access [main/tools/tool_files.c:20-31]().
- **Persistence:** Cron jobs are serialized to `cron.json` on SPIFFS to survive reboots [main/cron/cron_service.c:177-212]().
- **Flexibility:** Search providers and API keys can be updated at runtime via CLI/NVS without reflashing [main/tools/tool_web_search.c:63-77]().

Sources: [main/tools/tool_files.c:20-31](), [main/cron/cron_service.c:177-212](), [main/tools/tool_web_search.c:63-77]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/skills/skill_loader.c](main/skills/skill_loader.c)
- [main/skills/skill_loader.h](main/skills/skill_loader.h)
- [spiffs_data/skills/daily-briefing.md](spiffs_data/skills/daily-briefing.md)
- [spiffs_data/skills/gpio-control.md](spiffs_data/skills/gpio-control.md)
- [spiffs_data/skills/skill-creator.md](spiffs_data/skills/skill-creator.md)
- [spiffs_data/skills/weather.md](spiffs_data/skills/weather.md)

</details>



The Skills System provides a mechanism for the AI agent to learn and execute complex workflows through natural language instructions stored as Markdown files. Unlike **Tools**, which are compiled C functions for atomic actions (e.g., `web_search`, `gpio_write`), **Skills** are runtime-editable guidance files that teach the agent how to combine multiple tools to achieve a specific goal.

## Distinction from Tools

| Aspect | Skills | Tools |
|--------|--------|-------|
| **Storage** | `/spiffs/skills/*.md` | Compiled into firmware |
| **Format** | Markdown (H1 title + description) | JSON schema + C function |
| **Purpose** | Task workflow instructions | Concrete action execution |
| **Runtime Editable** | Yes (via `write_file`) | No (requires rebuild) |
| **Discovery** | `skill_loader_build_summary()` | `tool_registry` array |

**Sources:** [main/skills/skill_loader.c:11-14](), [main/skills/skill_loader.h:6-20]()

---

## Skill Architecture and Data Flow

Skills are stored on the SPIFFS partition and indexed during the construction of every system prompt. This ensures the agent is always aware of its available capabilities without exhausting the LLM's context window with full instruction sets.

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language skill files in SPIFFS are transformed into code entities and injected into the Agent's reasoning loop.

**Skill Injection Pipeline**
```mermaid
graph TD
    subgraph "SPIFFS Storage [/spiffs/skills/]"
        F1["weather.md"]
        F2["gpio-control.md"]
        F3["daily-briefing.md"]
    end

    subgraph "Code Entity Space (C Functions)"
        SLI["skill_loader_init()"]
        SLBS["skill_loader_build_summary()"]
        EXT["extract_title()"]
        EXD["extract_description()"]
        CB["context_build_system_prompt()"]
    end

    subgraph "Agent Space (LLM Context)"
        SP["System Prompt"]
        SKL["## Available Skills List"]
    end

    F1 & F2 & F3 --> SLBS
    SLBS --> EXT
    SLBS --> EXD
    EXT & EXD --> SLBS
    SLBS -- "Returns formatted string" --> CB
    CB --> SP
    SP --> SKL
```
**Sources:** [main/skills/skill_loader.c:16-40](), [main/skills/skill_loader.c:101-160](), [main/skills/skill_loader.h:12-20]()

---

## Initialization and Loading

The skills system is initialized via `skill_loader_init()`. At startup, it scans the `/spiffs/skills/` directory to verify the presence of skill files.

### `skill_loader_init`
- **Function**: `skill_loader_init(void)` [main/skills/skill_loader.c:16-40]()
- **Process**:
  1. Opens the SPIFFS base directory using `opendir(MIMI_SPIFFS_BASE)` [main/skills/skill_loader.c:20]().
  2. Iterates through entries using `readdir()` [main/skills/skill_loader.c:28]().
  3. Filters for files that start with `skills/` and end with `.md` [main/skills/skill_loader.c:31-32]().
  4. Logs the total count of discovered skills [main/skills/skill_loader.c:38]().

### Summary Generation
To keep the system prompt efficient, the system does not include full skill contents. Instead, `skill_loader_build_summary()` creates a concise index.

1. **Title Extraction**: `extract_title()` parses the first line of the file, expecting a `# Title` format [main/skills/skill_loader.c:48-64]().
2. **Description Extraction**: `extract_description()` captures text between the title and the first blank line or section header (`##`) [main/skills/skill_loader.c:69-99]().
3. **Formatting**: The summary is appended to the buffer in the format:
   `- **Title**: Description (read with: read_file /spiffs/skills/name.md)` [main/skills/skill_loader.c:150-152]().

**Sources:** [main/skills/skill_loader.c:48-160](), [main/skills/skill_loader.h:12-20]()

---

## Built-in Skills

MimiClaw comes with several standard skills defined in `/spiffs/skills/`.

| Skill | Purpose | Key Tools Used |
|-------|---------|----------------|
| **Daily Briefing** | Compiles morning updates from news, weather, and memory. | `get_current_time`, `web_search`, `read_file` |
| **GPIO Control** | Provides logic for interacting with hardware pins safely. | `gpio_read`, `gpio_write`, `gpio_read_all` |
| **Weather** | Fetches and formats weather data for the user. | `web_search`, `get_current_time` |
| **Skill Creator** | Instructions for the agent to create *new* skills. | `write_file` |

### GPIO Control Logic
The `gpio-control.md` skill instructs the agent on safety boundaries (e.g., avoiding flash pins 6-11) and verification steps, such as reading a pin after writing to it to confirm state changes [spiffs_data/skills/gpio-control.md:21-25](), [spiffs_data/skills/gpio-control.md:19-19]().

### Skill Creator Logic
The `skill-creator.md` skill defines the standard format for new skills:
1. **Title**: `# Clear Name` [spiffs_data/skills/skill-creator.md:11-11]()
2. **Description**: Brief paragraph [spiffs_data/skills/skill-creator.md:12-12]()
3. **When to use**: Trigger conditions [spiffs_data/skills/skill-creator.md:13-13]()
4. **How to use**: Step-by-step instructions [spiffs_data/skills/skill-creator.md:14-14]()
5. **Example**: Concrete tool call sequences [spiffs_data/skills/skill-creator.md:15-15]()

**Sources:** [spiffs_data/skills/gpio-control.md:1-38](), [spiffs_data/skills/skill-creator.md:1-28](), [spiffs_data/skills/daily-briefing.md:1-23](), [spiffs_data/skills/weather.md:1-19]()

---

## Skill Execution Flow

When a user interacts with the agent, the skills guide the agent's "ReAct" (Reason + Act) loop.

**Agent-Skill Interaction Diagram**
```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent (LLM)"
    participant S as "Skill System"
    participant T as "Tools (C Code)"

    U->>A: "Turn on the LED on pin 5"
    Note over A: Sees "GPIO Control" in System Prompt Summary
    A->>T: "read_file(\"/spiffs/skills/gpio-control.md\")"
    T-->>A: "Markdown Content (Instructions)"
    Note over A: Follows "How to use" steps in skill
    A->>T: "gpio_write({\"pin\": 5, \"state\": 1})"
    T-->>A: "Success"
    A->>T: "gpio_read({\"pin\": 5})"
    T-->>A: "State: 1"
    A->>U: "LED on pin 5 is now ON. Confirmed HIGH."
```

**Sources:** [spiffs_data/skills/gpio-control.md:12-20](), [main/skills/skill_loader.c:150-152]()

---

## Implementation Details

### Skill File Parsing Rules
The `skill_loader.c` implementation uses standard file I/O to parse Markdown headers:

- **Header Parsing**: `extract_title` looks for the `# ` prefix and trims trailing whitespace/newlines [main/skills/skill_loader.c:51-63]().
- **Description Parsing**: `extract_description` reads until a blank line (`\n`) or a sub-header (`##`) is encountered [main/skills/skill_loader.c:78-81](). It replaces internal newlines with spaces to maintain a single-line summary [main/skills/skill_loader.c:87-89]().

### Memory Constraints
- The summary buffer size is passed to `skill_loader_build_summary` [main/skills/skill_loader.c:101]().
- If the buffer is full, the summary is truncated [main/skills/skill_loader.c:117]().
- Individual line reads are limited to 256 bytes [main/skills/skill_loader.c:72]().

**Sources:** [main/skills/skill_loader.c:48-99](), [main/skills/skill_loader.c:101-160]()

---

# Page: Storage and Memory

# Storage and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/mimi.c](main/mimi.c)
- [main/mimi_config.h](main/mimi_config.h)

</details>



MimiClaw employs a two-tier persistent storage architecture to manage configuration and application data on the ESP32-S3's flash memory. **NVS (Non-Volatile Storage)** handles runtime configuration that can be updated via serial commands, while **SPIFFS (Serial Peripheral Interface Flash File System)** stores all application data including personality files, conversation history, and memory files. This page provides an overview of both storage systems, their initialization, and how they integrate with the system's memory architecture.

For detailed information on specific aspects of storage:
- File organization and directory structure: see [SPIFFS Filesystem](#6.1)
- Memory files and daily notes: see [Memory Store and Daily Notes](#6.2)
- Conversation history management: see [Session Management](#6.3)
- Personality and user profile files: see [Personality and User Files](#6.4)

---

## Storage System Overview

MimiClaw uses two independent flash storage subsystems, each serving distinct purposes:

```mermaid
graph TB
    subgraph "Flash Memory Partitions"
        subgraph "NVS Partition (Config Storage)"
            [nvs_flash] --> "wifi_config: SSID, password"
            [nvs_flash] --> "tg_config: bot_token"
            [nvs_flash] --> "feishu_config: app_id, app_secret"
            [nvs_flash] --> "llm_config: api_key, model, provider"
            [nvs_flash] --> "proxy_config: host, port, proxy_type"
            [nvs_flash] --> "search_config: search_key, tavily_key"
        end
        
        subgraph "SPIFFS Partition (App Data)"
            [MIMI_SPIFFS_CONFIG_DIR] --> "SOUL.md, USER.md"
            [MIMI_SPIFFS_MEMORY_DIR] --> "MEMORY.md, YYYY-MM-DD.md"
            [MIMI_SPIFFS_SESSION_DIR] --> "tg_12345.jsonl"
            [MIMI_SKILLS_PREFIX] --> "*.md skill files"
            [MIMI_CRON_FILE] --> "cron.json"
            [MIMI_HEARTBEAT_FILE] --> "HEARTBEAT.md"
        end
    end
    
    subgraph "Access Entities"
        [mimi_secrets_h] -->|"Compile-time fallback"| [nvs_flash]
        [serial_cli] -->|"set_* commands"| [nvs_flash]
        
        [agent_loop_task] -->|"Read context"| [MIMI_SPIFFS_CONFIG_DIR]
        [agent_loop_task] -->|"Read/update memory"| [MIMI_SPIFFS_MEMORY_DIR]
        [session_mgr] -->|"Load history"| [MIMI_SPIFFS_SESSION_DIR]
        [skill_loader] -->|"Load skills"| [MIMI_SKILLS_PREFIX]
        
        [cron_service] -->|"Schedule jobs"| [MIMI_CRON_FILE]
    end
```

**Storage System Overview**

Sources: [main/mimi_config.h:102-156](), [main/mimi.c:32-63]()

---

## NVS Flash Storage

NVS provides key-value storage for runtime configuration with 6 separate namespaces. Configuration values stored in NVS override build-time defaults from `mimi_secrets.h`, allowing reconfiguration without recompilation.

### NVS Namespaces

| Namespace | Purpose | Keys |
|-----------|---------|------|
| `wifi_config` | WiFi credentials | `ssid`, `password` |
| `tg_config` | Telegram bot | `bot_token` |
| `feishu_config` | Feishu bot | `app_id`, `app_secret` |
| `llm_config` | LLM provider | `api_key`, `model`, `provider` |
| `proxy_config` | HTTP/SOCKS5 proxy | `host`, `port`, `proxy_type` |
| `search_config` | Web search APIs | `search_key`, `tavily_key` |

### NVS Initialization

The system initializes NVS before any other subsystem in `app_main` [main/mimi.c:121-121](). If the NVS partition is corrupted or truncated, it is automatically erased and reinitialized:

```mermaid
graph TD
    [app_main] --> [init_nvs]
    [init_nvs] --> [nvs_flash_init]
    [nvs_flash_init] --> CheckErr{"Error?"}
    CheckErr -->|"ESP_ERR_NVS_NO_FREE_PAGES"| [nvs_flash_erase]
    [nvs_flash_erase] --> [nvs_flash_init_retry]
    [nvs_flash_init_retry] --> Done["Return ESP_OK"]
    CheckErr -->|"ESP_OK"| Done
```

**NVS Initialization Flow**

Sources: [main/mimi.c:32-41]()

### NVS Configuration Constants

All NVS namespace and key names are defined as preprocessor constants in `mimi_config.h` to ensure consistency across the codebase:

```c
// Namespaces - from mimi_config.h:136-141
#define MIMI_NVS_WIFI      "wifi_config"
#define MIMI_NVS_TG        "tg_config"
#define MIMI_NVS_FEISHU    "feishu_config"
#define MIMI_NVS_LLM       "llm_config"
#define MIMI_NVS_PROXY     "proxy_config"
#define MIMI_NVS_SEARCH    "search_config"

// Keys - from mimi_config.h:144-156
#define MIMI_NVS_KEY_SSID            "ssid"
#define MIMI_NVS_KEY_PASS            "password"
#define MIMI_NVS_KEY_TG_TOKEN        "bot_token"
#define MIMI_NVS_KEY_API_KEY         "api_key"
```

Sources: [main/mimi_config.h:136-156]()

---

## SPIFFS Flash Storage

SPIFFS provides a POSIX-like filesystem mounted at `/spiffs` for all application data. The filesystem supports up to 10 concurrent file handles [main/mimi.c:48-48]() and automatically formats the partition if mounting fails [main/mimi.c:49-49]().

### SPIFFS Directory Structure

```mermaid
graph TB
    [MIMI_SPIFFS_BASE] --> [MIMI_SPIFFS_CONFIG_DIR]
    [MIMI_SPIFFS_BASE] --> [MIMI_SPIFFS_MEMORY_DIR]
    [MIMI_SPIFFS_BASE] --> [MIMI_SPIFFS_SESSION_DIR]
    [MIMI_SPIFFS_BASE] --> [MIMI_SKILLS_PREFIX]
    [MIMI_SPIFFS_BASE] --> [MIMI_CRON_FILE]
    [MIMI_SPIFFS_BASE] --> [MIMI_HEARTBEAT_FILE]
    
    [MIMI_SPIFFS_CONFIG_DIR] --> [MIMI_SOUL_FILE]
    [MIMI_SPIFFS_CONFIG_DIR] --> [MIMI_USER_FILE]
    
    [MIMI_SPIFFS_MEMORY_DIR] --> [MIMI_MEMORY_FILE]
    [MIMI_SPIFFS_MEMORY_DIR] --> "YYYY-MM-DD.md (Daily Notes)"
```

**SPIFFS Directory Structure**

Sources: [main/mimi_config.h:103-125]()

### SPIFFS Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_SPIFFS_BASE` | `/spiffs` | Mount point |
| `MIMI_SPIFFS_CONFIG_DIR` | `/spiffs/config` | Personality files |
| `MIMI_SPIFFS_MEMORY_DIR` | `/spiffs/memory` | Memory and daily notes |
| `MIMI_SPIFFS_SESSION_DIR` | `/spiffs/sessions` | Conversation histories |
| `MIMI_SKILLS_PREFIX` | `/spiffs/skills/` | Skill definition files |
| `MIMI_CRON_FILE` | `/spiffs/cron.json` | Scheduled tasks |
| `MIMI_HEARTBEAT_FILE` | `/spiffs/HEARTBEAT.md` | Proactive task checklist |

Sources: [main/mimi_config.h:103-125]()

---

## RAM Architecture

MimiClaw utilizes the ESP32-S3's internal DRAM and external PSRAM (8MB) for distinct allocation strategies. PSRAM is prioritized for large buffers like LLM context building, while DRAM is used for performance-critical task stacks.

### Memory Allocation Strategy

```mermaid
graph TB
    subgraph "PSRAM (External 8MB)"
        [MIMI_CONTEXT_BUF_SIZE] --> "System Prompt Construction (16KB)"
        [MIMI_LLM_STREAM_BUF_SIZE] --> "LLM Stream Handling (32KB)"
    end
    
    subgraph "DRAM (Internal)"
        [MIMI_AGENT_STACK] --> "agent_loop_task (24KB)"
        [MIMI_TG_POLL_STACK] --> "telegram_bot (12KB)"
        [MIMI_FEISHU_POLL_STACK] --> "feishu_bot (12KB)"
        [MIMI_OUTBOUND_STACK] --> "outbound_dispatch_task (12KB)"
        [MIMI_CLI_STACK] --> "serial_cli (4KB)"
    end
```

**RAM Allocation Strategy**

### Memory Budget Constants

| Constant | Value | Purpose | Memory Type |
|----------|-------|---------|-------------|
| `MIMI_CONTEXT_BUF_SIZE` | 16KB | System prompt buffer | PSRAM |
| `MIMI_LLM_STREAM_BUF_SIZE` | 32KB | LLM streaming buffer | PSRAM |
| `MIMI_AGENT_STACK` | 24KB | Agent task stack | DRAM |
| `MIMI_TG_POLL_STACK` | 12KB | Telegram polling stack | DRAM |
| `MIMI_FEISHU_POLL_STACK` | 12KB | Feishu polling stack | DRAM |
| `MIMI_OUTBOUND_STACK` | 12KB | Outbound dispatch stack | DRAM |
| `MIMI_CLI_STACK` | 4KB | Serial CLI stack | DRAM |

Sources: [main/mimi_config.h:74-133](), [main/mimi.c:115-119]()

---

## Configuration Precedence

MimiClaw uses a two-tier configuration system where runtime values override build-time defaults.

1. **Build-time Defaults**: Defined in `mimi_secrets.h` or `mimi_config.h` [main/mimi_config.h:5-48]().
2. **Runtime Overrides**: Stored in NVS namespaces [main/mimi_config.h:136-141]().
3. **CLI Access**: The `serial_cli` provides commands to update NVS at runtime, which take effect after service restart or reboot.

Sources: [main/mimi_config.h:1-48](), [main/mimi.c:121-142]()

---

## File Size and Limits

### Session History
- **Max messages per session**: 20 (defined by `MIMI_SESSION_MAX_MSGS` [main/mimi_config.h:111-111]()).
- **Format**: JSONL (JSON Lines) - one message per line.
- **Naming**: `tg_<chat_id>.jsonl` for Telegram, `fs_<chat_id>.jsonl` for Feishu.

### Cron Jobs
- **Max scheduled jobs**: 16 (defined by `MIMI_CRON_MAX_JOBS` [main/mimi_config.h:115-115]()).
- **Storage**: Single JSON file at `MIMI_CRON_FILE`.

### Heartbeat
- **Interval**: 30 minutes (defined by `MIMI_HEARTBEAT_INTERVAL_MS` [main/mimi_config.h:118-118]()).
- **File**: `MIMI_HEARTBEAT_FILE` acts as a checklist for proactive agent triggers.

Sources: [main/mimi_config.h:111-118]()

---

## Summary

MimiClaw's storage architecture separates concerns between configuration (NVS) and application data (SPIFFS). The system initializes these components in `app_main` [main/mimi.c:121-123]() before starting high-level services like the `agent_loop_task` [main/mimi.c:179-179]().

For implementation details on specific storage subsystems, refer to:
- [SPIFFS Filesystem](#6.1) for file organization
- [Memory Store and Daily Notes](#6.2) for memory management
- [Session Management](#6.3) for conversation history
- [Personality and User Files](#6.4) for identity configuration

---

# Page: SPIFFS Filesystem

# SPIFFS Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/mimi_config.h](main/mimi_config.h)
- [spiffs_data/config/SOUL.md](spiffs_data/config/SOUL.md)
- [spiffs_data/config/USER.md](spiffs_data/config/USER.md)
- [spiffs_data/memory/MEMORY.md](spiffs_data/memory/MEMORY.md)

</details>



This page documents the SPIFFS (Serial Peripheral Interface Flash File System) partition used by MimiClaw for persistent application data storage. SPIFFS provides file-based storage for the bot's memory, conversation history, personality configuration, scheduled tasks, and skills.

For runtime configuration storage using NVS flash, see [Configuration Constants](#10.1). For higher-level memory management operations, see [Memory Store and Daily Notes](#6.2).

---

## Overview

SPIFFS is a lightweight filesystem designed for embedded flash storage on ESP32 devices. MimiClaw uses SPIFFS as its primary application data store, mounted at `/spiffs` (defined by `MIMI_SPIFFS_BASE`). This partition is separate from NVS (Non-Volatile Storage) which handles runtime configuration like WiFi credentials and API keys. [main/mimi_config.h:103-103](), [main/mimi_config.h:135-142]()

**Key characteristics:**
- Wear-leveling filesystem optimized for flash memory. [main/mimi.c:43-50]()
- Format-on-mount-failure for automatic recovery. [main/mimi.c:49-50]()
- Partition size allocated at build time in `partitions.csv`.
- Maximum 10 concurrent file handles (`max_files = 10`). [main/mimi.c:48-48]()

**Storage vs Configuration:**

| Storage Type | Use Case | Format | Examples |
|--------------|----------|--------|----------|
| **SPIFFS** | Application data | Text files (.md, .json, .jsonl) | `MEMORY.md`, sessions, skills, cron jobs |
| **NVS** | Runtime config | Key-value pairs | WiFi SSID, API keys, model selection |

Sources: [main/mimi.c:43-63](), [main/mimi_config.h:103-125](), [main/mimi_config.h:135-156]()

---

## Initialization

### Mounting Process

SPIFFS initialization occurs during the core infrastructure phase in `app_main`, specifically via the `init_spiffs()` function. This must succeed before any subsystems that depend on file storage (like `memory_store` or `session_mgr`) are initialized. [main/mimi.c:123-129]()

The following diagram illustrates the initialization flow and the relationship between system functions and the underlying VFS (Virtual File System).

**Initialization Flow (Code Space)**
```mermaid
sequenceDiagram
    participant M as "app_main()"
    participant I as "init_spiffs()"
    participant V as "esp_vfs_spiffs_register()"
    participant S as "SPIFFS Partition"
    
    M->>I: Call init_spiffs()
    I->>V: Pass esp_vfs_spiffs_conf_t
    V->>S: Mount /spiffs
    
    alt Mount Success
        S-->>V: OK
        V-->>I: ESP_OK
    else Mount Fail (Corrupt)
        V->>S: Format Partition
        S-->>V: Formatted
        V->>S: Retry Mount
        S-->>V: OK
        V-->>I: ESP_OK
    end
    
    I->>I: esp_spiffs_info() to log usage
    I-->>M: Return ESP_OK
```

**Configuration parameters:**
The `esp_vfs_spiffs_conf_t` structure in `init_spiffs` defines the mount behavior:
- `base_path`: Set to `MIMI_SPIFFS_BASE` (`/spiffs`). [main/mimi_config.h:103-103](), [main/mimi.c:46-46]()
- `max_files`: Set to 10. [main/mimi.c:48-48]()
- `format_if_mount_failed`: Set to `true` to ensure the system boots even if the filesystem is corrupted. [main/mimi.c:49-49]()

Sources: [main/mimi.c:43-63](), [main/mimi_config.h:103-103]()

---

## Directory Structure

### Filesystem Layout

MimiClaw organizes data into four primary directories under the `/spiffs` root.

```mermaid
graph TD
    subgraph "SPIFFS Root (/spiffs)"
        C["/config"]
        M["/memory"]
        S["/sessions"]
        K["/skills"]
        CR["cron.json"]
        HB["HEARTBEAT.md"]
    end

    C --> SO["SOUL.md"]
    C --> US["USER.md"]
    
    M --> MY["MEMORY.md"]
    M --> DN["YYYY-MM-DD.md (Daily Notes)"]
    
    S --> TG["tg_12345.jsonl"]
    S --> FS["fs_67890.jsonl"]
    
    K --> SK["*.md (Skill Files)"]

    style C stroke-dasharray: 5 5
    style M stroke-dasharray: 5 5
    style S stroke-dasharray: 5 5
    style K stroke-dasharray: 5 5
```

### Directory Purposes

| Directory | Constant | Purpose | File Types |
|-----------|----------|---------|------------|
| `/spiffs/config/` | `MIMI_SPIFFS_CONFIG_DIR` | Bot identity and user profile. [main/mimi_config.h:104]() | `.md` |
| `/spiffs/memory/` | `MIMI_SPIFFS_MEMORY_DIR` | Long-term memory and daily notes. [main/mimi_config.h:105]() | `.md` |
| `/spiffs/sessions/` | `MIMI_SPIFFS_SESSION_DIR` | Conversation history per chat. [main/mimi_config.h:106]() | `.jsonl` |
| `/spiffs/skills/` | `MIMI_SKILLS_PREFIX` | Specialized behavior instructions. [main/mimi_config.h:124]() | `.md` |

Sources: [main/mimi_config.h:103-125]()

---

## File Organization

### Configuration Files (`/config`)

These files define the "identity" of the system and the user. They are read by the context builder to form the system prompt.

- **`SOUL.md`**: Defines the bot's personality, values, and behavior guidelines. [spiffs_data/config/SOUL.md:1-12]()
- **`USER.md`**: Stores user-specific information like name, language, and timezone. [spiffs_data/config/USER.md:1-6]()

Sources: [main/mimi_config.h:108-109](), [spiffs_data/config/SOUL.md:1-12](), [spiffs_data/config/USER.md:1-6]()

### Memory and Daily Notes (`/memory`)

- **`MEMORY.md`**: Used for long-term storage of facts learned by the agent. [spiffs_data/memory/MEMORY.md:1-4]()
- **Daily Notes**: Files named by date (e.g., `2024-05-20.md`) that log daily activities and interactions.

The agent typically loads `MEMORY.md` and the most recent daily notes into its context to maintain continuity. [main/mimi_config.h:107-110]()

Sources: [main/mimi_config.h:105-107](), [spiffs_data/memory/MEMORY.md:1-4]()

### Session Files (`/sessions`)

Conversation history is stored in `.jsonl` (JSON Lines) format. Each line is a single message object.
- **Naming**: Files are prefixed by channel (e.g., `tg_` for Telegram) followed by the unique `chat_id`.
- **Retention**: History is limited to the last 20 messages (`MIMI_SESSION_MAX_MSGS`) to stay within memory limits. [main/mimi_config.h:111-111]()

Sources: [main/mimi_config.h:106-111]()

### System Files (Root)

- **`cron.json`**: Stores scheduled tasks for the `cron_service`. [main/mimi_config.h:114-114]()
- **`HEARTBEAT.md`**: A checklist used by the `heartbeat` service to trigger proactive agent actions. [main/mimi_config.h:117-117]()

Sources: [main/mimi_config.h:113-118]()

---

## Data Flow and Constraints

The following diagram maps how the AI Agent interacts with the SPIFFS filesystem through various software components.

**Natural Language Space to Code Entity Space**
```mermaid
graph LR
    subgraph "Natural Language / User Interaction"
        U["User Message"]
        P["Personality (SOUL.md)"]
        F["Facts/Memory (MEMORY.md)"]
    end

    subgraph "Code Entity Space (main/)"
        AL["agent_loop_task"]
        CB["context_builder (internal)"]
        SM["session_mgr.c"]
        MS["memory_store.c"]
    end

    subgraph "SPIFFS Storage (/spiffs)"
        S_SESS["/sessions/*.jsonl"]
        S_CONF["/config/SOUL.md"]
        S_MEM["/memory/MEMORY.md"]
    end

    U --> AL
    AL --> SM
    SM -->|"Write/Append"| S_SESS
    
    AL --> CB
    CB -->|"Read"| S_CONF
    CB -->|"Read"| S_MEM
    CB -->|"Read"| S_SESS
    
    AL --> MS
    MS -->|"Write"| S_MEM
```

### Storage Constraints

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_CONTEXT_BUF_SIZE` | 16 KB | Max size of combined text loaded from SPIFFS for LLM prompt. [main/mimi_config.h:110]() |
| `MIMI_SESSION_MAX_MSGS` | 20 | Maximum number of messages stored per chat session. [main/mimi_config.h:111]() |
| `MIMI_CRON_MAX_JOBS` | 16 | Limit on scheduled tasks in `cron.json`. [main/mimi_config.h:115]() |

Sources: [main/mimi_config.h:110-115]()

---

## Usage in app_main

The filesystem is a foundational component. Its initialization status determines if higher-level services can start.

```c
/* main/mimi.c:123-138 */
ESP_ERROR_CHECK(init_spiffs());

/* Subsystems requiring SPIFFS */
ESP_ERROR_CHECK(memory_store_init());
ESP_ERROR_CHECK(skill_loader_init());
ESP_ERROR_CHECK(session_mgr_init());
ESP_ERROR_CHECK(cron_service_init());
ESP_ERROR_CHECK(heartbeat_init());
```

If `init_spiffs()` fails, the `ESP_ERROR_CHECK` macro will trigger a system abort and reboot, as the agent cannot function without its memory and configuration. [main/mimi.c:123-123]()

Sources: [main/mimi.c:120-138]()

---

# Page: Memory Store and Daily Notes

# Memory Store and Daily Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/memory/memory_store.c](main/memory/memory_store.c)
- [main/memory/memory_store.h](main/memory/memory_store.h)
- [main/memory/session_mgr.c](main/memory/session_mgr.c)
- [main/memory/session_mgr.h](main/memory/session_mgr.h)
- [spiffs_data/config/SOUL.md](spiffs_data/config/SOUL.md)
- [spiffs_data/config/USER.md](spiffs_data/config/USER.md)
- [spiffs_data/memory/MEMORY.md](spiffs_data/memory/MEMORY.md)

</details>



The memory store provides persistent memory capabilities for MimiClaw through plain-text files stored on the SPIFFS flash partition. This system allows the AI agent to maintain long-term facts in `MEMORY.md` and track temporal events in daily notes (`YYYY-MM-DD.md`), enabling continuity across conversations and reboots.

---

## Overview

MimiClaw's memory system is managed by the `memory_store` component, which abstracts file operations on SPIFFS.

| File Type | Purpose | Retention |
|-----------|---------|-----------|
| `MEMORY.md` | Long-term facts about user, preferences, and important context | Permanent until manually edited |
| `YYYY-MM-DD.md` | Daily event log with timestamped entries | Last 3 days loaded into context |

Sources: [main/memory/memory_store.c:1-10](), [main/memory/memory_store.h:1-32]()

---

## Memory Storage Architecture

The following diagram maps the relationship between the Natural Language memory files and the Code entities that manage them.

**Code Entity to File Space Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space (main/memory/)"
        MS_INIT["memory_store_init()"]
        READ_LT["memory_read_long_term()"]
        WRITE_LT["memory_write_long_term()"]
        READ_REC["memory_read_recent()"]
        APPEND_TODAY["memory_append_today()"]
    end

    subgraph "Natural Language Space (SPIFFS)"
        M_DIR["/spiffs/memory/"]
        LT_FILE["MEMORY.md"]
        D_FILE1["2024-05-20.md"]
        D_FILE2["2024-05-19.md"]
        
        M_DIR --> LT_FILE
        M_DIR --> D_FILE1
        M_DIR --> D_FILE2
    end

    READ_LT -.-> LT_FILE
    WRITE_LT -.-> LT_FILE
    READ_REC -.-> D_FILE1
    READ_REC -.-> D_FILE2
    APPEND_TODAY -.-> D_FILE1
    
    subgraph "Constants (mimi_config.h)"
        C1["MIMI_MEMORY_FILE"]
        C2["MIMI_SPIFFS_MEMORY_DIR"]
    end
    
    C1 -.-> LT_FILE
    C2 -.-> M_DIR
```

Sources: [main/memory/memory_store.c:30-107](), [main/memory/memory_store.h:6-32]()

---

## Long-term Memory (MEMORY.md)

### Implementation and Access
`MEMORY.md` is the primary sink for facts the agent deems important for the long term. It is stored at the path defined by `MIMI_MEMORY_FILE` [main/memory/memory_store.c:32]().

- **Reading:** `memory_read_long_term` opens the file in read mode (`"r"`) and loads the content into a provided buffer [main/memory/memory_store.c:30-42]().
- **Writing:** `memory_write_long_term` opens the file in write mode (`"w"`), effectively overwriting existing content with the new memory string [main/memory/memory_store.c:44-55]().

### Initial State
At deployment, `MEMORY.md` is typically empty or contains a placeholder header. The agent is expected to populate this file as it learns about the user [spiffs_data/memory/MEMORY.md:1-4]().

Sources: [main/memory/memory_store.c:30-55](), [spiffs_data/memory/MEMORY.md:1-4]()

---

## Daily Notes System

Daily notes provide a chronological log of events. Files are named using the format `YYYY-MM-DD.md` and stored in `MIMI_SPIFFS_MEMORY_DIR` [main/memory/memory_store.c:63]().

### Appending Today's Notes
The function `memory_append_today` handles the creation and updating of the daily log:
1. It generates a date string using `get_date_str` [main/memory/memory_store.c:59-60]().
2. It attempts to open the file in append mode (`"a"`) [main/memory/memory_store.c:65]().
3. If the file does not exist, it creates it and writes a Markdown header with the date [main/memory/memory_store.c:68-73]().
4. It appends the new note followed by a newline [main/memory/memory_store.c:76-77]().

### Context Loading (Recency Window)
To keep the LLM context manageable, only the most recent notes are loaded. The `memory_read_recent` function iterates backward from the current date for a specified number of days (default 3) [main/memory/memory_store.c:81-107](). It concatenates these files using a `---` separator [main/memory/memory_store.c:96-98]().

Sources: [main/memory/memory_store.c:57-107](), [main/memory/memory_store.h:23-31]()

---

## Data Flow: Agent Memory Update

When the AI Agent decides to "remember" something, it triggers a tool execution (such as `write_file`) that interacts with the memory store files on SPIFFS.

**Agent to Memory Data Flow**
```mermaid
sequenceDiagram
    participant A as "agent_loop_task"
    participant T as "tool_registry_execute"
    participant M as "memory_store.c"
    participant F as "SPIFFS (Flash)"

    A->>T: Call "write_file" (path="/spiffs/memory/MEMORY.md")
    Note over T: Tools interpret path as<br/>direct SPIFFS file access
    T->>M: memory_write_long_term(content)
    M->>F: fopen(MIMI_MEMORY_FILE, "w")
    F-->>M: File Descriptor
    M->>F: fputs(content, f)
    F-->>M: Success
    M-->>T: ESP_OK
    T-->>A: Tool Output: "File updated"
```

Sources: [main/memory/memory_store.c:44-55](), [main/memory/memory_store.h:18-20]()

---

## Session Management

While `memory_store.c` handles facts and notes, `session_mgr.c` handles the raw conversation history for different chat interfaces (e.g., Telegram).

### Session Storage Format
Sessions are stored as JSONL (JSON Lines) files in `MIMI_SPIFFS_SESSION_DIR` [main/memory/session_mgr.c:16-17](). Each line contains a JSON object with `role`, `content`, and a timestamp `ts` [main/memory/session_mgr.c:36-41]().

### History Retrieval
When building context for the LLM, `session_get_history_json` reads the session file and implements a ring buffer to return only the most recent `max_msgs` [main/memory/session_mgr.c:53-126](). It filters out timestamps to provide a clean JSON array of roles and content for the LLM [main/memory/session_mgr.c:97-105]().

**Session Lifecycle**
| Function | Description |
|---|---|
| `session_append` | Adds a message to the `.jsonl` file [main/memory/session_mgr.c:25-51]() |
| `session_get_history_json` | Loads last N messages into a JSON string [main/memory/session_mgr.c:53-126]() |
| `session_clear` | Deletes the session file for a specific `chat_id` [main/memory/session_mgr.c:128-138]() |
| `session_list` | Scans SPIFFS and logs all active session files [main/memory/session_mgr.c:140-165]() |

Sources: [main/memory/session_mgr.c:1-165](), [main/memory/session_mgr.h:1-40]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/memory/memory_store.c](main/memory/memory_store.c)
- [main/memory/memory_store.h](main/memory/memory_store.h)
- [main/memory/session_mgr.c](main/memory/session_mgr.c)
- [main/memory/session_mgr.h](main/memory/session_mgr.h)

</details>



This page documents the per-chat session history system: how conversation turns are stored on SPIFFS, how the agent loop loads and appends history, and how history is bounded to a maximum window size.

**Related pages:**
- [Memory Store and Daily Notes](#6.2) — Long-term AI memory that persists facts across sessions
- [SPIFFS Filesystem](#6.1) — Underlying filesystem architecture
- [Serial CLI](#4.4) — CLI commands for session inspection and management
- [Agent Loop and ReAct Pattern](#5.1) — How sessions integrate with the AI processing loop

---

## Overview

Each communication channel and chat identifier pair (e.g., `tg_12345`) gets a dedicated session file on SPIFFS. The session file stores a rolling window of conversation turns as newline-delimited JSON (JSONL). Before each LLM call, the agent loop reads the last N turns from this file and constructs a `messages` array with the conversation history, giving the model conversational context. After the agent produces a final text response, both the user message and the assistant reply are appended to the session file.

**Key characteristics:**

- **Per-chat isolation**: Each `chat_id` has its own independent session file [main/memory/session_mgr.c:14-17]().
- **Rolling window**: History is capped at a maximum number of messages (default: 20) [main/memory/session_mgr.c:66]().
- **JSONL format**: Each line is a self-contained JSON object representing one turn [main/memory/session_mgr.c:36-47]().
- **Dual-role storage**: Only `user` and `assistant` roles are persisted; tool interactions are ephemeral.

The `session_mgr` module at [main/memory/session_mgr.c]() owns all reads and writes.

Sources: [main/memory/session_mgr.c:1-51](), [main/memory/session_mgr.c:66-68]()

---

## Storage Location and File Naming

Session files are stored in the `/spiffs/sessions/` directory. Each chat gets a file named after its `chat_id` with a channel prefix.

**Storage layout:**

| Item | Value | Source |
|---|---|---|
| Base directory | `/spiffs/sessions` | [main/memory/session_mgr.c:16]() |
| File naming pattern | `tg_<chat_id>.jsonl` | [main/memory/session_mgr.c:16]() |
| Example (Telegram) | `/spiffs/sessions/tg_12345.jsonl` | [main/memory/session_mgr.c:16]() |
| Max Message Cap | 20 | [main/memory/session_mgr.c:66]() |

The `session_path` function constructs the full path using the `MIMI_SPIFFS_SESSION_DIR` constant [main/memory/session_mgr.c:14-17]().

Sources: [main/memory/session_mgr.c:14-17](), [main/memory/session_mgr.c:66-68]()

---

## JSONL File Format

Each line in the session file is a self-contained JSON object. Sessions use newline-delimited JSON (JSONL) format, where each line is an independent JSON object that can be parsed in isolation using `cJSON_Parse` [main/memory/session_mgr.c:77]().

**Example session file (`tg_12345.jsonl`):**

```json
{"role":"user","content":"Hello","ts":1700000000}
{"role":"assistant","content":"Hi there!","ts":1700000005}
```

**Field definitions [main/memory/session_mgr.c:36-40]():**

| Field | Type | Description |
|---|---|---|
| `role` | string | Either `"user"` or `"assistant"` |
| `content` | string | The plain-text message body |
| `ts` | number | Unix timestamp (seconds since epoch) |

Only the top-level human-readable conversation is persisted via `session_append` [main/memory/session_mgr.c:25-51](). Intermediate tool calls and ReAct loop internals are not saved to the `.jsonl` file.

Sources: [main/memory/session_mgr.c:36-47](), [main/memory/session_mgr.c:71-87]()

---

## History Window and Message Cap

Session history is bounded by a maximum message count to prevent unbounded growth and manage token usage efficiently.

**Configuration constants:**

| Constant | Value | Purpose |
|---|---|---|
| `MIMI_SESSION_MAX_MSGS` | 20 | Max messages to return in history [main/memory/session_mgr.c:66]() |

**Bounding behavior:**

When reading session history, `session_get_history_json()` performs these steps:

1. Opens the session file for reading [main/memory/session_mgr.c:58]().
2. Reads lines into a ring buffer of `cJSON` objects [main/memory/session_mgr.c:66-87]().
3. If the file contains more than `max_msgs`, the oldest entries in the ring buffer are overwritten [main/memory/session_mgr.c:81-86]().
4. Constructs a final JSON array containing only `role` and `content` fields [main/memory/session_mgr.c:91-105]().

This ensures that the LLM only receives the most recent context, keeping prompt sizes manageable.

Sources: [main/memory/session_mgr.c:53-126]()

---

## Implementation Detail: Code Entity Space

The following diagrams map the session management logic to specific functions and files within the codebase.

**Diagram: Session Data Flow**

```mermaid
graph TD
    subgraph "Agent Loop Space"
        agent_task["agent_loop_task()"]
    end

    subgraph "Session Manager Space (session_mgr.c)"
        append["session_append()"]
        get_hist["session_get_history_json()"]
        path_gen["session_path()"]
    end

    subgraph "Storage Space"
        spiffs["SPIFFS File System"]
        file["tg_12345.jsonl"]
    end

    agent_task -- "1. Load History" --> get_hist
    agent_task -- "2. Save Turn" --> append
    get_hist -- "Construct Path" --> path_gen
    append -- "Construct Path" --> path_gen
    path_gen -- "snprintf(buf, size, ...)" --> spiffs
    get_hist -- "fgets(line, ...)" --> file
    append -- "fprintf(f, ..., line)" --> file
```

Sources: [main/memory/session_mgr.c:14-51](), [main/memory/session_mgr.c:53-126]()

**Diagram: History Retrieval Logic**

```mermaid
flowchart TD
    start["session_get_history_json()"] --> open["fopen(path, 'r')"]
    open --> loop["Read Line (fgets)"]
    loop --> parse["cJSON_Parse()"]
    parse --> ring["Add to Ring Buffer messages[MIMI_SESSION_MAX_MSGS]"]
    ring --> check_eof{"End of File?"}
    check_eof -- "No" --> loop
    check_eof -- "Yes" --> build["Build JSON Array from Ring Buffer"]
    build --> cleanup["Delete cJSON objects"]
    cleanup --> finish["Return JSON String"]
```

Sources: [main/memory/session_mgr.c:53-126]()

---

## Management and Inspection

The system provides utility functions and CLI commands to manage these files.

### Session Listing
The `session_list()` function scans the `/spiffs/sessions` directory (or the base SPIFFS directory if the flat structure requires it) and logs all files matching the `tg_*.jsonl` pattern using `readdir()` [main/memory/session_mgr.c:140-165]().

### Session Clearing
The `session_clear()` function deletes a specific session file using the standard `remove()` call [main/memory/session_mgr.c:128-138]().

| Function | Description | Source |
|---|---|---|
| `session_list()` | Logs all active session files to console | [main/memory/session_mgr.c:140-165]() |
| `session_clear(chat_id)` | Deletes a session file via `remove(path)` | [main/memory/session_mgr.c:128-138]() |
| `session_mgr_init()` | Initializes the manager and logs session dir | [main/memory/session_mgr.c:19-23]() |

Sources: [main/memory/session_mgr.c:19-23](), [main/memory/session_mgr.c:128-165]()

---

# Page: Personality and User Files

# Personality and User Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)
- [spiffs_data/config/SOUL.md](spiffs_data/config/SOUL.md)
- [spiffs_data/config/USER.md](spiffs_data/config/USER.md)
- [spiffs_data/memory/MEMORY.md](spiffs_data/memory/MEMORY.md)

</details>



This page documents `SOUL.md` and `USER.md`, the two foundational identity files that define the bot's personality and user profile. These files are loaded at the start of every agent conversation turn to establish behavioral context.

For information about long-term memory and daily notes, see [6.2 Memory Store and Daily Notes](). For session-specific conversation history, see [6.3 Session Management](). For general SPIFFS filesystem structure, see [6.1 SPIFFS Filesystem]().

---

## Overview

MimiClaw uses two bootstrap files stored in `/spiffs/config/` to establish core identity information that persists across all conversations:

| File | Purpose | Loaded When | Editable |
|------|---------|-------------|----------|
| `SOUL.md` | Bot personality and behavior rules | Every agent turn | Via CLI or file tools |
| `USER.md` | User profile, preferences, language | Every agent turn | Via CLI or file tools |

These files are **always loaded** before processing any message, providing consistent context that shapes the agent's responses. Unlike session history (which is chat-specific) or daily notes (which are time-specific), these files define identity that spans all interactions.

Sources: [main/agent/context_builder.c:75-77](), [main/mimi_config.h:104-109]()

---

## File Locations and Configuration Constants

### Natural Language to Code Entity Mapping: Storage

The following diagram associates the logical file concepts with the specific macro definitions and filesystem paths used in the C implementation.

```mermaid
graph LR
    subgraph "Code Constants (mimi_config.h)"
        BASE["MIMI_SPIFFS_BASE<br/>'/spiffs'"]
        CONFIG_DIR["MIMI_SPIFFS_CONFIG_DIR<br/>'/spiffs/config'"]
        SOUL_FILE["MIMI_SOUL_FILE<br/>'/spiffs/config/SOUL.md'"]
        USER_FILE["MIMI_USER_FILE<br/>'/spiffs/config/USER.md'"]
    end
    
    subgraph "SPIFFS Implementation"
        ROOT["VFS Root"]
        CONFIG["Config Folder"]
        SOUL["SOUL.md Entity"]
        USER["USER.md Entity"]
    end
    
    BASE --> CONFIG_DIR
    CONFIG_DIR --> SOUL_FILE
    CONFIG_DIR --> USER_FILE
    
    ROOT --> CONFIG
    CONFIG --> SOUL
    CONFIG --> USER
    
    SOUL_FILE -.->|"defines path for fopen()"| SOUL
    USER_FILE -.->|"defines path for fopen()"| USER
```

**Configuration Constants**

The file paths are defined as compile-time constants in the configuration header:

```c
#define MIMI_SPIFFS_BASE             "/spiffs"
#define MIMI_SPIFFS_CONFIG_DIR       MIMI_SPIFFS_BASE "/config"
#define MIMI_SOUL_FILE               MIMI_SPIFFS_CONFIG_DIR "/SOUL.md"
#define MIMI_USER_FILE               MIMI_SPIFFS_CONFIG_DIR "/USER.md"
```

Sources: [main/mimi_config.h:103-109]()

---

## SOUL.md - Bot Personality

### Purpose

`SOUL.md` contains the bot's core personality definition. It is the "internal monologue" or "character sheet" for the AI. It typically includes:

- Identity and name
- Behavioral rules (e.g., "be concise")
- Values (e.g., "transparency in actions")
- Communication style guidelines

### Default Implementation

The default `SOUL.md` defines MimiClaw as a personal AI assistant running on an ESP32-S3, emphasizing helpfulness, curiosity, and privacy.

Sources: [spiffs_data/config/SOUL.md:1-12]()

### Usage in Context Building

The `context_build_system_prompt` function in `context_builder.c` loads `SOUL.md` using the `append_file` helper. It is inserted early in the prompt to ensure the LLM adopts the persona before processing specific user data.

Sources: [main/agent/context_builder.c:75-76](), [main/agent/context_builder.c:12-26]()

---

## USER.md - User Profile

### Purpose

`USER.md` stores information about the human user. While `MEMORY.md` tracks dynamic facts learned during conversation, `USER.md` is intended for the core profile.

### Default Structure

The default file provides a template for the agent to fill:
- Name: (not set)
- Language: Chinese / English
- Timezone: (not set)

Sources: [spiffs_data/config/USER.md:1-6]()

### Relationship to MEMORY.md

| File | Code Reference | Purpose |
|------|----------------|---------|
| `USER.md` | `MIMI_USER_FILE` | Core identity and preferences |
| `MEMORY.md` | `MIMI_SPIFFS_MEMORY_DIR "/MEMORY.md"` | Dynamic facts learned over time |

Sources: [main/agent/context_builder.c:60-61](), [main/agent/context_builder.c:77]()

---

## Context Integration Flow

### Natural Language to Code Entity Mapping: Prompt Construction

This diagram shows how natural language personality files are ingested by C functions to produce the final `system_prompt` buffer sent to the `llm_proxy`.

```mermaid
sequenceDiagram
    participant AL as "agent_loop_task"
    participant CB as "context_builder.c"
    participant VFS as "esp_vfs_spiffs"
    participant BUF as "PSRAM Buffer (MIMI_CONTEXT_BUF_SIZE)"
    
    AL->>CB: "context_build_system_prompt(buf, size)"
    
    Note over CB, BUF: 1. Write Hardcoded Base Instructions
    CB->>BUF: "snprintf(MimiClaw base instructions)"
    
    Note over CB, VFS: 2. Load Personality
    CB->>VFS: "fopen(MIMI_SOUL_FILE, 'r')"
    VFS-->>CB: "FILE pointer"
    CB->>BUF: "append_file() -> '## Personality' header"
    CB->>VFS: "fread() contents into buf"
    
    Note over CB, VFS: 3. Load User Profile
    CB->>VFS: "fopen(MIMI_USER_FILE, 'r')"
    VFS-->>CB: "FILE pointer"
    CB->>BUF: "append_file() -> '## User Info' header"
    CB->>VFS: "fread() contents into buf"
    
    Note over CB, BUF: 4. Load Dynamic Memory
    CB->>CB: "memory_read_long_term()"
    CB->>BUF: "append '## Long-term Memory'"
    
    CB-->>AL: "return ESP_OK (buffer populated)"
```

**Loading Order in `context_build_system_prompt`:**

1. **Base System Prompt**: Defines MimiClaw and available tools (web_search, gpio, etc.). [main/agent/context_builder.c:32-73]()
2. **Personality**: Content of `SOUL.md`. [main/agent/context_builder.c:76]()
3. **User Info**: Content of `USER.md`. [main/agent/context_builder.c:77]()
4. **Long-term Memory**: Content of `MEMORY.md`. [main/agent/context_builder.c:81-83]()
5. **Recent Notes**: Last 3 days of daily notes. [main/agent/context_builder.c:87-89]()
6. **Skills**: Summaries of available skills via `skill_loader_build_summary`. [main/agent/context_builder.c:93-99]()

Sources: [main/agent/context_builder.c:28-103]()

---

## Technical Implementation Details

### The `append_file` Helper

This function is critical for merging SPIFFS files into the PSRAM context buffer. It handles file opening, header insertion, and null-termination.

```c
static size_t append_file(char *buf, size_t size, size_t offset, const char *path, const char *header)
{
    FILE *f = fopen(path, "r");
    if (!f) return offset; // Gracefully skip if file is missing

    if (header && offset < size - 1) {
        offset += snprintf(buf + offset, size - offset, "\n## %s\n\n", header);
    }

    size_t n = fread(buf + offset, 1, size - offset - 1, f);
    offset += n;
    buf[offset] = '\0';
    fclose(f);
    return offset;
}
```

Sources: [main/agent/context_builder.c:12-26]()

### Memory Allocation

Because the system prompt can be large (defined by `MIMI_CONTEXT_BUF_SIZE`), the `agent_loop_task` allocates the `system_prompt` buffer from **PSRAM** using `MALLOC_CAP_SPIRAM` to avoid exhausting internal DRAM.

Sources: [main/agent/agent_loop.c:175-184]()

---

## Editing and Customization

### Agent-Driven Updates

The agent is explicitly instructed in the base system prompt to update its memory. It can use the following tools to modify its personality or user profile:

- `read_file`: To inspect current settings. [main/agent/context_builder.c:43]()
- `write_file`: To overwrite the profile or soul file. [main/agent/context_builder.c:44]()
- `edit_file`: To perform targeted find-and-replace updates (e.g., updating a user's name in `USER.md`). [main/agent/context_builder.c:45]()

### Manual Customization

Developers can modify the initial personality by editing the files in the `spiffs_data/config/` directory before building and flashing the SPIFFS image.

Sources: [spiffs_data/config/SOUL.md:1-12](), [spiffs_data/config/USER.md:1-6]()

---

## Summary of File Roles

| Role | Filename | Context Header |
|------|----------|----------------|
| **Identity** | `SOUL.md` | `## Personality` |
| **User Data** | `USER.md` | `## User Info` |
| **Facts** | `MEMORY.md` | `## Long-term Memory` |
| **Logs** | `YYYY-MM-DD.md` | `## Recent Notes` |

Sources: [main/agent/context_builder.c:76-88]()

---

# Page: Autonomous Systems

# Autonomous Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



This document covers MimiClaw's autonomous behavior capabilities: the **Cron Scheduler** and **Heartbeat Service**. These systems enable the AI agent to operate proactively without user input, executing scheduled tasks and monitoring persistent checklists.

For information about the AI agent's reactive message processing, see [AI Agent System](#5). For details about persistent storage of memory files, see [Storage and Memory](#6).

---

## Purpose and Architecture

MimiClaw's autonomous systems provide two distinct mechanisms for proactive agent behavior:

| System | Purpose | Trigger Mechanism | Persistence |
|--------|---------|-------------------|-------------|
| **Cron Scheduler** | Execute tasks at specific intervals or timestamps | Time-based polling (60s interval) | `/spiffs/cron.json` |
| **Heartbeat Service** | Monitor and act on persistent task checklist | Periodic polling (30min interval) | `/spiffs/HEARTBEAT.md` |

Both systems inject messages into the agent loop through the `message_bus`, causing the AI to "wake up" and process tasks autonomously. The agent has full tool access during autonomous execution, enabling complex workflows like web searches, file operations, and further task scheduling.

**Sources:** [main/cron/cron_service.h:29-42](), [main/bus/message_bus.h:12-19](), [main/tools/tool_cron.h:1-23]()

---

## System Overview

The following diagram illustrates how autonomous triggers move from background tasks through the message bus into the AI Agent.

### Autonomous Data Flow
```mermaid
graph TB
    subgraph "Autonomous Trigger Sources"
        CronTask["cron_service_task<br/>(FreeRTOS Task)<br/>60s check interval"]
        HeartbeatTask["heartbeat_task<br/>(FreeRTOS Task)<br/>30min check interval"]
    end
    
    subgraph "Persistent Storage - SPIFFS"
        CronFile["/spiffs/cron.json<br/>Max 16 jobs<br/>Recurring + one-shot"]
        HeartbeatFile["/spiffs/HEARTBEAT.md<br/>Markdown checklist"]
    end
    
    subgraph "Trigger Decision Logic"
        CronCheck["cron_check_and_fire()<br/>Compare time(NULL)<br/>vs next_run"]
        HeartbeatCheck["heartbeat_check_pending()<br/>Parse markdown<br/>Find unchecked tasks"]
    end
    
    subgraph "Message Injection"
        MsgBus["message_bus_push_inbound()<br/>MIMI_CHAN_SYSTEM<br/>chat_id: 'cron' or 'heartbeat'"]
    end
    
    subgraph "Agent Processing"
        AgentLoop["agent_loop_task<br/>Pop inbound message<br/>Execute ReAct loop"]
    end
    
    CronTask -->|"Every 60s"| CronFile
    CronFile --> CronCheck
    CronCheck -->|"Job due"| MsgBus
    
    HeartbeatTask -->|"Every 30min"| HeartbeatFile
    HeartbeatFile --> HeartbeatCheck
    HeartbeatCheck -->|"Unchecked items found"| MsgBus
    
    MsgBus -->|"Inbound queue"| AgentLoop
    AgentLoop -->|"Update state"| CronFile
    AgentLoop -->|"Update checklist"| HeartbeatFile
```

**Sources:** [main/bus/message_bus.h:7-19](), [main/cron/cron_service.h:14-27](), [main/bus/message_bus.c:25-32]()

---

## Cron Scheduler

The cron scheduler enables time-based task execution through a persistent job queue. Jobs can be **recurring** (`CRON_KIND_EVERY`) or **one-shot** (`CRON_KIND_AT`).

### Architecture and Data Flow

```mermaid
sequenceDiagram
    participant Agent as agent_loop_task
    participant CronTool as tool_cron_add_execute<br/>tool_cron.h
    participant CronService as cron_service_task<br/>cron_service.c
    participant MsgBus as message_bus.c
    
    Agent->>CronTool: Request tool call<br/>"remind me in 1 hour"
    CronTool->>CronTool: cron_add_job()<br/>Generate 8-char ID
    CronTool-->>Agent: Return success + ID
    
    loop Every 60 seconds
        CronService->>CronService: cron_check_and_fire()<br/>Compare time(NULL) vs next_run
        
        alt Job is due
            CronService->>MsgBus: message_bus_push_inbound()<br/>channel="system", chat_id="cron"
            MsgBus->>Agent: Pop message & process
            CronService->>CronService: Update next_run or delete
        end
    end
```

**Sources:** [main/cron/cron_service.h:8-27](), [main/tools/tool_cron.h:1-23](), [main/bus/message_bus.c:25-32]()

### Cron Job Definition

Jobs are managed using the `cron_job_t` structure [main/cron/cron_service.h:14-27]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | char[9] | 8-char hex ID + null [main/cron/cron_service.h:15]() |
| `kind` | cron_kind_t | `CRON_KIND_EVERY` (0) or `CRON_KIND_AT` (1) [main/cron/cron_service.h:18]() |
| `interval_s` | uint32_t | Seconds between runs (for EVERY) [main/cron/cron_service.h:19]() |
| `at_epoch` | int64_t | Unix timestamp (for AT) [main/cron/cron_service.h:20]() |
| `message` | char[256] | Text injected into agent loop [main/cron/cron_service.h:21]() |
| `channel` | char[16] | Reply channel (default `MIMI_CHAN_SYSTEM`) [main/cron/cron_service.h:22]() |
| `next_run` | int64_t | Calculated next execution timestamp [main/cron/cron_service.h:25]() |

### Cron Tools

The AI agent manages the schedule through the following tool interfaces:

*   **`cron_add`**: Adds a new job to the persistent store via `tool_cron_add_execute`. [main/tools/tool_cron.h:10]()
*   **`cron_list`**: Returns a list of all active jobs via `tool_cron_list_execute`. [main/tools/tool_cron.h:16]()
*   **`cron_remove`**: Deletes a job by its 8-character ID via `tool_cron_remove_execute`. [main/tools/tool_cron.h:22]()

For details on the JSON format and job limits, see [Cron Scheduler](#7.1).

---

## Heartbeat Service

The heartbeat service monitors `HEARTBEAT.md` for uncompleted tasks. It acts as a persistent "to-do" list that the agent checks periodically.

### Trigger Logic

The service runs a background task that polls every 30 minutes. It uses logic to parse the markdown file and find unchecked tasks. A trigger is generated if any line represents a pending item (e.g., `- [ ] Task`).

If unchecked items are found, a message is pushed to the inbound queue using `message_bus_push_inbound`:
*   **Channel**: `MIMI_CHAN_SYSTEM` ("system") [main/bus/message_bus.h:12]()
*   **Chat ID**: `"heartbeat"`
*   **Content**: `"Review and act on pending items in HEARTBEAT.md"`

For details on the checklist format and triggering logic, see [Heartbeat Service](#7.2).

**Sources:** [main/bus/message_bus.h:12-19](), [main/bus/message_bus.c:25-32]()

---

## Integration with Message Bus

Both systems utilize the unified `message_bus` to interact with the AI Agent. This ensures that autonomous triggers are treated with the same priority and processing logic as user-initiated messages.

```mermaid
graph LR
    subgraph "Autonomous Sources"
        Cron["Cron Service"]
        HB["Heartbeat Service"]
    end

    subgraph "Bus Layer"
        InboundQ["s_inbound_queue<br/>(FreeRTOS Queue)"]
    end

    subgraph "Agent Layer"
        Agent["agent_loop_task"]
    end

    Cron -->|"message_bus_push_inbound()"| InboundQ
    HB -->|"message_bus_push_inbound()"| InboundQ
    InboundQ -->|"message_bus_pop_inbound()"| Agent
```

**Sources:** [main/bus/message_bus.c:8-15](), [main/bus/message_bus.c:25-41]()

---

## Configuration

Autonomous behaviors are governed by constants in the system configuration and memory management:

| Constant | Default Value | Description |
|----------|---------------|-------------|
| `MIMI_BUS_QUEUE_LEN` | (System Defined) | Depth of the message queues [main/bus/message_bus.c:13-14]() |
| `MIMI_CRON_MAX_JOBS` | 16 | Maximum number of concurrent cron jobs |
| `MIMI_CRON_CHECK_INTERVAL_MS` | 60000 | Polling frequency for the cron task |
| `MIMI_HEARTBEAT_INTERVAL_MS` | 1800000 | Polling frequency (30 min) for heartbeat |

**Sources:** [main/bus/message_bus.c:13-14](), [main/cron/cron_service.h:29-32]()

---

# Page: Cron Scheduler

# Cron Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.c](main/cron/cron_service.c)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/tools/tool_cron.c](main/tools/tool_cron.c)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



The cron scheduler enables autonomous, time-based task execution by allowing the AI agent to schedule its own recurring or one-shot jobs. When a scheduled job fires, it injects a message into the message bus, prompting the AI agent to wake up and handle the task. The system maintains persistence via SPIFFS and provides a tool-based interface for the agent to manage its own schedule.

---

## System Architecture

The cron scheduler consists of a background service (`cron_service.c`) that manages a list of up to 16 jobs. It evaluates these jobs every 60 seconds against the system clock.

### Code Entity Map: From Logic to Implementation

This diagram maps the functional requirements of the scheduler to the specific C entities and files in the codebase.

```mermaid
graph TB
    subgraph "Logic Space"
        Schedule["Schedule Logic"]
        Persistence["Job Persistence"]
        Interface["AI Tool Interface"]
    end

    subgraph "Code Entity Space"
        Service["cron_service.c"]
        JobStruct["cron_job_t [struct]"]
        CronFile["MIMI_CRON_FILE [/spiffs/cron.json]"]
        
        subgraph "Tools [tool_cron.c]"
            TAdd["tool_cron_add_execute"]
            TList["tool_cron_list_execute"]
            TRemove["tool_cron_remove_execute"]
        end
        
        Bus["message_bus_push_inbound"]
    end

    Schedule --> Service
    Service --> JobStruct
    Persistence --> CronFile
    Interface --> TAdd
    Interface --> TList
    Interface --> TRemove
    Service -->|Trigger| Bus
```

**Sources:** [main/cron/cron_service.h:14-27](), [main/cron/cron_service.c:1-21](), [main/tools/tool_cron.c:14-22]()

---

## Configuration and Limits

The scheduler's operational parameters are defined in the global configuration and internal service defines.

| Constant | Value | Description |
|----------|-------|-------------|
| `MIMI_CRON_FILE` | `"/spiffs/cron.json"` | Path to the persistent JSON storage. |
| `MAX_CRON_JOBS` | `16` | Hard limit on the number of concurrent jobs (aliased from `MIMI_CRON_MAX_JOBS`). |
| `MIMI_CRON_CHECK_INTERVAL_MS` | `60000` | 60s interval between job evaluations. |

**Sources:** [main/cron/cron_service.c:17-19](), [main/mimi_config.h:113-116]()

---

## Job Data Structure

Jobs are represented internally by the `cron_job_t` structure [main/cron/cron_service.h:14-27]().

| Field | Type | Description |
|-------|------|-------------|
| `id` | `char[9]` | 8-character hex ID generated via `esp_random()`. |
| `name` | `char[32]` | Human-readable name for the job. |
| `kind` | `cron_kind_t` | `CRON_KIND_EVERY` (recurring) or `CRON_KIND_AT` (one-shot). |
| `interval_s` | `uint32_t` | Seconds between runs (for recurring jobs). |
| `at_epoch` | `int64_t` | Unix timestamp for execution (for one-shot jobs). |
| `message` | `char[256]` | The prompt text injected into the agent. |
| `channel` | `char[16]` | Target channel (e.g., `"telegram"`, `"feishu"`, `"system"`). |
| `chat_id` | `char[96]` | Specific chat or user ID for the response. |
| `delete_after_run`| `bool` | If true, job is purged after firing (default for `AT` jobs). |

**Sources:** [main/cron/cron_service.h:8-27](), [main/cron/cron_service.c:55-59]()

---

## Scheduler Operation

The `cron_check_task` runs on a 60-second loop. It iterates through the `s_jobs` array and compares the current Unix time (`time(NULL)`) against the job's `next_run` or `at_epoch` values.

### Execution Flow: Triggering an Agent Turn

When a job is due, the service bypasses external inputs and talks directly to the system's internal message bus using `message_bus_push_inbound`.

```mermaid
sequenceDiagram
    participant Svc as cron_service.c
    participant Bus as message_bus.c
    participant Agent as agent_loop.c
    
    Note over Svc: Check interval (60s) reached
    Svc->>Svc: Compare job.next_run <= now
    
    rect rgb(240, 240, 240)
    Note right of Svc: Triggering Job
    Svc->>Bus: message_bus_push_inbound(mimi_msg_t)
    end
    
    Bus-->>Agent: xQueueReceive (Blocking)
    Agent->>Agent: Start ReAct Loop with job.message
    
    alt is recurring
        Svc->>Svc: Update next_run = now + interval_s
        Svc->>Svc: cron_save_jobs() to SPIFFS
    else is one-shot
        Svc->>Svc: cron_remove_job(id)
    end
```

**Sources:** [main/cron/cron_service.c:260-315](), [main/bus/message_bus.c:25-32](), [main/bus/message_bus.h:30-30]()

---

## Tool Interface

The AI agent interacts with the scheduler using three specific tools. These tools bridge the gap between LLM function calls and the internal `cron_service`.

### 1. `cron_add`
Used by the agent to schedule future actions. It requires a `name`, `schedule_type` (`"every"` or `"at"`), and the `message` to be triggered [main/tools/tool_cron.c:14-117]().
*   **Validation:** If `channel` is set to `"telegram"`, a valid `chat_id` must be provided [main/tools/tool_cron.c:49-55]().
*   **One-shot Check:** If using `"at"`, the provided `at_epoch` must be in the future relative to `time(NULL)` [main/tools/tool_cron.c:78-84]().

### 2. `cron_list`
Returns a formatted string of all currently scheduled jobs, including their IDs, schedules, and last/next run times [main/tools/tool_cron.c:121-163](). It calls `cron_list_jobs` to retrieve the internal job array [main/cron/cron_service.h:63-63]().

### 3. `cron_remove`
Deletes a job from the schedule using its 8-character unique ID [main/tools/tool_cron.c:167-195](). This triggers a call to `cron_remove_job` which updates the persistent storage [main/cron/cron_service.h:56-56]().

**Sources:** [main/tools/tool_cron.c:1-195](), [main/cron/cron_service.h:49-63]()

---

## Storage and Persistence

Jobs are stored in a JSON format within `/spiffs/cron.json`. The service uses `cJSON` to serialize and deserialize the job list.

*   **Loading:** `cron_load_jobs()` is called during `cron_service_init()`. It reads the file, parses the JSON array, and populates the `s_jobs` array [main/cron/cron_service.c:61-175]().
*   **Saving:** `cron_save_jobs()` serializes the current `s_jobs` array and overwrites the file on SPIFFS whenever a job is added, removed, or updated after execution [main/cron/cron_service.c:177-217]().
*   **Sanitization:** If a job is loaded with a missing channel or chat ID, it defaults to `MIMI_CHAN_SYSTEM` and chat ID `"cron"` [main/cron/cron_service.c:25-51]().

**Sources:** [main/cron/cron_service.c:61-217](), [main/cron/cron_service.h:32-32]()

---

## Limitations

1.  **Interval Precision:** Because the check interval is 60 seconds (`MIMI_CRON_CHECK_INTERVAL_MS`), jobs may fire up to 59 seconds later than their scheduled `at_epoch`.
2.  **Concurrency:** A maximum of 16 jobs can be scheduled. This is enforced by `MAX_CRON_JOBS` [main/cron/cron_service.c:17-20]().
3.  **Time Sync Dependency:** The scheduler requires a valid system time (usually via SNTP) to function correctly for `AT` type jobs. `cron_service_start()` should be called after time is synced [main/cron/cron_service.h:37-37]().
4.  **Message Size:** The triggered message content is limited to 256 characters within the `cron_job_t` structure [main/cron/cron_service.h:21-21]().

**Sources:** [main/mimi_config.h:113-116](), [main/cron/cron_service.c:17-20](), [main/cron/cron_service.h:21-37]()

---

# Page: Heartbeat Service

# Heartbeat Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/heartbeat/heartbeat.c](main/heartbeat/heartbeat.c)
- [main/heartbeat/heartbeat.h](main/heartbeat/heartbeat.h)

</details>



The heartbeat service enables proactive, autonomous behavior by periodically scanning a task checklist file and prompting the agent to act on uncompleted items. This allows MimiClaw to independently initiate conversations and perform tasks without waiting for user messages.

---

## Purpose and Scope

The heartbeat service transforms MimiClaw from a reactive assistant into a proactive one. Every 30 minutes (by default), it reads `HEARTBEAT.md` from SPIFFS, parses the markdown checklist, and identifies actionable items. When uncompleted tasks are detected, the service injects a system-generated message into the agent loop, prompting the AI to review and act on pending work autonomously.

Unlike the cron scheduler which executes at precise times, the heartbeat service performs continuous monitoring of a user-editable checklist, making it ideal for:
- Ongoing responsibilities without fixed schedules.
- Tasks requiring periodic review.
- Proactive check-ins and status updates.

**Sources:** [main/heartbeat/heartbeat.c:16-18](), [main/heartbeat/heartbeat.c:118-119]()

---

## Task File Format

The heartbeat service reads from `/spiffs/HEARTBEAT.md`, a markdown file containing a checklist of tasks. 

### Recognized Formats

The function `heartbeat_has_tasks` [main/heartbeat/heartbeat.c:31-73]() parses the file line-by-line to determine if the agent should be triggered.

| Syntax | Interpretation | Implementation Logic |
|--------|----------------|----------------------|
| `- [ ] Task` | **Uncompleted task** | `found_task = true` [main/heartbeat/heartbeat.c:67-68]() |
| `- [x] Task` | **Completed task** | `continue` (ignored) [main/heartbeat/heartbeat.c:61-63]() |
| `# Header` | Section header | `continue` (ignored) [main/heartbeat/heartbeat.c:54-56]() |
| ` ` | Whitespace/Empty | `continue` (ignored) [main/heartbeat/heartbeat.c:49-51]() |

### Detection Logic (Code Entity Space)

The following diagram maps the natural language "Task Detection" to the specific C implementation in `heartbeat.c`.

```mermaid
flowchart TD
    Start["heartbeat_timer_callback()"] -- "calls" --> Send["heartbeat_send()"]
    Send -- "calls" --> HasTasks["heartbeat_has_tasks()"]
    
    subgraph "Logic in heartbeat_has_tasks()"
        OpenFile["fopen(MIMI_HEARTBEAT_FILE)"] --> ReadLine["fgets(line, sizeof(line), f)"]
        ReadLine --> IsSpace["isspace((unsigned char)*p)"]
        IsSpace -- "Yes" --> ReadLine
        IsSpace -- "No" --> IsHeader["*p == '#'"]
        IsHeader -- "Yes" --> ReadLine
        IsHeader -- "No" --> IsCheck["(*p == '-' || *p == '*') && *(p+1) == ' ' && *(p+2) == '['"]
        IsCheck -- "Yes" --> IsMarkX["(mark == 'x' || mark == 'X')"]
        IsMarkX -- "Yes" --> ReadLine
        IsMarkX -- "No" --> Found["found_task = true"]
    end

    HasTasks -- "returns true" --> BuildMsg["Build mimi_msg_t"]
    BuildMsg -- "message_bus_push_inbound(&msg)" --> Bus["Message Bus"]
```

**Sources:** [main/heartbeat/heartbeat.c:31-73](), [main/heartbeat/heartbeat.c:77-104]()

---

## Service Lifecycle

### Initialization and Startup

The heartbeat service is initialized and started via the public API defined in `heartbeat.h` [main/heartbeat/heartbeat.h:1-27]().

1.  **`heartbeat_init()`**: Logs the service state and configuration, including the target file and interval [main/heartbeat/heartbeat.c:116-121]().
2.  **`heartbeat_start()`**: Creates and starts a FreeRTOS software timer `s_heartbeat_timer` with auto-reload enabled [main/heartbeat/heartbeat.c:123-150]().

### Timer Configuration

The service uses a FreeRTOS timer rather than a dedicated task to minimize memory overhead.

| Constant | Default Logic | Description |
|----------|-------|-------------|
| `MIMI_HEARTBEAT_INTERVAL_MS` | `30 * 60 * 1000` | Interval between checks (30 mins) |
| `MIMI_HEARTBEAT_FILE` | `/spiffs/HEARTBEAT.md` | Path to the checklist file |

**Sources:** [main/heartbeat/heartbeat.c:130-144](), [main/heartbeat/heartbeat.c:118-119]()

---

## Integration with Agent Loop

### Proactive Trigger Mechanism

When `heartbeat_has_tasks()` returns `true`, the service constructs a system message to wake the AI agent.

```mermaid
sequenceDiagram
    participant Timer as "FreeRTOS Timer (s_heartbeat_timer)"
    participant HB as "heartbeat.c"
    participant Bus as "message_bus.c"
    participant Agent as "agent_loop.c"

    Timer->>HB: heartbeat_timer_callback()
    HB->>HB: heartbeat_send()
    Note over HB: strncpy(msg.channel, MIMI_CHAN_SYSTEM)
    Note over HB: strncpy(msg.chat_id, "heartbeat")
    HB->>Bus: message_bus_push_inbound(&msg)
    Bus->>Agent: (Queue Wakeup)
    Note over Agent: Agent calls tool to read MIMI_HEARTBEAT_FILE
```

### Heartbeat Prompt

The prompt sent to the agent is defined as `HEARTBEAT_PROMPT` to ensure the AI knows its objective:
> "Read /spiffs/HEARTBEAT.md and follow any instructions or tasks listed there. If nothing needs attention, reply with just: HEARTBEAT_OK"

**Sources:** [main/heartbeat/heartbeat.c:16-18](), [main/heartbeat/heartbeat.c:84-89]()

---

## Technical Implementation Details

### Message Structure

The heartbeat-generated message uses the `mimi_msg_t` structure [main/heartbeat/heartbeat.c:84-89]():

| Field | Value | Source |
|-------|-------|--------|
| `channel` | `MIMI_CHAN_SYSTEM` | [main/heartbeat/heartbeat.c:86]() |
| `chat_id` | `"heartbeat"` | [main/heartbeat/heartbeat.c:87]() |
| `content` | `strdup(HEARTBEAT_PROMPT)` | [main/heartbeat/heartbeat.c:88]() |

### Manual Triggering

Developers can manually trigger the heartbeat check via the CLI or other modules using `heartbeat_trigger()` [main/heartbeat/heartbeat.c:162-165](). This immediately executes `heartbeat_send()`, which returns `true` only if actionable tasks were found and the agent was prompted.

---

## Summary of Operations

1.  **Timer Expiry**: The `s_heartbeat_timer` expires based on `MIMI_HEARTBEAT_INTERVAL_MS` [main/heartbeat/heartbeat.c:132]().
2.  **File Scan**: `heartbeat_has_tasks()` opens the heartbeat file and looks for any line that isn't a header, whitespace, or a completed checkbox `[x]` or `[X]` [main/heartbeat/heartbeat.c:31-73]().
3.  **Agent Notification**: If tasks exist, a message is pushed to the inbound message bus [main/heartbeat/heartbeat.c:95]().
4.  **Agent Action**: The AI agent receives the message, typically uses its file tools to read the markdown, performs the tasks, and may use the `write_file` tool to mark the items as complete.

**Sources:** [main/heartbeat/heartbeat.c:1-166](), [main/heartbeat/heartbeat.h:1-27]()

---

# Page: Network Infrastructure

# Network Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/wifi/wifi_manager.c](main/wifi/wifi_manager.c)
- [main/wifi/wifi_manager.h](main/wifi/wifi_manager.h)

</details>



This document describes MimiClaw's network connectivity layer, including WiFi management, protocol support, and network-dependent service initialization. Network infrastructure enables communication with external APIs (LLM providers, search engines, messaging platforms) and provides local access through WebSocket and serial interfaces.

For WiFi connection management and retry strategies, see [WiFi Manager](#8.1). For proxy configuration in restricted networks, see [HTTP Proxy Support](#8.2). For firmware updates over the network, see [OTA Updates](#8.3).

## Overview

MimiClaw's network infrastructure runs entirely on the ESP32-S3's built-in WiFi radio and TCP/IP stack provided by ESP-IDF. The system requires internet connectivity for LLM API calls, web search, and messaging platform integration, but also supports local-only operation through the Serial CLI and WebSocket gateway.

All network operations use non-blocking I/O with FreeRTOS task synchronization. Network-dependent services remain dormant until a WiFi connection is established [main/wifi/wifi_manager.c:134-145](), while the Serial CLI operates independently of network status.

**Sources:** [main/wifi/wifi_manager.c:134-145](), [main/wifi/wifi_manager.h:21-26]()

## Network Stack Architecture

The network infrastructure consists of multiple protocol layers. The `wifi_manager` handles the station (STA) interface [main/wifi/wifi_manager.c:127-129](), while `http_proxy` provides an optional tunneling layer for HTTPS traffic.

### Code-to-System Mapping

The following diagram associates system components with their primary implementation files and logic:

```mermaid
graph TB
    subgraph "Application Logic (Core 1)"
        AGENT["agent_loop_task"]
    end
    
    subgraph "Network Services (Core 0)"
        WIFI["wifi_manager.c"]
        PROXY["http_proxy.c"]
        TLS["esp_tls"]
    end

    subgraph "External Connectivity"
        LLM["LLM API (Anthropic/OpenAI)"]
        SEARCH["Search API (Tavily/Brave)"]
    end

    AGENT -->|"proxy_conn_open()"| PROXY
    PROXY -->|"open_connect_tunnel()"| WIFI
    PROXY -->|"esp_tls_conn_new_sync()"| TLS
    TLS --> LLM
    TLS --> SEARCH
    WIFI -->|"esp_wifi_connect()"| WIFI_CHIP["ESP32-S3 Radio"]
```

**Sources:** [main/wifi/wifi_manager.c:40-41](), [main/wifi/wifi_manager.c:127-129]()

## Protocol Support

### HTTP/HTTPS and Proxy Tunneling

All external API communication uses HTTPS. For environments requiring a proxy, MimiClaw implements `HTTP CONNECT` and `SOCKS5` tunneling within the proxy subsystem.

| Feature | Implementation | File Reference |
|---------|----------------|----------------|
| **WiFi STA** | `wifi_manager_init` | [main/wifi/wifi_manager.c:74-91]() |
| **WiFi Start** | `wifi_manager_start` | [main/wifi/wifi_manager.c:93-132]() |
| **Wait Connection** | `wifi_manager_wait_connected` | [main/wifi/wifi_manager.c:134-145]() |
| **Status Check** | `wifi_manager_is_connected` | [main/wifi/wifi_manager.c:147-150]() |

**Sources:** [main/wifi/wifi_manager.c:74-150]()

## Connection Initialization Sequence

The system initializes the network stack in a specific sequence to ensure credentials and proxy settings are loaded before the radio starts.

```mermaid
sequenceDiagram
    participant APP as "app_main"
    participant WIFI as "wifi_manager"
    participant NVS as "nvs_flash"

    APP->>NVS: nvs_flash_init()
    APP->>WIFI: wifi_manager_init()
    WIFI->>WIFI: esp_netif_create_default_wifi_sta()
    WIFI->>WIFI: esp_wifi_init()
    APP->>WIFI: wifi_manager_start()
    WIFI->>NVS: Load MIMI_NVS_WIFI credentials
    WIFI->>WIFI: esp_wifi_start()
    WIFI-->>APP: WIFI_CONNECTED_BIT
```

**Sources:** [main/wifi/wifi_manager.c:74-132]()

## Network Configuration Management

Network settings follow MimiClaw's two-tier configuration system:

### Build-Time Configuration
Default values are defined in `mimi_config.h` and secrets in `mimi_secrets.h`. The `wifi_manager` falls back to these if NVS is empty [main/wifi/wifi_manager.c:111-117]().

### Runtime Configuration (NVS)
CLI commands modify NVS storage, taking priority over build-time values:

| Command | Logic | NVS Namespace |
|---------|-------|---------------|
| `wifi_set` | `wifi_manager_set_credentials` | `MIMI_NVS_WIFI` |

**Sources:** [main/wifi/wifi_manager.c:98-117](), [main/wifi/wifi_manager.c:157-167]()

## Reliability and Resilience

### Exponential Backoff
The `wifi_manager` implements a retry strategy for disconnections. It uses a base delay of `MIMI_WIFI_RETRY_BASE_MS` (usually 1s) and doubles it per attempt, capped at `MIMI_WIFI_RETRY_MAX_MS` (usually 30s) [main/wifi/wifi_manager.c:48-58]().

### Connection Monitoring
The system uses an Event Group (`s_wifi_event_group`) to signal connection status across tasks [main/wifi/wifi_manager.c:14-17](). Tasks can block on `wifi_manager_wait_connected` to ensure the network is ready before proceeding [main/wifi/wifi_manager.c:134-145]().

**Sources:** [main/wifi/wifi_manager.c:48-71](), [main/wifi/wifi_manager.c:134-145]()

## Network Diagnostics

The Serial CLI provides commands for diagnosing network status. The `wifi_manager_scan_and_print` function allows developers to see available access points and their signal strengths (RSSI) [main/wifi/wifi_manager.c:174-210]().

**Sources:** [main/wifi/wifi_manager.c:174-210]()

---

# Page: WiFi Manager

# WiFi Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/onboard/onboard_html.h](main/onboard/onboard_html.h)
- [main/onboard/wifi_onboard.c](main/onboard/wifi_onboard.c)
- [main/onboard/wifi_onboard.h](main/onboard/wifi_onboard.h)
- [main/wifi/wifi_manager.c](main/wifi/wifi_manager.c)
- [main/wifi/wifi_manager.h](main/wifi/wifi_manager.h)

</details>



This page documents the `wifi_manager` and `wifi_onboard` modules, which handle WiFi station (STA) connectivity, auto-reconnect logic, and the captive portal onboarding system. These components ensure MimiClaw can establish a network connection to reach LLM providers and messaging platforms.

---

## Role in the System

`wifi_manager` is the foundational networking component. Every outbound HTTPS connection — Telegram polling, LLM API calls, and web search — depends on the WiFi link it establishes. The system uses a synchronous gate (`wifi_manager_wait_connected`) during initialization to block service startup until an IP is assigned.

If no credentials are found at boot, or if requested via CLI, the system can enter `WIFI_ONBOARD_MODE_CAPTIVE` using `wifi_onboard_start`, which creates a local Access Point and DNS hijack server to facilitate configuration via a web browser.

**Diagram: WiFi Manager and Onboarding Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN["main.c\napp_main()"]
        WM["wifi_manager.c"]
        ONB["wifi_onboard.c"]
        HTML["onboard_html.h\nONBOARD_HTML"]
        NVS["nvs_flash\n(MIMI_NVS_WIFI)"]
    end

    subgraph "Network Space"
        AP_MODE["AP Mode\n(MimiClaw-XXXX)"]
        STA_MODE["STA Mode\n(Home WiFi)"]
        CP["Captive Portal\n(192.168.4.1)"]
    end

    MAIN -->|"wifi_manager_init()"| WM
    MAIN -->|"wifi_onboard_start()"| ONB
    ONB -->|"dns_hijack_task"| CP
    ONB -->|"serves"| HTML
    CP -->|"POST /save"| NVS
    NVS -.->|"read credentials"| WM
    WM -->|"esp_wifi_connect()"| STA_MODE
```

Sources: [main/wifi/wifi_manager.c:74-91](), [main/onboard/wifi_onboard.c:433-465](), [main/onboard/wifi_onboard.h:10-15]()

---

## Credential Resolution

`wifi_manager_start` resolves credentials using a strict priority order. NVS (runtime configuration) always overrides build-time secrets defined in `mimi_secrets.h`.

| Priority | Source | NVS Namespace | NVS Keys | Build Macro |
|---|---|---|---|---|
| 1 (High) | NVS Flash | `wifi_config` | `ssid`, `password` | — |
| 2 (Low) | Header File | — | — | `MIMI_SECRET_WIFI_SSID` |

**Implementation Detail:** The module first attempts `nvs_open(MIMI_NVS_WIFI, NVS_READONLY, &nvs)`. If the SSID key is missing, it falls back to the `MIMI_SECRET_WIFI_SSID` macro.

Sources: [main/wifi/wifi_manager.c:93-122]()

---

## Connection Lifecycle and Retries

The manager uses the ESP-IDF event loop to transition states. It implements an **exponential backoff** strategy for reconnections to avoid flooding local networks during outages.

**Diagram: Connection State Machine**

```mermaid
stateDiagram-v2
    [*] --> "WIFI_EVENT_STA_START"
    "WIFI_EVENT_STA_START" --> "Connecting": "esp_wifi_connect()"
    "Connecting" --> "IP_EVENT_STA_GOT_IP": "Success"
    "IP_EVENT_STA_GOT_IP" --> "Connected": "Set WIFI_CONNECTED_BIT\ns_connected = true"
    "Connected" --> "WIFI_EVENT_STA_DISCONNECTED": "Link Lost"
    "Connecting" --> "WIFI_EVENT_STA_DISCONNECTED": "Auth Fail / No AP"
    "WIFI_EVENT_STA_DISCONNECTED" --> "Backoff": "s_retry_count++"
    "Backoff" --> "Connecting": "vTaskDelay(1s << retry)\nesp_wifi_connect()"
    "Backoff" --> "Failed": "retry >= MIMI_WIFI_MAX_RETRY\nSet WIFI_FAIL_BIT"
```

### Backoff Parameters
*   **Base Delay:** 1000ms (`MIMI_WIFI_RETRY_BASE_MS`)
*   **Max Delay:** 30000ms (`MIMI_WIFI_RETRY_MAX_MS`)
*   **Max Retries:** 10 (`MIMI_WIFI_MAX_RETRY`)

Sources: [main/wifi/wifi_manager.c:40-72]()

---

## WiFi Onboarding (Captive Portal)

When MimiClaw has no valid credentials, it starts the `wifi_onboard` service. This component manages a temporary configuration environment.

### Components
1.  **Access Point (AP):** Starts an open network with SSID `MimiClaw-XXXX` (using the last 2 bytes of the MAC address).
2.  **DNS Hijack:** A background task `dns_hijack_task` listens on UDP port 53 and responds to all queries with `192.168.4.1`, forcing mobile devices to open the portal.
3.  **HTTP Server:** An `esp_http_server` instance on port 80 serves `ONBOARD_HTML` and provides JSON APIs for configuration.

### HTTP Endpoints
| Path | Method | Function |
|---|---|---|
| `/` | GET | Serves the management UI from `onboard_html.h` |
| `/scan` | GET | Triggers `esp_wifi_scan_start` and returns nearby APs as JSON |
| `/config` | GET | Returns current effective configuration (NVS or Secrets) |
| `/save` | POST | Receives JSON with new credentials and saves to NVS |

Sources: [main/onboard/wifi_onboard.c:76-142](), [main/onboard/wifi_onboard.c:161-208](), [main/onboard/onboard_html.h:3-147]()

---

## CLI Commands

The WiFi subsystem can be managed via the Serial CLI using the following commands:

*   **`wifi_set <ssid> <password>`**: Manually update credentials in NVS. This calls `wifi_manager_set_credentials`.
*   **`wifi_scan`**: Triggers `wifi_manager_scan_and_print`, which pauses current connections to perform a site survey and logs results to the console.
*   **`wifi_status`**: (Informational) Displays current connection state, IP address, and signal strength.

Sources: [main/wifi/wifi_manager.c:157-167](), [main/wifi/wifi_manager.c:174-210]()

---

## Key Functions Reference

### `wifi_manager_init()`
Initializes `esp_netif`, creates the `s_wifi_event_group`, and registers handlers for `WIFI_EVENT` and `IP_EVENT`.
Sources: [main/wifi/wifi_manager.c:74-91]()

### `wifi_manager_wait_connected(timeout_ms)`
A blocking call that waits for `WIFI_CONNECTED_BIT` or `WIFI_FAIL_BIT`. Used by `app_main` to synchronize startup.
Sources: [main/wifi/wifi_manager.c:134-145]()

### `wifi_onboard_start(mode)`
Starts the AP and HTTP server. In `WIFI_ONBOARD_MODE_CAPTIVE`, it starts the DNS hijacking task.
Sources: [main/onboard/wifi_onboard.c:433-465]()

### `event_handler()`
The core logic for handling disconnections, IP assignment, and the exponential backoff timer.
Sources: [main/wifi/wifi_manager.c:37-72]()

---

# Page: HTTP Proxy Support

# HTTP Proxy Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/proxy/http_proxy.c](main/proxy/http_proxy.c)
- [main/proxy/http_proxy.h](main/proxy/http_proxy.h)

</details>



## Purpose and Scope

This document describes MimiClaw's HTTP and SOCKS5 proxy support, which enables operation in restricted network environments (such as mainland China) where direct access to external APIs (Telegram, Anthropic, OpenAI, search services) is blocked. The proxy implementation uses the HTTP CONNECT tunneling method or SOCKS5 protocol to route all HTTPS traffic through a local proxy server.

For general network configuration, see [WiFi Manager](8.1). For Over-The-Air firmware updates, see [OTA Updates](8.3).

---

## Overview

MimiClaw's proxy support is **optional** and **disabled by default**. When enabled, outbound HTTPS connections are tunneled through a proxy server. The system supports standard HTTP CONNECT proxies and SOCKS5 proxies (e.g., Clash Verge, V2Ray).

### Key Characteristics

| Property | Value |
|----------|-------|
| **Proxy Types** | HTTP CONNECT, SOCKS5 [main/proxy/http_proxy.c:26-27]() |
| **Scope** | LLM APIs, Web Search (Brave/Tavily) |
| **Configuration** | Build-time via `mimi_secrets.h` or runtime via CLI [main/proxy/http_proxy.c:31-58]() |
| **Persistence** | Stored in NVS flash (`proxy_config` namespace) [main/proxy/http_proxy.c:41-44]() |
| **Default State** | Disabled (direct connections) |

**Sources:** [main/proxy/http_proxy.c:24-66](), [main/proxy/http_proxy.h:1-25]()

---

## Architecture

### Proxy System Components

```mermaid
graph TB
    subgraph "Application Layer"
        LLM_PROXY["llm_proxy.c"]
        WEB_SEARCH["tool_web_search.c"]
    end

    subgraph "Proxy Logic Space"
        HTTP_PROXY_C["http_proxy.c"]
        INIT["http_proxy_init()"]
        IS_ENABLED["http_proxy_is_enabled()"]
        CONN_OPEN["proxy_conn_open()"]
    end

    subgraph "Tunneling Implementation"
        HTTP_TUNNEL["open_connect_tunnel()"]
        SOCKS_TUNNEL["open_socks5_tunnel()"]
    end

    subgraph "External"
        PROXY_SRV["Proxy Server<br/>(HTTP/SOCKS5)"]
        TARGET_API["Target API<br/>(Anthropic/OpenAI/Brave)"]
    end

    LLM_PROXY --> IS_ENABLED
    WEB_SEARCH --> IS_ENABLED
    IS_ENABLED -->|True| CONN_OPEN
    CONN_OPEN -->|Type: http| HTTP_TUNNEL
    CONN_OPEN -->|Type: socks5| SOCKS_TUNNEL
    
    HTTP_TUNNEL --> PROXY_SRV
    SOCKS_TUNNEL --> PROXY_SRV
    PROXY_SRV --> TARGET_API
```

**Diagram: Proxy Component Interaction** — Higher-level tools check the proxy state before initiating connections via the tunneling functions in `http_proxy.c`.

**Sources:** [main/proxy/http_proxy.c:133-203](), [main/proxy/http_proxy.h:32-39]()

---

## Configuration

### Configuration Loading Flow

The system loads proxy settings during initialization in `http_proxy_init()` [main/proxy/http_proxy.c:28-66]().

1.  **Build-Time Defaults**: Reads `MIMI_SECRET_PROXY_HOST`, `MIMI_SECRET_PROXY_PORT`, and `MIMI_SECRET_PROXY_TYPE` from the environment/secrets header [main/proxy/http_proxy.c:31-37]().
2.  **NVS Overrides**: Attempts to open the `MIMI_NVS_PROXY` namespace. If keys exist (e.g., `MIMI_NVS_KEY_PROXY_HOST`), they override build-time values [main/proxy/http_proxy.c:41-58]().
3.  **Active State**: Updates static variables `s_proxy_host`, `s_proxy_port`, and `s_proxy_type` [main/proxy/http_proxy.c:24-26]().

### Runtime Configuration (CLI)

The proxy settings can be modified at runtime using the following internal functions which are mapped to CLI commands:

*   `http_proxy_set(host, port, type)`: Writes host, port, and type (e.g., "http", "socks5") to NVS and updates the active state [main/proxy/http_proxy.c:68-83]().
*   `http_proxy_clear()`: Erases proxy keys from NVS and resets the state to defaults [main/proxy/http_proxy.c:85-100]().

**Sources:** [main/proxy/http_proxy.c:28-100](), [main/proxy/http_proxy.h:19-25]()

---

## Implementation Details

### Connection Tunneling

MimiClaw implements two primary tunneling methods to bypass network restrictions.

#### 1. HTTP CONNECT Tunneling
The `open_connect_tunnel` function handles the handshake with an HTTP proxy [main/proxy/http_proxy.c:133-180]().
1.  Resolves proxy hostname via `getaddrinfo` [main/proxy/http_proxy.c:140]().
2.  Establishes a TCP socket to the proxy [main/proxy/http_proxy.c:145]().
3.  Sends a `CONNECT` request: `CONNECT host:port HTTP/1.1` [main/proxy/http_proxy.c:160-161]().
4.  Validates the response for a `200` status code [main/proxy/http_proxy.c:171]().

#### 2. SOCKS5 Tunneling
The `open_socks5_tunnel` function implements the SOCKS5 protocol handshake (RFC 1928) [main/proxy/http_proxy.c:183-203]().
*   It performs the initial version negotiation and command execution (CONNECT) to the target host.
*   The current implementation focuses on unauthenticated SOCKS5 connections.

### Proxied HTTPS Connection (TLS)

Once a tunnel (TCP connection to the target through the proxy) is established, the system performs a TLS handshake over that tunnel using `esp_tls` [main/proxy/http_proxy.c:248-268]().

```mermaid
sequenceDiagram
    participant App as tool_web_search.c
    participant Proxy as http_proxy.c
    participant Srv as Proxy Server
    participant Target as api.brave.com

    App->>Proxy: proxy_conn_open(target, 443)
    Proxy->>Srv: TCP Connect (Proxy IP:Port)
    Proxy->>Srv: HTTP CONNECT target:443 / SOCKS5 Greeting
    Srv->>Target: Establish Connection
    Srv-->>Proxy: 200 Connection Established / SOCKS Success
    Proxy->>Target: TLS Handshake (via Tunnel)
    Target-->>Proxy: TLS Server Hello
    Proxy-->>App: Return proxy_conn_t
```

**Diagram: Proxied TLS Handshake Sequence** — The TLS handshake is performed end-to-end between the ESP32 and the Target API, with the Proxy Server acting as a transparent bit-forwarder.

**Sources:** [main/proxy/http_proxy.c:237-268](), [main/proxy/http_proxy.h:39]()

---

## Usage in System Components

### Data Flow for API Requests

The system uses `proxy_conn_t` to manage the lifecycle of a proxied connection [main/proxy/http_proxy.h:29-48]().

| Function | Role | Implementation |
|----------|------|----------------|
| `proxy_conn_open` | Initiates tunnel + TLS | Handshakes with proxy, then starts `esp_tls` [main/proxy/http_proxy.c:237-268]() |
| `proxy_conn_write` | Encrypted write | Wraps `esp_tls_conn_write` [main/proxy/http_proxy.c:270-273]() |
| `proxy_conn_read` | Encrypted read | Wraps `esp_tls_conn_read` [main/proxy/http_proxy.c:275-278]() |
| `proxy_conn_close` | Cleanup | Closes TLS session and socket [main/proxy/http_proxy.c:280-287]() |

### Integration Points
*   **Web Search Tool**: Uses the proxy when `http_proxy_is_enabled()` returns true to reach search provider endpoints.
*   **LLM Proxy**: Routes all Anthropic/OpenAI API traffic through the tunnel if configured, bypassing local ISP blocks.

**Sources:** [main/proxy/http_proxy.c:102-105, 237-287](), [main/proxy/http_proxy.h:29-48]()

---

## Troubleshooting and Logs

The proxy module uses the tag `"proxy"` for logging [main/proxy/http_proxy.c:16]().
*   By default, the log level is set to `ESP_LOG_WARN` via a constructor to reduce noise during frequent polling or connection attempts [main/proxy/http_proxy.c:19-22]().
*   Successful tunnel establishment is logged at `ESP_LOG_I` [main/proxy/http_proxy.c:157, 178]().
*   DNS resolution or TCP connection failures are logged at `ESP_LOG_E` [main/proxy/http_proxy.c:141, 152]().

**Sources:** [main/proxy/http_proxy.c:16-22, 140-178]()

---

# Page: OTA Updates

# OTA Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [main/ota/ota_manager.c](main/ota/ota_manager.c)
- [main/ota/ota_manager.h](main/ota/ota_manager.h)
- [partitions.csv](partitions.csv)
- [sdkconfig.defaults.esp32s3](sdkconfig.defaults.esp32s3)

</details>



Over-the-air (OTA) firmware updates allow MimiClaw to receive new firmware over WiFi without requiring a physical USB connection. This page documents the flash partition layout that enables dual-slot A/B updates, the integration with ESP-IDF's `esp_https_ota` component, and the automated CI/CD pipeline that generates release artifacts.

---

## Flash Partition Layout

The 16 MB flash is partitioned to support dual firmware slots, an OTA state tracker, and a large SPIFFS filesystem. MimiClaw uses a custom partition table defined in `partitions.csv` [partitions.csv:1-9]() and enabled in the SDK configuration [sdkconfig.defaults.esp32s3:34-36]().

**Flash partition layout — `partitions.csv`**

```mermaid
block-beta
  columns 1
  nvs["nvs (NVS)\n0x9000 · 24 KB"]
  otadata["otadata (OTA state)\n0xF000 · 8 KB"]
  phy_init["phy_init (WiFi PHY cal)\n0x11000 · 4 KB"]
  ota_0["ota_0 (Firmware Slot A)\n0x20000 · 2 MB"]
  ota_1["ota_1 (Firmware Slot B)\n0x220000 · 2 MB"]
  spiffs["spiffs (SPIFFS filesystem)\n0x420000 · 11.8 MB"]
  coredump["coredump\n0xFF0000 · 64 KB"]
```

Sources: [partitions.csv:1-9](), [sdkconfig.defaults.esp32s3:34-36]()

| Partition | Type | Offset | Size | Purpose |
|-----------|------|--------|------|---------|
| `nvs` | data/nvs | `0x9000` | 24 KB | Key-value config, WiFi credentials, API keys [partitions.csv:2-2]() |
| `otadata` | data/ota | `0xF000` | 8 KB | Tracks which slot (`ota_0`/`ota_1`) is currently active [partitions.csv:3-3]() |
| `phy_init` | data/phy | `0x11000` | 4 KB | WiFi PHY calibration data [partitions.csv:4-4]() |
| `ota_0` | app/ota_0 | `0x20000` | 2 MB | Primary firmware slot A [partitions.csv:5-5]() |
| `ota_1` | app/ota_1 | `0x220000` | 2 MB | Secondary firmware slot B [partitions.csv:6-6]() |
| `spiffs` | data/spiffs | `0x420000` | ~11.8 MB | Filesystem for sessions, memory, skills, and personality [partitions.csv:7-7]() |
| `coredump` | data/coredump | `0xFF0000` | 64 KB | Storage for crash logs [partitions.csv:8-8]() |

Sources: [partitions.csv:1-9]()

### Dual-Slot A/B Mechanism

The ESP-IDF OTA subsystem uses the `otadata` partition to manage seamless updates between the two 2MB application slots.

1. **Isolation**: The currently-running slot (e.g., `ota_0`) remains untouched and bootable throughout the download process.
2. **Atomic Switch**: The new firmware binary is written to the alternate slot (e.g., `ota_1`). The `otadata` partition is updated to point to the new slot only after a successful download and verification [main/ota/ota_manager.c:26-30]().
3. **Persistence**: SPIFFS is located at a fixed offset (`0x420000`) and is **not** affected by firmware OTA updates [partitions.csv:7-7](). This ensures that user data, AI memories, and configurations survive the update process.

Sources: [partitions.csv:5-7](), [main/ota/ota_manager.c:26-30]()

---

## OTA Manager Module

The OTA subsystem is implemented in `main/ota/ota_manager.c` and utilizes the `esp_https_ota` component for secure firmware delivery.

**OTA Manager Implementation — `ota_manager.c`**

```mermaid
graph TD
  "CallerEntity"["Caller Entity (CLI/Agent)"]
  "ota_update_from_url"["ota_update_from_url(url)"]
  "esp_http_client_config_t"["esp_http_client_config_t\n.url = url\n.timeout_ms = 120000\n.crt_bundle_attach"]
  "esp_https_ota_config_t"["esp_https_ota_config_t\n.http_config"]
  "esp_https_ota"["esp_https_ota()\n(ESP-IDF Component)"]
  "esp_restart"["esp_restart()"]

  "CallerEntity" -->|"invokes"| "ota_update_from_url"
  "ota_update_from_url" -->|"configures"| "esp_http_client_config_t"
  "ota_update_from_url" -->|"wraps"| "esp_https_ota_config_t"
  "esp_https_ota_config_t" -->|"executes"| "esp_https_ota"
  "esp_https_ota" -->|"Success"| "esp_restart"
```

Sources: [main/ota/ota_manager.c:11-35](), [main/ota/ota_manager.h:12-12]()

### Public API

The module provides a single entry point for firmware updates, declared in [main/ota/ota_manager.h:12-12]():

```c
esp_err_t ota_update_from_url(const char *url);
```

**Implementation Details**:
- **HTTPS Configuration**: The manager initializes `esp_http_client_config_t` with a 120-second timeout [main/ota/ota_manager.c:15-17]().
- **Security**: It uses `esp_crt_bundle_attach` to provide the necessary CA certificates for validating HTTPS connections to GitHub or other update servers [main/ota/ota_manager.c:19-19]().
- **Execution**: The `esp_https_ota()` function handles the block-by-block download, decryption (if configured), and writing to the flash partition [main/ota/ota_manager.c:26-26]().
- **Reboot**: Upon successful completion, the device calls `esp_restart()` to boot the newly updated firmware [main/ota/ota_manager.c:27-29]().

Sources: [main/ota/ota_manager.c:11-35]()

---

## Release Workflow and Artifacts

MimiClaw uses GitHub Actions to automate the creation of firmware binaries. When a version tag (e.g., `v1.0.0`) is pushed, the workflow generates several artifacts.

**CI/CD Build Pipeline — `.github/workflows/release.yml`**

```mermaid
graph LR
  subgraph "GitHubActions(IDF:v5.5.2)"
    "idf_py_build"["idf.py build"]
    "esptool_merge"["esptool.py merge_bin"]
  end

  "idf_py_build" -->|"bootloader.bin"| "esptool_merge"
  "idf_py_build" -->|"partition-table.bin"| "esptool_merge"
  "idf_py_build" -->|"ota_data_initial.bin"| "esptool_merge"
  "idf_py_build" -->|"mimiclaw.bin"| "esptool_merge"
  "idf_py_build" -->|"spiffs.bin"| "esptool_merge"

  "esptool_merge" -->|"mimiclaw-full-v*.bin"| "GitHubRelease"
  "idf_py_build" -->|"mimiclaw-v*.bin"| "GitHubRelease"
```

Sources: [.github/workflows/release.yml:9-41]()

### Artifact Types

| Artifact | Purpose | Flashing Method |
|----------|---------|-----------------|
| `mimiclaw-full-v*.bin` | **Merged Firmware**: A single file containing the entire flash image (bootloader, partitions, app, and SPIFFS) [.github/workflows/release.yml:31-41](). | USB (esptool.py) at address `0x0` [.github/workflows/release.yml:62-62]() |
| `mimiclaw-v*.bin` | **App Binary**: Just the application code for the `ota_0`/`ota_1` slots [.github/workflows/release.yml:44-44](). | **OTA Update** via URL [.github/workflows/release.yml:78-78]() |
| `spiffs-v*.bin` | **Filesystem Image**: Contains default skills, soul files, and configuration [.github/workflows/release.yml:48-48](). | USB (esptool.py) at address `0x420000` [.github/workflows/release.yml:73-73]() |

Sources: [.github/workflows/release.yml:31-48](), [.github/workflows/release.yml:57-78]()

### Merged Firmware Generation
The merged binary is created using `esptool.py merge_bin` to simplify first-time setup [.github/workflows/release.yml:32-36](). It combines the following components:
- `0x0`: `bootloader.bin`
- `0x8000`: `partition-table.bin`
- `0xf000`: `ota_data_initial.bin` (sets the initial boot slot)
- `0x20000`: `mimiclaw.bin` (the application)
- `0x420000`: `spiffs.bin` (the filesystem)

Sources: [.github/workflows/release.yml:37-41]()

---

## Update Procedure

### 1. First-Time Setup (USB)
For new devices, the merged firmware is flashed via the USB/JTAG port using a single command:
```bash
esptool.py --chip esp32s3 -b 460800 write_flash 0x0 mimiclaw-full-v1.0.0.bin
```
Sources: [.github/workflows/release.yml:62-62]()

### 2. Subsequent Updates (OTA)
For devices already running MimiClaw, the update is performed by providing the URL of the individual `mimiclaw-v*.bin` artifact to the `ota_update_from_url` function.

**OTA Sequence:**
1. Device receives the HTTPS URL (via CLI or Agent command).
2. `ota_update_from_url` is invoked [main/ota/ota_manager.c:11-11]().
3. `esp_https_ota` downloads the binary and writes it to the currently inactive partition [main/ota/ota_manager.c:26-26]().
4. If the download and checksum are valid, the device reboots [main/ota/ota_manager.c:29-29]().
5. The bootloader reads the updated `otadata` and boots from the new slot [partitions.csv:3-3]().

Sources: [main/ota/ota_manager.c:11-35](), [.github/workflows/release.yml:76-78]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/TODO.md](docs/TODO.md)

</details>



This guide provides essential information for developers who want to extend MimiClaw's functionality, add new features, or contribute to the project. It covers development environment setup, code organization principles, common workflows, and best practices for working with the ESP32-S3 embedded platform.

**Scope**: This page provides a high-level overview of development concepts. For detailed information on specific topics, see:
- [Project Structure](#9.1) — Map out directory layout, main components, CMakeLists organization, and module responsibilities.
- [Build System](#9.2) — Explain ESP-IDF build system, `idf_component.yml`, dependencies, generated headers, and build artifacts.
- [Adding New Tools](#9.3) — Guide for implementing new tools: `tool_web_search` as example, registration, JSON protocol, and execution pattern.
- [Debugging and Diagnostics](#9.4) — Document debugging techniques: serial monitor, `heap_info`, `session_list`, memory inspection, and USB port troubleshooting.
- [Contributing](#9.5) — Explain contribution process, code style, Git workflow, and project conventions.

## Development Environment Prerequisites

MimiClaw requires the following development tools and dependencies:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| ESP-IDF | 5.5.0 | Espressif IoT Development Framework [docs/ARCHITECTURE.md:3]() |
| Python | 3.10+ | ESP-IDF toolchain support |
| CMake | 3.16+ | Build system |
| Ninja | 1.10+ | Build tool |
| Git | 2.34+ | Version control |
| GCC (Xtensa) | (bundled) | Cross-compiler for ESP32-S3 |

**Hardware Requirements**:
- ESP32-S3 development board with **16 MB Flash** and **8 MB PSRAM** [docs/ARCHITECTURE.md:3]().
- USB Type-C cable for flashing (USB/JTAG port).
- Optional: Second USB cable for serial CLI access (UART/COM port).

**Initial setup**:
```bash
git clone https://github.com/memovai/mimiclaw.git
cd mimiclaw
# Setup secrets before building
cp main/mimi_secrets.h.example main/mimi_secrets.h
idf.py set-target esp32s3
```

Sources: [docs/ARCHITECTURE.md:1-5](), [docs/ARCHITECTURE.md:99-101](), [docs/TODO.md:107-110]()

## Code Organization Principles

MimiClaw follows a modular component architecture where each major subsystem is organized as a logical module within the `main` component.

### Component-Based Architecture

**Main Component Structure (`main/` directory)**

```mermaid
graph TB
    subgraph "main/ (Single ESP-IDF Component)"
        ["mimi.c"] -- "app_main()" --> ["bus/"]
        ["mimi_config.h"] -- "Constants" --> ["mimi.c"]
        ["mimi_secrets.h"] -- "Secrets" --> ["mimi.c"]
        
        subgraph ["bus/"]
            ["message_bus.c"] -- "mimi_msg_t Queue" --> ["agent/"]
        end
        
        subgraph ["agent/"]
            ["agent_loop.c"] -- "ReAct Loop Task" --> ["llm/"]
            ["context_builder.c"] -- "System Prompt" --> ["agent_loop.c"]
        end
        
        subgraph ["tools/"]
            ["tool_registry.c"] -- "Dispatch API" --> ["tool_web_search.c"]
            ["tool_web_search.c"] -- "Brave Search" --> ["proxy/"]
        end
        
        subgraph ["memory/"]
            ["memory_store.c"] -- "MEMORY.md Ops" --> ["agent/"]
            ["session_mgr.c"] -- "JSONL Sessions" --> ["agent/"]
        end
    end
    
    ["agent_loop.c"] --> ["tool_registry.c"]
    ["agent_loop.c"] --> ["context_builder.c"]
```

**Organizational principles**:
1. **Single Component Model**: All source files reside under `main/`, registered in `main/CMakeLists.txt` [docs/ARCHITECTURE.md:97-152]().
2. **Logical Subdirectories**: Functional areas are separated into subdirectories like `bus/`, `agent/`, `tools/`, and `memory/` [docs/ARCHITECTURE.md:103-152]().
3. **Initialization Order**: Sequential initialization in `app_main()` within `mimi.c` [docs/ARCHITECTURE.md:98]().

Sources: [docs/ARCHITECTURE.md:94-152]()

## Key Abstractions and Interfaces

### Message Bus Interface

The message bus is the central nervous system of MimiClaw, using FreeRTOS queues to decouple I/O from AI processing.

**Message Bus Architecture (`main/bus/message_bus.c`)**

```mermaid
graph LR
    subgraph "Producers (Core 0)"
        ["telegram_bot.c"] -- "Long Polling" --> ["inbound_queue"]
        ["serial_cli.c"] -- "REPL" --> ["inbound_queue"]
    end
    
    subgraph "message_bus.c"
        ["inbound_queue"] -- "mimi_msg_t" --> ["agent_loop_task"]
        ["outbound_queue"] -- "mimi_msg_t" --> ["Outbound Dispatch"]
    end
    
    subgraph "Consumers (Core 1)"
        ["agent_loop_task"] -- "ReAct Loop" --> ["outbound_queue"]
    end
    
    ["Outbound Dispatch"] -- "dispatch" --> ["telegram_bot.c"]
    ["Outbound Dispatch"] -- "dispatch" --> ["ws_server.c"]
```

**Message Structure (`mimi_msg_t`)**:
Defined in `main/bus/message_bus.h`, it contains the `channel`, `chat_id`, and `content` pointer [docs/ARCHITECTURE.md:104-105]().

Sources: [docs/ARCHITECTURE.md:67-90](), [docs/ARCHITECTURE.md:103-106]()

### Tool Registry Interface

The tool system allows the LLM to interact with the physical world and external APIs via a standardized registration pattern.

**Tool Execution Flow**

```mermaid
graph TB
    subgraph "Agent (Core 1)"
        ["llm_proxy.c"] -- "tool_use parsing" --> ["agent_loop.c"]
        ["agent_loop.c"] -- "ReAct iteration" --> ["tool_registry_execute"]
    end
    
    subgraph "tool_registry.c"
        ["tool_registry_execute"] -- "dispatch" --> ["Implementations"]
    end
    
    subgraph "Implementations"
        ["tool_web_search.c"]
        ["tool_cron.c"]
    end
```

**Registration**: Tools are registered in `tool_registry.c` and dispatched by name [docs/ARCHITECTURE.md:126-127]().
**Implementation**: Each tool takes a `cJSON` input and returns a `cJSON` result [docs/ARCHITECTURE.md:125-130]().

Sources: [docs/ARCHITECTURE.md:125-130](), [docs/TODO.md:19-21]()

## Development Workflow

### Build and Flash Cycle

MimiClaw utilizes the standard ESP-IDF `idf.py` workflow.

1. **Edit**: Modify code or update `mimi_secrets.h` [docs/TODO.md:107-110]().
2. **Build**: `idf.py build`.
3. **Flash**: `idf.py flash` (Use the USB/JTAG port).
4. **Monitor**: `idf.py monitor` to view `ESP_LOG` output.

**Task Layout**:
MimiClaw pins I/O tasks to Core 0 and the AI Agent to Core 1 to ensure networking does not starve the LLM processing [docs/ARCHITECTURE.md:156-167]().

| Task | Core | Priority | Description |
|------|------|----------|-------------|
| `tg_poll` | 0 | 5 | Telegram long polling [docs/ARCHITECTURE.md:160]() |
| `agent_loop` | 1 | 6 | ReAct loop + Claude API [docs/ARCHITECTURE.md:161]() |
| `serial_cli` | 0 | 3 | USB serial console [docs/ARCHITECTURE.md:163]() |

Sources: [docs/ARCHITECTURE.md:156-167]()

## Debugging and Diagnostics

### Serial CLI
The `serial_cli.c` module provides a REPL for runtime inspection [docs/ARCHITECTURE.md:147]().

- **Memory**: `heap_info` to check DRAM/PSRAM [docs/ARCHITECTURE.md:171-180]().
- **Sessions**: `session_list` to view active chat histories [docs/ARCHITECTURE.md:53]().
- **Config**: CLI commands to set NVS overrides for API keys and WiFi [docs/TODO.md:108-110]().

### Logging
Use `ESP_LOGI`, `ESP_LOGW`, and `ESP_LOGE` extensively. Log levels can be adjusted via `menuconfig` or at runtime for specific tags.

Sources: [docs/ARCHITECTURE.md:145-148](), [docs/TODO.md:107-110]()

## Next Steps

- **Understand project structure**: Review [Project Structure](#9.1) for detailed directory layout.
- **Explore build configuration**: See [Build System](#9.2) for CMake and dependency details.
- **Add a tool**: Follow [Adding New Tools](#9.3) to implement your first tool.
- **Debug an issue**: Consult [Debugging and Diagnostics](#9.4) for troubleshooting.
- **Contribute code**: Read [Contributing](#9.5) for submission guidelines.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main/CMakeLists.txt](main/CMakeLists.txt)
- [main/channels/feishu/feishu_bot.c](main/channels/feishu/feishu_bot.c)
- [main/idf_component.yml](main/idf_component.yml)
- [main/tools/tool_files.c](main/tools/tool_files.c)
- [main/tools/tool_files.h](main/tools/tool_files.h)

</details>



This page documents the organization of the MimiClaw codebase, including directory layout, module responsibilities, file naming conventions, and component dependencies. It serves as a technical map for developers to navigate the source code and understand how functional subsystems are partitioned across the ESP32-S3's dual-core architecture.

---

## Overview

MimiClaw is organized as a single ESP-IDF application component located in the `main/` directory [main/CMakeLists.txt:1-33](). The system follows a modular architecture where communication channels, the AI agent loop, persistent storage, and hardware drivers are decoupled via a central message bus [main/mimi.c:126-138]().

### Top-Level Directory Layout

**Repository root layout:**

| Path | Purpose |
|------|---------|
| `main/` | Core application source code and component registration [main/CMakeLists.txt:1-33]() |
| `docs/` | Architectural documentation and feature gap tracking |
| `spiffs_data/` | Source files for the SPIFFS partition (SOUL, USER, MEMORY, skills) |
| `partitions.csv` | Flash partition table (NVS, OTA slots, SPIFFS, coredump) |
| `sdkconfig.defaults.esp32s3` | Default build configuration for the ESP32-S3 target |

**Code-to-System Mapping (Mermaid):**

```mermaid
graph TB
    ROOT["mimiclaw/ (repo root)"]

    ROOT --> MAIN["main/"]
    ROOT --> SPIFFSDATA["spiffs_data/"]
    ROOT --> PARTITIONS["partitions.csv"]

    subgraph "Main Component [main/]"
        MAIN --> ENTRY["mimi.c (app_main)"]
        MAIN --> BUS["bus/ (message_bus.c)"]
        MAIN --> AGENT["agent/ (agent_loop.c)"]
        MAIN --> CHANNELS["channels/ (telegram_bot.c, feishu_bot.c)"]
        MAIN --> TOOLS["tools/ (tool_registry.c)"]
        MAIN --> MEMORY["memory/ (memory_store.c, session_mgr.c)"]
        MAIN --> SKILLS["skills/ (skill_loader.c)"]
    end
```
Sources: [main/CMakeLists.txt:1-33](), [CMakeLists.txt:1-10]()

---

## Module Organization

The `main/` directory is subdivided into functional modules. Each module typically contains a header defining the public API and a C file for implementation.

### Core Infrastructure

| Module | Files | Responsibility |
|------|---------|---------|
| **Entry Point** | `mimi.c` | Orchestrates system initialization, NVS/SPIFFS mounting, and service startup [main/mimi.c:105-190](). |
| **Message Bus** | `bus/` | Implements FreeRTOS queues for inbound and outbound `mimi_msg_t` routing [main/mimi.c:66-103](). |
| **Network** | `wifi/`, `onboard/` | Manages WiFi STA lifecycle and the captive portal onboarding [main/mimi.c:144-168](). |
| **Proxy** | `proxy/` | Provides HTTP CONNECT tunneling for regions with restricted API access [main/channels/feishu/feishu_bot.c:4](). |

Sources: [main/mimi.c:1-190](), [main/CMakeLists.txt:1-33]()

### AI Agent & LLM

| Module | Files | Responsibility |
|------|---------|---------|
| **Agent Loop** | `agent/` | Implements the ReAct pattern, managing multi-turn tool execution iterations [main/agent/agent_loop.c](). |
| **Context** | `agent/` | Constructs the system prompt from `SOUL.md`, `USER.md`, and memory files [main/agent/context_builder.c](). |
| **LLM Proxy** | `llm/` | Abstracts API calls to Anthropic or OpenAI providers [main/llm/llm_proxy.c](). |
| **Skills** | `skills/` | Loads high-level capability definitions from `/spiffs/skills/` [main/skills/skill_loader.c](). |

Sources: [main/CMakeLists.txt:8-12](), [main/agent/context_builder.c:1-10]()

### Communication Channels

Channels are responsible for polling external APIs and pushing messages into the `message_bus`.

| Channel | Implementation | Protocol |
|---------|----------------|----------|
| **Telegram** | `channels/telegram/` | HTTPS Long Polling |
| **Feishu** | `channels/feishu/` | WebSocket Long Connection with Protobuf framing [main/channels/feishu/feishu_bot.c:103-187]() |
| **WebSocket** | `gateway/` | Local LAN server on port 18789 [main/gateway/ws_server.c]() |
| **Serial CLI** | `cli/` | USB Serial REPL for maintenance and configuration [main/mimi.c:141]() |

Sources: [main/mimi.c:76-99](), [main/channels/feishu/feishu_bot.c:23-43]()

---

## Data Flow & Task Distribution

MimiClaw utilizes the ESP32-S3's dual cores to separate I/O-bound tasks from CPU-bound AI processing.

**Natural Language to Code Entity Mapping:**

```mermaid
graph LR
    USER["User Message"] -- "Telegram Poller" --> TG_C["telegram_bot.c"]
    USER -- "Feishu WS" --> FS_C["feishu_bot.c"]
    
    FS_C -- "pb_parse_frame" --> FS_C
    TG_C -- "mimi_msg_t" --> IN_Q["message_bus_push_inbound()"]
    FS_C -- "mimi_msg_t" --> IN_Q
    
    subgraph "Core 1: AI Logic"
        IN_Q -- "xQueueReceive" --> AGENT["agent_loop.c"]
        AGENT -- "build prompt" --> CTX["context_builder.c"]
        AGENT -- "HTTPS Request" --> LLM["llm_proxy.c"]
    end

    AGENT -- "tool_use" --> REG["tool_registry.c"]
    REG -- "execute" --> FILES["tool_files.c"]
    FILES -- "validate_path" --> SPIFFS["SPIFFS VFS"]
    
    AGENT -- "Final Response" --> OUT_Q["message_bus_push_outbound()"]
    OUT_Q -- "Dispatch" --> DISP["outbound_dispatch_task (mimi.c)"]
    DISP -- "HTTPS Send" --> TG_C
```
Sources: [main/mimi.c:66-103](), [main/channels/feishu/feishu_bot.c:189-215](), [main/tools/tool_files.c:20-31]()

### FreeRTOS Task Layout

| Task Name | Core | Priority | Source |
|-----------|------|----------|--------|
| `tg_poll` | 0 | 5 | `telegram_bot.c` |
| `feishu_ws` | 0 | 5 | `feishu_bot.c` [main/channels/feishu/feishu_bot.c:37]() |
| `agent_loop` | 1 | 6 | `agent_loop.c` |
| `outbound` | 0 | 5 | `mimi.c` [main/mimi.c:172-176]() |
| `serial_cli` | 0 | 3 | `serial_cli.c` |

Sources: [main/mimi.c:172-176](), [main/channels/feishu/feishu_bot.c:35-43]()

---

## Storage & Filesystem Structure

The system uses a SPIFFS partition created via the build system [CMakeLists.txt:9](). Files are organized to support the agent's context and persistence.

| Directory | Content | Usage |
|-----------|---------|-------|
| `/spiffs/config/` | `SOUL.md`, `USER.md` | Injected into system prompt via `context_builder.c` |
| `/spiffs/memory/` | `MEMORY.md`, `YYYY-MM-DD.md` | Long-term and daily facts [main/memory/memory_store.c]() |
| `/spiffs/sessions/` | `tg_123.jsonl` | Chat history for specific users [main/memory/session_mgr.c]() |
| `/spiffs/skills/` | `weather.md`, etc. | Pluggable agent capabilities [main/skills/skill_loader.c]() |

**File Operations (Code Logic):**
File access is mediated through `tool_files.c`, which enforces security constraints such as `validate_path` to prevent directory traversal outside of the `MIMI_SPIFFS_BASE` [main/tools/tool_files.c:20-31]().

```mermaid
graph TD
    AGENT_LOOP["agent_loop.c"] -- "tool_call" --> REGISTRY["tool_registry.c"]
    REGISTRY -- "tool_read_file_execute" --> FILES["tool_files.c"]
    FILES -- "fopen" --> SPIFFS["/spiffs/ filesystem"]
    
    subgraph "Security"
        FILES -- "check" --> VALIDATE["validate_path()"]
        VALIDATE -- "reject .." --> FAIL["ESP_ERR_INVALID_ARG"]
    end
```
Sources: [main/tools/tool_files.c:35-67](), [main/tools/tool_files.h:1-29]()

---

## Build System Configuration

The project uses the ESP-IDF build system. Dependencies and source files are defined in `main/CMakeLists.txt` [main/CMakeLists.txt:1-33]().

- **`SRCS`**: Explicitly lists all C files included in the build, such as `tools/tool_files.c` and `channels/feishu/feishu_bot.c` [main/CMakeLists.txt:2-26]().
- **`REQUIRES`**: Lists IDF components like `nvs_flash`, `esp_http_client`, `esp_websocket_client`, and `spiffs` [main/CMakeLists.txt:29-32]().
- **`idf_component.yml`**: Manages external managed components such as `espressif/esp_websocket_client` version `^1.4.0` [main/idf_component.yml:17]().
- **`spiffs_create_partition_image`**: Pre-builds the SPIFFS image from the `spiffs_data` directory to avoid runtime formatting [CMakeLists.txt:9]().

Sources: [main/CMakeLists.txt:1-33](), [main/idf_component.yml:1-18](), [CMakeLists.txt:1-10]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [main/CMakeLists.txt](main/CMakeLists.txt)
- [main/channels/feishu/feishu_bot.c](main/channels/feishu/feishu_bot.c)
- [main/idf_component.yml](main/idf_component.yml)
- [partitions.csv](partitions.csv)
- [scripts/build_macos.sh](scripts/build_macos.sh)
- [scripts/build_ubuntu.sh](scripts/build_ubuntu.sh)
- [scripts/setup_idf_macos.sh](scripts/setup_idf_macos.sh)
- [scripts/setup_idf_ubuntu.sh](scripts/setup_idf_ubuntu.sh)
- [sdkconfig.defaults](sdkconfig.defaults)
- [sdkconfig.defaults.esp32s3](sdkconfig.defaults.esp32s3)

</details>



This page documents the ESP-IDF build system used by MimiClaw, including component registration, dependency management, target-specific configurations, and the automated build/release pipeline.

---

## ESP-IDF Build System Overview

MimiClaw is built using the **ESP-IDF (Espressif IoT Development Framework)** v5.5+ build system, which utilizes **CMake** as the build configuration engine and **Ninja** as the build tool [main/idf_component.yml:5](). The system is designed to compile modular components, link them against the ESP32-S3 hardware abstraction layers, and produce flashable binaries.

### Key Build System Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Main Component** | `main/CMakeLists.txt` | Registers all source files and system dependencies [main/CMakeLists.txt:1-33](). |
| **Dependency Manifest** | `main/idf_component.yml` | Manages external components via the IDF Component Manager [main/idf_component.yml:1-18](). |
| **Target Config** | `sdkconfig.defaults.esp32s3` | Defines hardware-specific settings (16MB Flash, 8MB PSRAM) [sdkconfig.defaults.esp32s3:1-42](). |
| **Common Config** | `sdkconfig.defaults` | Defines application-wide defaults like hostname and SPIFFS limits [sdkconfig.defaults:1-9](). |
| **Partition Table** | `partitions.csv` | Defines the flash memory layout (NVS, OTA, SPIFFS, Coredump) [partitions.csv:1-9](). |

**Sources:** [main/CMakeLists.txt:1-33](), [main/idf_component.yml:1-18](), [sdkconfig.defaults.esp32s3:1-42](), [sdkconfig.defaults:1-9](), [partitions.csv:1-9]()

---

## Component Registration and Data Flow

MimiClaw is structured as a single large `main` component. The build system resolves the source tree and links necessary system libraries through the `idf_component_register` macro [main/CMakeLists.txt:1]().

### Build-Time Entity Mapping

The following diagram bridges the high-level system modules to their specific implementation files registered in the build system.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Core["Core System"]
        AI["AI & LLM Logic"]
        Comm["Communication Channels"]
        Storage["Storage & Filesystem"]
        Tools["Tool & Skill System"]
    end

    subgraph "Code Entity Space (main/)"
        M["mimi.c"]
        AL["agent/agent_loop.c"]
        CB["agent/context_builder.c"]
        LP["llm/llm_proxy.c"]
        TB["channels/telegram/telegram_bot.c"]
        FB["channels/feishu/feishu_bot.c"]
        MS["memory/memory_store.c"]
        SM["memory/session_mgr.c"]
        TR["tools/tool_registry.c"]
        SL["skills/skill_loader.c"]
    end

    Core --> M
    AI --> AL
    AI --> CB
    AI --> LP
    Comm --> TB
    Comm --> FB
    Storage --> MS
    Storage --> SM
    Tools --> TR
    Tools --> SL

    style M stroke-dasharray: 5 5
    style AL stroke-dasharray: 5 5
```

### Registered Dependencies

The `main` component explicitly requires several ESP-IDF modules to function, listed in the `REQUIRES` section of the component register [main/CMakeLists.txt:29-32]():
*   **Networking:** `esp_wifi`, `esp_netif`, `esp_http_client`, `esp_websocket_client`.
*   **System:** `nvs_flash`, `esp_event`, `esp_timer`, `app_update` (for OTA).
*   **Storage:** `spiffs`, `vfs`, `json` (cJSON).
*   **Hardware:** `esp_driver_gpio`.

**Sources:** [main/CMakeLists.txt:1-33]()

---

## Target Configuration (ESP32-S3)

The build system is optimized for the ESP32-S3 with specific memory and flash configurations defined in `sdkconfig.defaults.esp32s3` [sdkconfig.defaults.esp32s3:2]().

### Memory & Flash Settings

| Setting | Value | File:Line |
|---------|-------|-----------|
| **Flash Size** | 16MB | [sdkconfig.defaults.esp32s3:5]() |
| **Flash Mode** | QIO (Quad I/O) | [sdkconfig.defaults.esp32s3:6]() |
| **CPU Frequency** | 240MHz | [sdkconfig.defaults.esp32s3:9]() |
| **PSRAM** | Enabled (Octal, 80MHz) | [sdkconfig.defaults.esp32s3:12-14]() |
| **Console Port** | USB Serial/JTAG | [sdkconfig.defaults.esp32s3:41]() |

### External Dependencies
MimiClaw utilizes the `espressif/esp_websocket_client` (version `^1.4.0`) managed component [main/idf_component.yml:17](), which is used for the Feishu bot long-connection [main/channels/feishu/feishu_bot.c:13]().

**Sources:** [sdkconfig.defaults.esp32s3:1-42](), [main/idf_component.yml:17](), [main/channels/feishu/feishu_bot.c:13]()

---

## Build and Release Pipeline

MimiClaw uses GitHub Actions for CI/CD, automating the creation of production-ready firmware artifacts using the `espressif/idf:v5.5.2` container image [.github/workflows/release.yml:12]().

### CI/CD Workflow Data Flow

```mermaid
sequenceDiagram
    participant Git as "GitHub Tag (v*)"
    participant CI as "GitHub Action (release.yml)"
    participant IDF as "ESP-IDF (v5.5.2)"
    participant ESP as "esptool.py"
    participant Rel as "GitHub Release"

    Git->>CI: Trigger Build
    CI->>IDF: idf.py build
    IDF-->>CI: Generate individual .bin files
    CI->>ESP: merge_bin (0x0 to 0x420000)
    Note over ESP: Combines bootloader, partitions,<br/>ota_data, app, and spiffs
    ESP-->>CI: mimiclaw-full-v*.bin
    CI->>Rel: Upload Merged & Individual Binaries
```

### Build Artifacts

The build process produces several key artifacts found in the `build/` directory, which are packaged into the release [.github/workflows/release.yml:32-48]():
1.  **`bootloader.bin`**: Second-stage bootloader (Offset: `0x0`).
2.  **`partition-table.bin`**: Partition layout (Offset: `0x8000`).
3.  **`ota_data_initial.bin`**: OTA control data (Offset: `0xF000`).
4.  **`mimiclaw.bin`**: The main application binary (Offset: `0x20000`).
5.  **`spiffs.bin`**: The filesystem image containing skills and config (Offset: `0x420000`).
6.  **`mimiclaw-full-*.bin`**: A single merged binary for easy flashing [.github/workflows/release.yml:32-41]().

**Sources:** [.github/workflows/release.yml:32-48](), [partitions.csv:1-9]()

---

## Automated Setup Scripts

The project includes shell scripts to standardize the development environment across different operating systems, targeting ESP-IDF `v5.5.2` [scripts/setup_idf_macos.sh:9](), [scripts/setup_idf_ubuntu.sh:9]().

### Supported Platforms
*   **macOS:** `scripts/setup_idf_macos.sh` installs dependencies via Homebrew and clones the repository [scripts/setup_idf_macos.sh:13-63]().
*   **Ubuntu/Debian:** `scripts/setup_idf_ubuntu.sh` uses `apt-get` for toolchain dependencies like `python3-venv` and `cmake` [scripts/setup_idf_ubuntu.sh:20-23]().

### Build Scripts
Wrapper scripts (`scripts/build_macos.sh` and `scripts/build_ubuntu.sh`) handle the environment export and execution of `idf.py build` to ensure consistent build parameters [scripts/build_macos.sh:17-21](), [scripts/build_ubuntu.sh:17-21]().

**Sources:** [scripts/setup_idf_macos.sh:1-73](), [scripts/setup_idf_ubuntu.sh:1-43](), [scripts/build_macos.sh:1-22](), [scripts/build_ubuntu.sh:1-22]()

---

## Troubleshooting Build Failures

| Issue | Potential Cause | Reference |
|-------|-----------------|-----------|
| **Flash Size Error** | Incorrect `sdkconfig` for 16MB flash | [sdkconfig.defaults.esp32s3:5]() |
| **PSRAM Allocation Fail** | Octal PSRAM not enabled in build | [sdkconfig.defaults.esp32s3:13]() |
| **Missing Dependency** | `idf_component.yml` not processed | [main/idf_component.yml:17]() |
| **Filename Length** | SPIFFS `CONFIG_SPIFFS_OBJ_NAME_LEN` too small | [sdkconfig.defaults:8]() |

**Sources:** [sdkconfig.defaults.esp32s3:5-13](), [sdkconfig.defaults:8]()

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/llm/llm_proxy.h](main/llm/llm_proxy.h)
- [main/tools/tool_registry.c](main/tools/tool_registry.c)
- [main/tools/tool_registry.h](main/tools/tool_registry.h)
- [main/tools/tool_web_search.c](main/tools/tool_web_search.c)
- [main/tools/tool_web_search.h](main/tools/tool_web_search.h)

</details>



This document provides a guide for implementing new tools that can be invoked by the AI agent through the LLM's tool calling mechanism. Tools extend the agent's capabilities by providing access to external APIs, system resources, or custom functionality.

For information about how the agent uses tools during its ReAct loop, see **5.1 Agent Loop and ReAct Pattern**. For details on how tools are exposed to the LLM, see **5.4 Tool System**.

---

## Tool Architecture Overview

Tools in MimiClaw follow a registry-based pattern where each tool implements a standardized interface and registers itself during system initialization. The LLM receives tool definitions as JSON schemas and can invoke them by name during its reasoning process.

**Tool Execution Flow**

```mermaid
sequenceDiagram
    participant AgentLoop as "agent_loop_task()<br/>[agent_loop.c]"
    participant LLMProxy as "llm_chat_tools()<br/>[llm_proxy.h]"
    participant Registry as "tool_registry_execute()<br/>[tool_registry.c]"
    participant ToolImpl as "tool_*_execute()<br/>[tool_*.c]"
    
    AgentLoop->>LLMProxy: "llm_chat_tools(system, messages, tools_json)"
    Note over LLMProxy: "LLM returns tool_use=true"
    LLMProxy-->>AgentLoop: "llm_response_t{<br/>tool_use: true,<br/>calls[]: llm_tool_call_t<br/>}"
    
    loop "For each call in resp.calls[] (max MIMI_MAX_TOOL_CALLS)"
        AgentLoop->>AgentLoop: "patch_tool_input_with_context()<br/>inject channel/chat_id"
        AgentLoop->>Registry: "tool_registry_execute(call.name, call.input)"
        Registry->>ToolImpl: "mimi_tool_t.execute(input_json, output, 16384)"
        Note over ToolImpl: "Parse JSON, perform operation,<br/>write result to output buffer"
        ToolImpl-->>Registry: "ESP_OK + formatted string"
        Registry-->>AgentLoop: "ESP_OK + output"
        AgentLoop->>AgentLoop: "Append tool_result message<br/>to cJSON messages array"
    end
    
    AgentLoop->>LLMProxy: "llm_chat_tools() with tool results"
    LLMProxy-->>AgentLoop: "llm_response_t{tool_use: false, text: '...'}"
```

**Sources:** [main/tools/tool_registry.c:33-53](), [main/llm/llm_proxy.h:32-61]()

---

## Tool Interface Structure

Each tool must conform to the `mimi_tool_t` structure, which defines the tool's metadata and execution function pointer.

**Core Data Structures**

```mermaid
classDiagram
    class mimi_tool_t {
        +const char* name
        +const char* description
        +const char* input_schema_json
        +esp_err_t(*execute)(input_json, output, output_size)
    }
    
    class llm_tool_call_t {
        +char id[64]
        +char name[32]
        +char* input
        +size_t input_len
    }
    
    class llm_response_t {
        +char* text
        +size_t text_len
        +llm_tool_call_t calls[MIMI_MAX_TOOL_CALLS]
        +int call_count
        +bool tool_use
    }
    
    class tool_registry_internal {
        -mimi_tool_t s_tools[16]
        -int s_tool_count
        -char* s_tools_json
    }
    
    note for mimi_tool_t "Defined in tool_registry.h:6-11"
    note for llm_tool_call_t "Defined in llm_proxy.h:32-37"
    note for llm_response_t "Defined in llm_proxy.h:39-45"
    
    llm_response_t *-- llm_tool_call_t
    tool_registry_internal *-- mimi_tool_t
    mimi_tool_t ..> llm_tool_call_t : "name field matches"
```

**Sources:** [main/tools/tool_registry.h:6-11](), [main/tools/tool_registry.c:15-19](), [main/llm/llm_proxy.h:32-45]()

The `mimi_tool_t` structure contains:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `const char*` | Tool identifier used by LLM (e.g., "web_search") |
| `description` | `const char*` | Human-readable description provided to LLM |
| `input_schema_json` | `const char*` | JSON Schema defining tool input parameters |
| `execute` | function pointer | Callback: `esp_err_t (*)(const char *input_json, char *output, size_t output_size)` |

The execute function receives:
- `input_json`: JSON string matching the tool's input schema, provided by LLM.
- `output`: Pre-allocated buffer to write human-readable result text.
- `output_size`: Size of output buffer (typically 16-32 KB).

Returns:
- `ESP_OK` on success with formatted output in buffer.
- Error code with error message written to buffer.

**Sources:** [main/tools/tool_registry.h:6-11](), [main/tools/tool_web_search.h:19-19]()

---

## Implementation Steps

### Step 1: Create Tool Header and Source Files

Create two files in `main/tools/`:
- `tool_<name>.h` - Public interface
- `tool_<name>.c` - Implementation

**Example Header Structure** (based on [main/tools/tool_web_search.h:1-19]()):

```c
#pragma once
#include "esp_err.h"
#include <stddef.h>

/**
 * Initialize <tool_name> tool.
 */
esp_err_t tool_<name>_init(void);

/**
 * Execute <tool_name> operation.
 */
esp_err_t tool_<name>_execute(const char *input_json, char *output, size_t output_size);
```

### Step 2: Implement Initialization Function

The init function typically loads configuration from NVS and performs any required setup.

**Initialization Pattern** (based on [main/tools/tool_web_search.c:53-95]()):

```c
static char s_config_value[128] = {0};

esp_err_t tool_<name>_init(void)
{
    /* Start with build-time defaults */
    if (MIMI_SECRET_<CONFIG>[0] != '\0') {
        strncpy(s_config_value, MIMI_SECRET_<CONFIG>, sizeof(s_config_value) - 1);
    }

    /* NVS overrides take highest priority (set via CLI) */
    nvs_handle_t nvs;
    if (nvs_open(MIMI_NVS_<NAMESPACE>, NVS_READONLY, &nvs) == ESP_OK) {
        char tmp[128] = {0};
        size_t len = sizeof(tmp);
        if (nvs_get_str(nvs, MIMI_NVS_KEY_<KEY>, tmp, &len) == ESP_OK && tmp[0]) {
            strncpy(s_config_value, tmp, sizeof(s_config_value) - 1);
        }
        nvs_close(nvs);
    }

    ESP_LOGI(TAG, "<Tool> initialized");
    return ESP_OK;
}
```

**Sources:** [main/tools/tool_web_search.c:53-95]()

### Step 3: Implement Execute Function

The execute function receives JSON input, performs the operation, and writes results to the output buffer.

**Execute Function Pattern**

```mermaid
flowchart TD
    Start["tool_execute(input_json, output, output_size)"]
    Parse["Parse input_json with cJSON"]
    Validate["Validate required fields"]
    Execute["Perform tool operation"]
    Format["Format output string"]
    Cleanup["cJSON_Delete(input)"]
    Return["return ESP_OK or error code"]
    
    Error["Write error to output buffer"]
    
    Start --> Parse
    Parse -->|Invalid| Error
    Parse -->|Valid| Validate
    Validate -->|Missing fields| Error
    Validate -->|Valid| Execute
    Execute -->|Failure| Error
    Execute -->|Success| Format
    Format --> Cleanup
    Cleanup --> Return
    Error --> Cleanup
```

**Important:** Always copy string values from cJSON objects before calling `cJSON_Delete()`, as the pointers become invalid.

**Sources:** [main/tools/tool_web_search.c:123-163]()

### Step 4: Define JSON Schema

The JSON schema defines the tool's input parameters. This is provided to the LLM during registration.

**Schema Example** ([main/tools/tool_registry.c:65-68]()):

```c
"{\"type\":\"object\","
"\"properties\":{\"query\":{\"type\":\"string\",\"description\":\"The search query\"}},"
"\"required\":[\"query\"]}"
```

**Sources:** [main/tools/tool_registry.c:65-68](), [main/tools/tool_registry.c:141-151]()

### Step 5: Register Tool in tool_registry_init

Add your tool to the registry in `main/tools/tool_registry.c`.

**Registration Code Pattern** ([main/tools/tool_registry.c:55-72]()):

```c
esp_err_t tool_registry_init(void)
{
    s_tool_count = 0;

    /* Initialize the tool implementation */
    tool_<name>_init();

    /* Register metadata and callback */
    mimi_tool_t my_tool = {
        .name = "my_tool",
        .description = "Description for the LLM.",
        .input_schema_json = "{\"type\":\"object\", ...}",
        .execute = tool_<name>_execute,
    };
    register_tool(&my_tool);

    build_tools_json();
    return ESP_OK;
}
```

**Sources:** [main/tools/tool_registry.c:21-29](), [main/tools/tool_registry.c:55-72]()

---

## Complete Implementation Example: Web Search

The `web_search` tool demonstrates a complex tool involving network I/O, configuration management, and JSON parsing.

**Web Search Tool Components**

```mermaid
graph TB
    subgraph "tool_registry.c"
        TR_INIT["tool_registry_init()"]
        REG["register_tool()"]
    end
    
    subgraph "tool_web_search.c"
        WS_INIT["tool_web_search_init()"]
        WS_EXEC["tool_web_search_execute()"]
        PROV["search_provider_t"]
        FMT["format_results()"]
    end
    
    TR_INIT --> WS_INIT
    TR_INIT --> REG
    REG -.-> WS_EXEC
    WS_EXEC --> PROV
    WS_EXEC --> FMT
```

**Key Code Excerpts:**
- **Provider Selection:** The tool selects between Brave and Tavily based on available keys [main/tools/tool_web_search.c:79-85]().
- **Result Formatting:** Iterates through JSON array items and appends them to the output buffer [main/tools/tool_web_search.c:140-162]().
- **Execution:** Handles URL encoding, HTTP requests (direct or via proxy), and response parsing [main/tools/tool_web_search.c:99-119]().

**Sources:** [main/tools/tool_web_search.c:16-24](), [main/tools/tool_web_search.c:79-85](), [main/tools/tool_web_search.c:140-162]()

---

## Memory Management and Safety

### Output Buffer Handling
Tools must respect the `output_size` provided. Use `snprintf` with offset tracking to prevent overflows.

```c
size_t off = 0;
off += snprintf(output + off, output_size - off, "Item %d: %s\n", i, val);
```

**Sources:** [main/tools/tool_web_search.c:148-160]()

### Temporary Allocations
For large temporary data (like HTTP responses), use PSRAM to avoid exhausting internal DRAM.

```c
#define SEARCH_BUF_SIZE (16 * 1024)
/* Example: web_search uses a 16KB buffer */
```

**Sources:** [main/tools/tool_web_search.c:26-26](), [main/tools/tool_web_search.c:31-35]()

---

## Tool Limits and Constraints

| Constraint | Value | Source |
|------------|-------|--------|
| Max Registered Tools | 16 | [main/tools/tool_registry.c:15]() |
| Max Tool Name Length | 32 bytes | [main/llm/llm_proxy.h:34]() |
| Max Tool Calls per Turn | Defined in `MIMI_MAX_TOOL_CALLS` | [main/llm/llm_proxy.h:42]() |

**Sources:** [main/tools/tool_registry.c:15](), [main/llm/llm_proxy.h:34-42]()

---

# Page: Debugging and Diagnostics

# Debugging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/cli/serial_cli.c](main/cli/serial_cli.c)
- [main/mimi_config.h](main/mimi_config.h)

</details>



This page documents debugging techniques, diagnostic tools, and troubleshooting procedures for MimiClaw. It covers serial CLI commands for inspection, memory debugging, USB port configuration, and common failure scenarios.

For information about adding new features or modifying code, see [9.3 Adding New Tools](). For project structure and module organization, see [9.1 Project Structure]().

## Overview

MimiClaw provides diagnostic capabilities through:

- **Serial CLI** — Interactive command-line interface via UART/USB for runtime inspection. [main/cli/serial_cli.c:1-1063]()
- **ESP-IDF Monitor** — Real-time log output and crash analysis.
- **Heap Inspection** — Internal RAM (DRAM) and external RAM (PSRAM) usage tracking. [main/cli/serial_cli.c:238-248]()
- **Session Inspection** — Chat history and conversation state debugging. [main/cli/serial_cli.c:209-236]()
- **Network Diagnostics** — WiFi connectivity and proxy configuration verification. [main/cli/serial_cli.c:54-59]()

All diagnostic commands are available through the serial CLI without requiring code recompilation or reflashing. [main/cli/serial_cli.c:779-1063]()

**Sources:** [main/cli/serial_cli.c:1-1063]()

## Serial CLI Access

### USB Port Configuration

ESP32-S3 boards expose two USB-C ports with different functions. Choosing the correct port is critical for flashing vs. interacting with the CLI.

| Port Label | Purpose | Protocols | Usage |
|------------|---------|-----------|--------------|
| **USB** (JTAG) | Flashing, JTAG debugging | Native USB Serial/JTAG | `idf.py flash` |
| **COM** (UART) | **Serial CLI (REPL)** | External UART bridge (CP2102/CH340) | `idf.py monitor` |

**Critical:** The serial CLI **requires** the UART (COM) port for interactive input. The USB (JTAG) port is primarily for flashing and read-only monitoring.

Title: Hardware Port Mapping to Code Entity
```mermaid
graph LR
    subgraph "ESP32-S3_Hardware"
        JTAG["USB Port (JTAG)<br/>Native USB Serial/JTAG"]
        UART["COM Port (UART)<br/>CP2102/CH340 Bridge"]
    end
    
    subgraph "Firmware_Logic"
        REPL["serial_cli.c<br/>esp_console_repl_t"]
        Logs["esp_log.h<br/>ESP_LOGx"]
    end
    
    subgraph "Host_Computer"
        Flash["idf.py flash"]
        CLI["idf.py monitor / screen"]
    end
    
    JTAG -->|"Flash firmware"| Flash
    UART -->|"Interactive REPL"| REPL
    REPL -->|"Output"| UART
    Logs -->|"Diagnostic Logs"| JTAG
    Logs -->|"Diagnostic Logs"| UART
    UART --> CLI
```

**Sources:** [main/cli/serial_cli.c:779-1063](), [main/mimi_config.h:130-134]()

### Port Identification

On macOS:
```bash
ls /dev/cu.usb*
# /dev/cu.usbmodem11401  <- USB (JTAG)
# /dev/cu.usbserial-110  <- UART (COM)
```

On Linux:
```bash
ls /dev/tty*
# /dev/ttyACM0  <- USB (JTAG)
# /dev/ttyUSB0  <- UART (COM)
```

Connect to UART port for CLI:
```bash
# Using idf.py monitor
idf.py -p /dev/cu.usbserial-110 monitor

# Using screen (115200 baud)
screen /dev/cu.usbserial-110 115200
```

**Sources:** [main/cli/serial_cli.c:779-799]()

## Diagnostic Commands Reference

### Memory Debugging

#### heap_info

Displays current heap memory usage across DRAM and PSRAM. [main/cli/serial_cli.c:238-248]()

```c
// Implementation: main/cli/serial_cli.c:240-248
static int cmd_heap_info(int argc, char **argv)
{
    printf("Internal free: %d bytes\n",
           (int)heap_caps_get_free_size(MALLOC_CAP_INTERNAL));
    printf("PSRAM free:    %d bytes\n",
           (int)heap_caps_get_free_size(MALLOC_CAP_SPIRAM));
    printf("Total free:    %d bytes\n",
           (int)esp_get_free_heap_size());
    return 0;
}
```

**Use cases:**
- Detect memory leaks during agent loop iterations.
- Verify PSRAM allocation for large buffers (LLM streaming, tool outputs).
- Monitor memory pressure during multi-tool execution.

**Sources:** [main/cli/serial_cli.c:238-248]()

#### memory_read

Reads and displays the `MEMORY.md` long-term memory file stored on SPIFFS. [main/cli/serial_cli.c:174-189]()

```c
// Implementation: main/cli/serial_cli.c:177-187
    if (memory_read_long_term(buf, 4096) == ESP_OK && buf[0]) {
        printf("=== MEMORY.md ===\n%s\n=================\n", buf);
    } else {
        printf("MEMORY.md is empty or not found.\n");
    }
```

**Sources:** [main/cli/serial_cli.c:174-189](), [main/mimi_config.h:107]()

#### memory_write

Writes content directly to `MEMORY.md` for testing or manual profile updates. [main/cli/serial_cli.c:191-207]()

```bash
mimi> memory_write "User prefers technical language"
MEMORY.md updated.
```

**Sources:** [main/cli/serial_cli.c:191-207]()

### Session Management

Session data is stored in `.jsonl` files within the `/spiffs/sessions/` directory. [main/cli/serial_cli.c:209-236]()

Title: Session Debugging Flow
```mermaid
graph TB
    subgraph "SPIFFS_Filesystem"
        Sessions["/spiffs/sessions/<br/>tg_12345.jsonl<br/>tg_67890.jsonl"]
    end
    
    subgraph "Serial_CLI_Commands"
        ListCmd["cmd_session_list<br/>serial_cli.c:210"]
        ClearCmd["cmd_session_clear<br/>serial_cli.c:223"]
    end
    
    subgraph "Session_Manager_Logic"
        SessionList["session_list()<br/>session_mgr.c"]
        SessionClear["session_clear(chat_id)<br/>session_mgr.c"]
    end
    
    ListCmd -->|"Calls"| SessionList
    ClearCmd -->|"Calls"| SessionClear
    SessionList -->|"Scans directory"| Sessions
    SessionClear -->|"Unlinks file"| Sessions
```

#### session_list

Lists all active chat sessions with their file paths. [main/cli/serial_cli.c:210-215]()

**Output example:**
```
mimi> session_list
Sessions:
- /spiffs/sessions/tg_123456789.jsonl
- /spiffs/sessions/tg_987654321.jsonl
```

**Sources:** [main/cli/serial_cli.c:210-215](), [main/mimi_config.h:106]()

#### session_clear

Deletes a specific session file by chat ID to reset conversation context. [main/cli/serial_cli.c:217-236]()

```bash
mimi> session_clear 123456789
Session cleared.
```

**Sources:** [main/cli/serial_cli.c:217-236]()

### Network Diagnostics

#### wifi_status

Displays current WiFi connection state and IP address. [main/cli/serial_cli.c:54-59]()

```bash
mimi> wifi_status
WiFi connected: yes
IP: 192.168.1.100
```

**Sources:** [main/cli/serial_cli.c:54-59]()

#### wifi_scan

Scans and displays nearby WiFi access points to debug signal strength. [main/cli/serial_cli.c:324-330]()

**Sources:** [main/cli/serial_cli.c:324-330]()

### Configuration Inspection

#### config_show

Displays current configuration values, identifying whether they originate from NVS flash overrides or `mimi_secrets.h` build-time defaults. [main/cli/serial_cli.c:557-572]()

**Sources:** [main/cli/serial_cli.c:499-572]()

#### config_reset

Erases all NVS configuration, reverting the device to build-time defaults on the next reboot. [main/cli/serial_cli.c:575-590]()

**Sources:** [main/cli/serial_cli.c:575-590]()

### Tool Execution Testing

#### tool_exec

Directly executes a registered tool with JSON input, bypassing the LLM agent loop for unit testing. [main/cli/serial_cli.c:617-638]()

```bash
mimi> tool_exec get_current_time {}
tool_exec status: ESP_OK
{"current_time": "2025-02-05T14:23:45Z"}
```

**Sources:** [main/cli/serial_cli.c:617-638]()

#### web_search

Dedicated command for testing web search connectivity and API keys (Tavily or Brave). [main/cli/serial_cli.c:640-769]()

**Sources:** [main/cli/serial_cli.c:640-769]()

### Autonomous System Control

#### heartbeat_trigger

Manually triggers the heartbeat task check of `HEARTBEAT.md` for pending tasks. [main/cli/serial_cli.c:593-602]()

**Sources:** [main/cli/serial_cli.c:593-602](), [main/mimi_config.h:117-118]()

#### cron_start

Starts the cron scheduler immediately. [main/cli/serial_cli.c:605-615]()

**Sources:** [main/cli/serial_cli.c:605-615](), [main/mimi_config.h:113-116]()

## Skills System Debugging

### skill_list / skill_show / skill_search

Commands for inspecting the proactive skills stored in `/spiffs/skills/`. [main/cli/serial_cli.c:333-497]()

- `skill_list`: Summarizes available skills. [main/cli/serial_cli.c:333-352]()
- `skill_show <name>`: Prints the content of a skill file. [main/cli/serial_cli.c:380-408]()
- `skill_search <keyword>`: Searches skill files for specific text. [main/cli/serial_cli.c:432-497]()

**Sources:** [main/cli/serial_cli.c:333-497](), [main/mimi_config.h:124]()

## Serial CLI Implementation Details

### Command Registration Architecture

MimiClaw uses the `esp_console` component to implement the REPL. [main/cli/serial_cli.c:779-1063]()

**Task Priority:** The CLI runs at priority 3 on Core 0. This is lower than the AI agent loop (priority 6, Core 1), allowing the agent to process messages while the CLI remains responsive for monitoring. [main/cli/serial_cli.c:782-783](), [main/mimi_config.h:131-133]()

**Sources:** [main/cli/serial_cli.c:779-1063](), [main/mimi_config.h:130-134]()

## Common Debugging Scenarios

### Agent Loop Hangs
If the agent stops responding:
1. Use `session_list` to see if a session file is active. [main/cli/serial_cli.c:210-215]()
2. Use `heap_info` to check for PSRAM exhaustion. [main/cli/serial_cli.c:238-248]()
3. Use `session_clear <id>` to force a reset of that conversation. [main/cli/serial_cli.c:217-236]()

### WiFi Connection Failures
1. Run `wifi_status` to check the IP. [main/cli/serial_cli.c:54-59]()
2. Use `wifi_scan` to verify the AP is visible. [main/cli/serial_cli.c:324-330]()
3. Use `config_show` to verify credentials haven't been corrupted in NVS. [main/cli/serial_cli.c:557-572]()

### API Key / Proxy Issues
1. Run `config_show` to check if keys are masked correctly (showing first 4 chars). [main/cli/serial_cli.c:557-572]()
2. Test connectivity with `web_search`. [main/cli/serial_cli.c:640-769]()
3. Verify proxy settings with `config_show` if operating in restricted regions. [main/cli/serial_cli.c:557-572]()

**Sources:** [main/cli/serial_cli.c:1-1063]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides guidelines for contributing to MimiClaw, including development workflow, code conventions, testing procedures, and pull request requirements.

## Scope

MimiClaw accepts focused, high-quality contributions that improve reliability, performance, or documentation [CONTRIBUTING.md:3-3](). Contributions are welcomed in the following areas:
- Core firmware features and bug fixes [CONTRIBUTING.md:9-9]().
- Documentation, examples, and diagrams [CONTRIBUTING.md:10-10]().
- Build and tooling improvements [CONTRIBUTING.md:11-11]().
- Tests and CI enhancements [CONTRIBUTING.md:12-12]().

**Note on External Peripherals:** The project is currently not accepting Pull Requests that add or change external peripherals [CONTRIBUTING.md:14-15]().

**Sources:** [CONTRIBUTING.md:1-16]()

## Development Setup

To contribute to the codebase, you must set up the ESP-IDF environment:
- **Toolchain:** Install ESP-IDF v5.5+ [CONTRIBUTING.md:25-25]().
- **Build Targets:** Use `idf.py` for all build operations [CONTRIBUTING.md:26-26]().
- **Configuration:** The default configuration template is located in `main/mimi_secrets.h.example` [CONTRIBUTING.md:27-27]().

**Sources:** [CONTRIBUTING.md:23-27]()

## Issue Reporting

The project uses structured templates for reporting issues on GitHub.

### Bug Reports
When reporting a bug, provide a clear description, reproduction steps (e.g., flashing firmware, sending specific messages), expected behavior, and serial monitor logs [.github/ISSUE_TEMPLATE/bug_report.yml:9-37]().

### Feature Requests
For new features, describe the desired functionality, the motivation (problem it solves), and any alternatives considered [.github/ISSUE_TEMPLATE/feature_request.yml:9-26]().

### Questions
General questions about setup or usage should include relevant context about your environment [.github/ISSUE_TEMPLATE/question.yml:9-19](). For quick help, join the [Discord community](https://discord.gg/r8ZxSvB8Yr) [.github/ISSUE_TEMPLATE/config.yml:3-5]().

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-45](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-27](), [.github/ISSUE_TEMPLATE/question.yml:1-20](), [.github/ISSUE_TEMPLATE/config.yml:1-6]()

## Git Workflow and Branching

### Branching and Commits
- Use short, descriptive branch names [CONTRIBUTING.md:31-31]().
- Keep commit history clean and focused [CONTRIBUTING.md:32-32]().
- Follow the suggested commit style: `docs: ...`, `fix: ...`, `feat: ...` [CONTRIBUTING.md:33-33]().

### Pull Request Process
1. Describe the problem and solution clearly in the PR description [CONTRIBUTING.md:37-37]().
2. Include testing steps and results to validate the change [CONTRIBUTING.md:38-38]().
3. Update documentation (README or Wiki) if behavior changes [CONTRIBUTING.md:39-39]().

**Sources:** [CONTRIBUTING.md:29-40]()

## Code Style and Standards

MimiClaw prioritizes clarity over "clever" code [CONTRIBUTING.md:44-44]().
- **Naming:** Match existing naming and formatting conventions in the codebase [CONTRIBUTING.md:43-43]().
- **Refactoring:** Avoid mixing large refactors with functional changes in a single PR [CONTRIBUTING.md:45-45]().
- **Tests:** Add or update tests when behavior changes. If automated tests aren't available, explain the manual validation process [CONTRIBUTING.md:49-50]().
- **Documentation:** Keep the README and documentation in sync with code changes [CONTRIBUTING.md:54-54]().

### Mapping Natural Language to Code Entities

The following diagram maps high-level contribution concepts to specific files and structures within the MimiClaw repository.

**System Contribution Map**
```mermaid
graph TD
    subgraph "Natural_Language_Concepts"
        ["Bug Report"]
        ["Feature Request"]
        ["Code Style"]
        ["Secrets Config"]
    end

    subgraph "Code_Entity_Space"
        BugTmpl[".github/ISSUE_TEMPLATE/bug_report.yml"]
        FeatTmpl[".github/ISSUE_TEMPLATE/feature_request.yml"]
        ContribDoc["CONTRIBUTING.md"]
        SecretEx["main/mimi_secrets.h.example"]
    end

    ["Bug Report"] --> BugTmpl
    ["Feature Request"] --> FeatTmpl
    ["Code Style"] --> ContribDoc
    ["Secrets Config"] --> SecretEx
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-5](), [CONTRIBUTING.md:1-60]()

## Development Lifecycle

The following diagram illustrates the workflow from local development to a merged contribution.

**Contribution Workflow**
```mermaid
graph LR
    subgraph "Local_Environment"
        Setup["idf.py build"]
        Dev["Edit main/ files"]
        LocalTest["idf.py flash monitor"]
    end

    subgraph "Git_Workflow"
        Branch["git checkout -b"]
        Commit["git commit -m 'feat: ...'"]
        Push["git push origin"]
    end

    subgraph "GitHub_Review"
        PR["Pull Request"]
        Review["Maintainer Review"]
        Merge["MIT License Merge"]
    end

    Setup --> Dev
    Dev --> LocalTest
    LocalTest --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
```

**Sources:** [CONTRIBUTING.md:23-59]()

## License

By contributing to MimiClaw, you agree that your contributions will be licensed under the **MIT License** [CONTRIBUTING.md:59-59]().

**Sources:** [CONTRIBUTING.md:57-59]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/mimi_config.h](main/mimi_config.h)

</details>



This page provides technical reference documentation for developers integrating with, extending, or debugging MimiClaw. It covers configuration constants, data structures, and protocol specifications used throughout the system.

For conceptual explanations of how these APIs are used, see:
- Configuration management: [Build-time Configuration](#2.1)
- Message routing: [Message Bus Pattern](#3.2)
- Tool development: [Adding New Tools](#9.3)

The API reference is organized into three main sections:
- **Configuration Constants** ([Configuration Constants](#10.1)): All `MIMI_*` compile-time constants and their defaults.
- **Message Structures** ([Message Structures](#10.2)): Data structures for the message bus and inter-component communication.
- **Tool Protocol** ([Tool Protocol](#10.3)): Interface specifications for tool implementations.

---

## API Architecture Overview

The following diagram shows how MimiClaw's API layers map to specific code constructs and files in the codebase:

```mermaid
graph TB
    subgraph "Configuration Layer"
        mimi_config_h["mimi_config.h<br/>MIMI_* constants"]
        mimi_secrets_h["mimi_secrets.h<br/>MIMI_SECRET_* overrides"]
        nvs_keys["NVS Flash<br/>MIMI_NVS_* namespaces"]
    end
    
    subgraph "Message Bus API"
        message_bus_h["message_bus.h"]
        mimi_msg_t["mimi_msg_t struct"]
        bus_push["message_bus_push_inbound()"]
        bus_pop["message_bus_pop_inbound()"]
        chan_ids["MIMI_CHAN_* identifiers"]
    end
    
    subgraph "Tool Protocol"
        tool_interface["tool_*_execute()<br/>function signature"]
        tool_input["input_json parameter"]
        tool_output["output buffer<br/>char* + size_t"]
    end
    
    subgraph "Cron API"
        cron_service_h["cron_service.h"]
        cron_job_t["cron_job_t struct"]
        cron_add["cron_add_job()"]
        cron_list["cron_list_jobs()"]
        cron_kind["cron_kind_t enum"]
    end
    
    mimi_config_h --> nvs_keys
    mimi_secrets_h -.-> mimi_config_h
    
    message_bus_h --> mimi_msg_t
    message_bus_h --> bus_push
    message_bus_h --> bus_pop
    message_bus_h --> chan_ids
    
    tool_interface --> tool_input
    tool_interface --> tool_output
    
    cron_service_h --> cron_job_t
    cron_service_h --> cron_add
    cron_service_h --> cron_list
    cron_job_t --> cron_kind
```

**Sources**: [main/mimi_config.h:1-152](), [main/bus/message_bus.h:1-49](), [main/cron/cron_service.h:1-64](), [main/tools/tool_cron.h:1-23]()

---

## Configuration System Reference

MimiClaw uses a three-tier configuration system with strict precedence rules:

```mermaid
graph LR
    subgraph "Priority 1: Build-Time"
        defaults["mimi_config.h<br/>Default values"]
        secrets["mimi_secrets.h<br/>MIMI_SECRET_* overrides"]
    end
    
    subgraph "Priority 2: Runtime"
        nvs_wifi["MIMI_NVS_WIFI<br/>namespace"]
        nvs_tg["MIMI_NVS_TG<br/>namespace"]
        nvs_feishu["MIMI_NVS_FEISHU<br/>namespace"]
        nvs_llm["MIMI_NVS_LLM<br/>namespace"]
        nvs_proxy["MIMI_NVS_PROXY<br/>namespace"]
        nvs_search["MIMI_NVS_SEARCH<br/>namespace"]
    end
    
    subgraph "Active Configuration"
        active["In-memory config<br/>Used by components"]
    end
    
    defaults -.->|"Baseline"| active
    secrets -.->|"Override if defined"| active
    nvs_wifi -->|"Highest priority"| active
    nvs_tg -->|"Highest priority"| active
    nvs_feishu -->|"Highest priority"| active
    nvs_llm -->|"Highest priority"| active
    nvs_proxy -->|"Highest priority"| active
    nvs_search -->|"Highest priority"| active
```

**Sources**: [main/mimi_config.h:6-48](), [main/mimi_config.h:136-155]()

### Configuration Constant Categories

| Category | Prefix | Example | Purpose |
|----------|--------|---------|---------|
| Secrets | `MIMI_SECRET_*` | `MIMI_SECRET_WIFI_SSID` | Sensitive credentials [main/mimi_config.h:10-48]() |
| WiFi | `MIMI_WIFI_*` | `MIMI_WIFI_MAX_RETRY` | Network connection [main/mimi_config.h:51-53]() |
| Telegram | `MIMI_TG_*` | `MIMI_TG_POLL_TIMEOUT_S` | Bot behavior [main/mimi_config.h:56-62]() |
| Feishu | `MIMI_FEISHU_*` | `MIMI_FEISHU_WEBHOOK_PORT` | Lark integration [main/mimi_config.h:65-71]() |
| Agent | `MIMI_AGENT_*` | `MIMI_AGENT_MAX_HISTORY` | AI processing limits [main/mimi_config.h:74-80]() |
| LLM | `MIMI_LLM_*` | `MIMI_LLM_MAX_TOKENS` | LLM API config [main/mimi_config.h:86-94]() |
| Message Bus | `MIMI_BUS_*` | `MIMI_BUS_QUEUE_LEN` | Queue sizes [main/mimi_config.h:97-100]() |
| Storage | `MIMI_SPIFFS_*` | `MIMI_SPIFFS_BASE` | File paths [main/mimi_config.h:103-111]() |
| Cron | `MIMI_CRON_*` | `MIMI_CRON_MAX_JOBS` | Scheduler limits [main/mimi_config.h:114-118]() |
| NVS | `MIMI_NVS_*` | `MIMI_NVS_WIFI` | NVS namespaces [main/mimi_config.h:136-155]() |

**Sources**: [main/mimi_config.h:50-155]()

---

## Message Bus Data Structures

The message bus uses a single unified structure for all inter-component communication:

```mermaid
graph TB
    subgraph "mimi_msg_t Structure"
        channel["channel[16]<br/>Channel identifier"]
        chat_id["chat_id[96]<br/>User/chat identifier"]
        content["*content<br/>Heap-allocated string"]
    end
    
    subgraph "Channel Constants"
        TELEGRAM["MIMI_CHAN_TELEGRAM"]
        FEISHU["MIMI_CHAN_FEISHU"]
        WEBSOCKET["MIMI_CHAN_WEBSOCKET"]
        CLI["MIMI_CHAN_CLI"]
        SYSTEM["MIMI_CHAN_SYSTEM"]
    end
    
    subgraph "Bus Operations"
        push_in["message_bus_push_inbound()"]
        pop_in["message_bus_pop_inbound()"]
        push_out["message_bus_push_outbound()"]
        pop_out["message_bus_pop_outbound()"]
    end
    
    TELEGRAM -.->|"Set channel field"| channel
    FEISHU -.->|"Set channel field"| channel
    WEBSOCKET -.->|"Set channel field"| channel
    CLI -.->|"Set channel field"| channel
    SYSTEM -.->|"Set channel field"| channel
    
    channel --> push_in
    chat_id --> push_in
    content --> push_in
    
    pop_in --> channel
    pop_in --> chat_id
    pop_in --> content
```

**Sources**: [main/bus/message_bus.h:7-19](), [main/bus/message_bus.h:21-48]()

### `mimi_msg_t` Structure Definition

```c
typedef struct {
    char channel[16];       /* "telegram", "websocket", "cli", etc. */
    char chat_id[96];       /* Telegram chat_id, Feishu open_id, or WS client id */
    char *content;          /* Heap-allocated message text (caller must free) */
} mimi_msg_t;
```

**Field Specifications:**

| Field | Size | Purpose | Memory Management |
|-------|------|---------|-------------------|
| `channel` | 16 bytes | Identifies the communication channel | Stack-allocated, copied by value |
| `chat_id` | 96 bytes | Identifies the user or chat session | Stack-allocated, copied by value |
| `content` | Pointer | Message text payload | Heap-allocated, ownership transferred on push |

**Channel Identifiers:**

| Constant | String Value | Usage |
|----------|--------------|-------|
| `MIMI_CHAN_TELEGRAM` | `"telegram"` | Messages from/to Telegram Bot API [main/bus/message_bus.h:8]() |
| `MIMI_CHAN_FEISHU` | `"feishu"` | Messages from/to Feishu/Lark Bot [main/bus/message_bus.h:9]() |
| `MIMI_CHAN_WEBSOCKET` | `"websocket"` | Messages from/to WebSocket clients [main/bus/message_bus.h:10]() |
| `MIMI_CHAN_CLI` | `"cli"` | Messages from/to Serial CLI [main/bus/message_bus.h:11]() |
| `MIMI_CHAN_SYSTEM` | `"system"` | Internal system messages (cron, heartbeat) [main/bus/message_bus.h:12]() |

**Sources**: [main/bus/message_bus.h:7-19]()

### Message Bus API Functions

**`message_bus_push_inbound(const mimi_msg_t *msg)`**
- **Purpose**: Enqueue message for Agent Loop processing.
- **Ownership**: Bus takes ownership of `msg->content`.

**`message_bus_pop_inbound(mimi_msg_t *msg, uint32_t timeout_ms)`**
- **Purpose**: Dequeue message (blocking).
- **Ownership**: Caller must free `msg->content`.

**Sources**: [main/bus/message_bus.h:35-42]()

---

## Cron Service Data Structures

The cron scheduler manages recurring and one-shot tasks.

### `cron_kind_t` Enum

```c
typedef enum {
    CRON_KIND_EVERY = 0,   /* Recurring interval in seconds */
    CRON_KIND_AT    = 1,   /* One-shot at unix timestamp */
} cron_kind_t;
```
**Sources**: [main/cron/cron_service.h:8-11]()

### `cron_job_t` Structure

```c
typedef struct {
    char id[9];            /* 8-char hex ID + null */
    char name[32];         /* Human-readable name */
    bool enabled;          /* Enable/disable flag */
    cron_kind_t kind;      /* EVERY or AT */
    uint32_t interval_s;   /* For EVERY: interval in seconds */
    int64_t at_epoch;      /* For AT: unix timestamp */
    char message[256];     /* Message to inject into inbound queue */
    char channel[16];      /* Reply channel (default "system") */
    char chat_id[96];      /* Reply chat_id/open_id (default "cron") */
    int64_t last_run;      /* Last run epoch */
    int64_t next_run;      /* Next run epoch */
    bool delete_after_run; /* Remove job after firing (for AT jobs) */
} cron_job_t;
```
**Sources**: [main/cron/cron_service.h:14-27]()

---

## Tool Protocol Specification

Tools follow a standardized interface for integration with the Agent Loop.

### Tool Function Interface

All tools must implement the following function signature:

```c
esp_err_t tool_NAME_execute(const char *input_json, char *output, size_t output_size);
```

**Parameters:**

| Parameter | Type | Direction | Description |
|-----------|------|-----------|-------------|
| `input_json` | `const char*` | Input | JSON string containing tool parameters |
| `output` | `char*` | Output | Buffer for JSON result string |
| `output_size` | `size_t` | Input | Size of output buffer in bytes |

**Sources**: [main/tools/tool_cron.h:10-22]()

### Built-in Cron Tools

| Tool Function | Purpose | Input JSON |
|---------------|---------|------------|
| `tool_cron_add_execute` | Add a scheduled job | `{ name, schedule_type, interval_s, at_epoch, message }` [main/tools/tool_cron.h:10]() |
| `tool_cron_list_execute` | List all jobs | `{}` [main/tools/tool_cron.h:16]() |
| `tool_cron_remove_execute` | Remove job by ID | `{ job_id }` [main/tools/tool_cron.h:22]() |

**Sources**: [main/tools/tool_cron.h:1-23]()

---

## Child Pages

For deep technical details on each area, refer to the following sub-pages:

- **[Configuration Constants](#10.1)** — Comprehensive list of `MIMI_*` constants from `mimi_config.h` and `mimi_secrets.h`, their purposes and defaults.
- **[Message Structures](#10.2)** — Document `mimi_msg_t`, `cron_job_t`, and other key data structures.
- **[Tool Protocol](#10.3)** — Define tool execution interface: input JSON format, output format, and execution flow.

---

# Page: Configuration Constants

# Configuration Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [main/mimi_config.h](main/mimi_config.h)
- [main/mimi_secrets.h.example](main/mimi_secrets.h.example)

</details>



This page provides a comprehensive reference for all configuration constants defined in MimiClaw. These constants control system behavior across network settings, task allocation, memory limits, API endpoints, and storage paths. The constants are primarily defined in [main/mimi_config.h:1-163]() and [main/mimi_secrets.h.example:1-38]().

For information about runtime configuration via NVS storage and CLI commands, see [2.4](). For details on how these constants affect system initialization, see [3.1]().

---

## Configuration Hierarchy

MimiClaw uses a two-tier configuration system:

1. **Build-time Secrets** (`mimi_secrets.h`): User-provided credentials and API keys that override all defaults. This file is generated by copying the template [main/mimi_secrets.h.example:1-38]() and is excluded from version control via [.gitignore:18-31]().
2. **Default Constants** ([main/mimi_config.h:1-163]()): System-wide defaults for behavior, limits, and resource allocation.

**Configuration Hierarchy and Override Flow**

```mermaid
graph TB
    subgraph "Development Environment"
        Developer["Developer"]
        Template["mimi_secrets.h.example<br/>Template file"]
        Secrets["mimi_secrets.h<br/>User-created, gitignored"]
    end

    subgraph "Build System"
        Config["mimi_config.h<br/>System defaults"]
        Compile["Compile Time<br/>idf.py build"]
        Firmware["Firmware Binary<br/>Embedded constants"]
    end

    subgraph "Target Hardware (ESP32-S3)"
        Runtime["Runtime Execution"]
        NVS["NVS Flash Storage<br/>(wifi_config, llm_config, etc.)"]
        Active["Active Configuration<br/>In-memory state"]
    end
    
    Developer -->|"cp"| Template
    Template -->|"Edit credentials"| Secrets
    Secrets -->|"#include"| Config
    Config -->|"#ifndef guards"| Compile
    Compile -->|"Embeds constants"| Firmware
    Firmware -->|"Flash to device"| Runtime
    Runtime -->|"Load overrides"| NVS
    Runtime -->|"Fallback to"| Firmware
    NVS -->|"Higher priority"| Active
    Firmware -->|"Default values"| Active
```

**Sources:** [main/mimi_config.h:1-8](), [main/mimi_secrets.h.example:1-38](), [.gitignore:18-31]()

---

## Build-time Secret Constants

Build-time secrets are defined in `mimi_secrets.h`. These constants provide default credentials that can be overridden at runtime via NVS storage.

**MIMI_SECRET_* Constants**

| Constant | Purpose | Example Value | Required |
|----------|---------|---------------|----------|
| `MIMI_SECRET_WIFI_SSID` | WiFi network name | `"MyNetwork"` | Optional* |
| `MIMI_SECRET_WIFI_PASS` | WiFi password | `"password123"` | Optional* |
| `MIMI_SECRET_TG_TOKEN` | Telegram bot token | `"1234567890:ABCdef..."` | No |
| `MIMI_SECRET_FEISHU_APP_ID` | Feishu app identifier | `"cli_a1b2c3d4e5"` | No |
| `MIMI_SECRET_FEISHU_APP_SECRET` | Feishu app secret | `"secret123"` | No |
| `MIMI_SECRET_API_KEY` | LLM API key (Anthropic/OpenAI) | `"sk-ant-..."` | Yes** |
| `MIMI_SECRET_MODEL` | LLM model name | `"claude-opus-4-5"` | No |
| `MIMI_SECRET_MODEL_PROVIDER` | LLM provider | `"anthropic"` or `"openai"` | No |
| `MIMI_SECRET_PROXY_HOST` | HTTP/SOCKS5 proxy hostname | `"proxy.example.com"` | No |
| `MIMI_SECRET_PROXY_PORT` | Proxy port number | `"1080"` | No |
| `MIMI_SECRET_PROXY_TYPE` | Proxy protocol | `"http"` or `"socks5"` | No |
| `MIMI_SECRET_SEARCH_KEY` | Brave Search API key | `"BSA..."` | No |
| `MIMI_SECRET_TAVILY_KEY` | Tavily Search API key | `"tvly-..."` | No |

\* If not provided at build-time, WiFi must be configured via captive portal on first boot or via `set_wifi` CLI command.
\** Required for LLM functionality. System will start but agent loop will fail without a valid API key.

**Fallback Mechanism**

```mermaid
graph LR
    Check{{"#ifndef<br/>MIMI_SECRET_*"}}
    UserDef["User-defined value<br/>from mimi_secrets.h"]
    DefaultDef["Default empty string<br/>#define MIMI_SECRET_* \"\""]
    Usage["Used by system"]
    
    Check -->|"Already defined"| UserDef
    Check -->|"Not defined"| DefaultDef
    UserDef --> Usage
    DefaultDef --> Usage
```

**Sources:** [main/mimi_config.h:6-48](), [main/mimi_secrets.h.example:13-37]()

---

## WiFi Configuration

Constants controlling WiFi connectivity and reconnection behavior.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_WIFI_MAX_RETRY` | `10` | Maximum connection attempts before giving up [main/mimi_config.h:51]() |
| `MIMI_WIFI_RETRY_BASE_MS` | `1000` | Initial retry delay in milliseconds [main/mimi_config.h:52]() |
| `MIMI_WIFI_RETRY_MAX_MS` | `30000` | Maximum retry delay with exponential backoff [main/mimi_config.h:53]() |

**Retry Pattern:** Exponential backoff starting at 1 second, doubling each retry up to 30 seconds maximum.

**Sources:** [main/mimi_config.h:50-53]()

---

## Telegram Bot Configuration

Constants for Telegram bot integration and task allocation.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_TG_POLL_TIMEOUT_S` | `30` | Long polling timeout in seconds [main/mimi_config.h:56]() |
| `MIMI_TG_MAX_MSG_LEN` | `4096` | Maximum message length (Telegram limit) [main/mimi_config.h:57]() |
| `MIMI_TG_POLL_STACK` | `12 * 1024` | Stack size for polling task (12KB) [main/mimi_config.h:58]() |
| `MIMI_TG_POLL_PRIO` | `5` | FreeRTOS task priority [main/mimi_config.h:59]() |
| `MIMI_TG_POLL_CORE` | `0` | CPU core assignment (Core 0 = I/O) [main/mimi_config.h:60]() |
| `MIMI_TG_CARD_SHOW_MS` | `3000` | Duration to show status cards (milliseconds) [main/mimi_config.h:61]() |
| `MIMI_TG_CARD_BODY_SCALE` | `3` | Scale factor for card text size [main/mimi_config.h:62]() |

**Task Allocation:** Telegram polling runs on Core 0 (network I/O core) with priority 5.

**Sources:** [main/mimi_config.h:55-62]()

---

## Feishu Bot Configuration

Constants for Feishu (Lark) bot integration including WebSocket and webhook server.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_FEISHU_MAX_MSG_LEN` | `4096` | Maximum message length [main/mimi_config.h:65]() |
| `MIMI_FEISHU_POLL_STACK` | `12 * 1024` | Stack size for polling task (12KB) [main/mimi_config.h:66]() |
| `MIMI_FEISHU_POLL_PRIO` | `5` | FreeRTOS task priority [main/mimi_config.h:67]() |
| `MIMI_FEISHU_POLL_CORE` | `0` | CPU core assignment (Core 0 = I/O) [main/mimi_config.h:68]() |
| `MIMI_FEISHU_WEBHOOK_PORT` | `18790` | HTTP webhook server port [main/mimi_config.h:69]() |
| `MIMI_FEISHU_WEBHOOK_PATH` | `"/feishu/events"` | Webhook endpoint path [main/mimi_config.h:70]() |
| `MIMI_FEISHU_WEBHOOK_MAX_BODY` | `16 * 1024` | Maximum webhook payload size (16KB) [main/mimi_config.h:71]() |

**Sources:** [main/mimi_config.h:64-71]()

---

## Agent Loop Configuration

Constants controlling the ReAct agent behavior and tool execution limits.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_AGENT_STACK` | `24 * 1024` | Stack size for agent task (24KB, largest in system) [main/mimi_config.h:74]() |
| `MIMI_AGENT_PRIO` | `6` | FreeRTOS task priority (highest) [main/mimi_config.h:75]() |
| `MIMI_AGENT_CORE` | `1` | CPU core assignment (Core 1 = AI processing) [main/mimi_config.h:76]() |
| `MIMI_AGENT_MAX_HISTORY` | `20` | Maximum conversation messages to retain [main/mimi_config.h:77]() |
| `MIMI_AGENT_MAX_TOOL_ITER` | `10` | Maximum ReAct loop iterations [main/mimi_config.h:78]() |
| `MIMI_MAX_TOOL_CALLS` | `4` | Maximum tools callable in single iteration [main/mimi_config.h:79]() |
| `MIMI_AGENT_SEND_WORKING_STATUS` | `1` | Send "working..." status messages (0=disabled) [main/mimi_config.h:80]() |

**ReAct Pattern:** Agent can loop up to 10 times, calling up to 4 tools per iteration before finalizing response.

**Sources:** [main/mimi_config.h:73-80]()

---

## Timezone Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_TIMEZONE` | `"PST8PDT,M3.2.0,M11.1.0"` | POSIX timezone format for Pacific Time with DST [main/mimi_config.h:83]() |

**Sources:** [main/mimi_config.h:82-83]()

---

## LLM Configuration

Constants for LLM provider integration, API endpoints, and streaming behavior.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_LLM_DEFAULT_MODEL` | `"claude-opus-4-5"` | Default model name [main/mimi_config.h:86]() |
| `MIMI_LLM_PROVIDER_DEFAULT` | `"anthropic"` | Default provider (`"anthropic"` or `"openai"`) [main/mimi_config.h:87]() |
| `MIMI_LLM_MAX_TOKENS` | `4096` | Maximum tokens in LLM response [main/mimi_config.h:88]() |
| `MIMI_LLM_API_URL` | `"https://api.anthropic.com/v1/messages"` | Anthropic API endpoint [main/mimi_config.h:89]() |
| `MIMI_OPENAI_API_URL` | `"https://api.openai.com/v1/chat/completions"` | OpenAI API endpoint [main/mimi_config.h:90]() |
| `MIMI_LLM_API_VERSION` | `"2023-06-01"` | Anthropic API version header [main/mimi_config.h:91]() |
| `MIMI_LLM_STREAM_BUF_SIZE` | `32 * 1024` | Streaming response buffer (32KB) [main/mimi_config.h:92]() |
| `MIMI_LLM_LOG_VERBOSE_PAYLOAD` | `0` | Log full request/response payloads (0=disabled) [main/mimi_config.h:93]() |
| `MIMI_LLM_LOG_PREVIEW_BYTES` | `160` | Bytes to preview in logs when verbose disabled [main/mimi_config.h:94]() |

**Sources:** [main/mimi_config.h:85-94]()

---

## Message Bus Configuration

Constants for the central message routing system.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_BUS_QUEUE_LEN` | `16` | FreeRTOS queue depth for inbound/outbound messages [main/mimi_config.h:97]() |
| `MIMI_OUTBOUND_STACK` | `12 * 1024` | Stack size for outbound dispatch task (12KB) [main/mimi_config.h:98]() |
| `MIMI_OUTBOUND_PRIO` | `5` | FreeRTOS task priority [main/mimi_config.h:99]() |
| `MIMI_OUTBOUND_CORE` | `0` | CPU core assignment (Core 0 = I/O) [main/mimi_config.h:100]() |

**Sources:** [main/mimi_config.h:96-100]()

---

## Memory and SPIFFS Configuration

Constants defining file paths and memory buffer sizes for persistent storage.

**Directory Structure Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_SPIFFS_BASE` | `"/spiffs"` | SPIFFS mount point [main/mimi_config.h:103]() |
| `MIMI_SPIFFS_CONFIG_DIR` | `"/spiffs/config"` | Configuration files directory [main/mimi_config.h:104]() |
| `MIMI_SPIFFS_MEMORY_DIR` | `"/spiffs/memory"` | Memory and daily notes directory [main/mimi_config.h:105]() |
| `MIMI_SPIFFS_SESSION_DIR` | `"/spiffs/sessions"` | Chat session history directory [main/mimi_config.h:106]() |

**File Path Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_MEMORY_FILE` | `"/spiffs/memory/MEMORY.md"` | Long-term memory facts [main/mimi_config.h:107]() |
| `MIMI_SOUL_FILE` | `"/spiffs/config/SOUL.md"` | Bot personality definition [main/mimi_config.h:108]() |
| `MIMI_USER_FILE` | `"/spiffs/config/USER.md"` | User profile and preferences [main/mimi_config.h:109]() |

**Buffer and Limit Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_CONTEXT_BUF_SIZE` | `16 * 1024` | System prompt assembly buffer (16KB) [main/mimi_config.h:110]() |
| `MIMI_SESSION_MAX_MSGS` | `20` | Maximum messages per session history [main/mimi_config.h:111]() |

**SPIFFS File Path Mapping**

```mermaid
graph TB
    Base["/spiffs<br/>MIMI_SPIFFS_BASE"]
    
    ConfigDir["/spiffs/config<br/>MIMI_SPIFFS_CONFIG_DIR"]
    MemoryDir["/spiffs/memory<br/>MIMI_SPIFFS_MEMORY_DIR"]
    SessionDir["/spiffs/sessions<br/>MIMI_SPIFFS_SESSION_DIR"]
    SkillsDir["/spiffs/skills<br/>MIMI_SKILLS_PREFIX"]
    
    Soul["SOUL.md<br/>MIMI_SOUL_FILE"]
    User["USER.md<br/>MIMI_USER_FILE"]
    Memory["MEMORY.md<br/>MIMI_MEMORY_FILE"]
    DailyNotes["YYYY-MM-DD.md<br/>Daily notes"]
    Sessions["tg_12345.jsonl<br/>Session history"]
    Skills["*.md<br/>Skill files"]
    Cron["cron.json<br/>MIMI_CRON_FILE"]
    Heartbeat["HEARTBEAT.md<br/>MIMI_HEARTBEAT_FILE"]
    
    Base --> ConfigDir
    Base --> MemoryDir
    Base --> SessionDir
    Base --> SkillsDir
    Base --> Cron
    Base --> Heartbeat
    
    ConfigDir --> Soul
    ConfigDir --> User
    MemoryDir --> Memory
    MemoryDir --> DailyNotes
    SessionDir --> Sessions
    SkillsDir --> Skills
```

**Sources:** [main/mimi_config.h:102-111](), [main/mimi_config.h:114-118](), [main/mimi_config.h:124]()

---

## Cron and Heartbeat Configuration

Constants for autonomous scheduling and proactive task checking.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_CRON_FILE` | `"/spiffs/cron.json"` | Cron schedule storage file [main/mimi_config.h:114]() |
| `MIMI_CRON_MAX_JOBS` | `16` | Maximum scheduled jobs [main/mimi_config.h:115]() |
| `MIMI_CRON_CHECK_INTERVAL_MS` | `60000` | Check interval (60 seconds) [main/mimi_config.h:116]() |
| `MIMI_HEARTBEAT_FILE` | `"/spiffs/HEARTBEAT.md"` | Proactive task checklist [main/mimi_config.h:117]() |
| `MIMI_HEARTBEAT_INTERVAL_MS` | `1800000` | Check interval (30 minutes) [main/mimi_config.h:118]() |

**Sources:** [main/mimi_config.h:113-118]()

---

## NVS Configuration

Constants defining NVS (Non-Volatile Storage) namespaces and keys for runtime configuration.

**NVS Namespace Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_NVS_WIFI` | `"wifi_config"` | WiFi credentials namespace [main/mimi_config.h:136]() |
| `MIMI_NVS_TG` | `"tg_config"` | Telegram bot configuration [main/mimi_config.h:137]() |
| `MIMI_NVS_FEISHU` | `"feishu_config"` | Feishu bot configuration [main/mimi_config.h:138]() |
| `MIMI_NVS_LLM` | `"llm_config"` | LLM provider and model settings [main/mimi_config.h:139]() |
| `MIMI_NVS_PROXY` | `"proxy_config"` | HTTP/SOCKS5 proxy settings [main/mimi_config.h:140]() |
| `MIMI_NVS_SEARCH` | `"search_config"` | Web search API keys [main/mimi_config.h:141]() |

**NVS Key Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_NVS_KEY_SSID` | `"ssid"` | WiFi network name [main/mimi_config.h:144]() |
| `MIMI_NVS_KEY_PASS` | `"password"` | WiFi password [main/mimi_config.h:145]() |
| `MIMI_NVS_KEY_TG_TOKEN` | `"bot_token"` | Telegram bot token [main/mimi_config.h:146]() |
| `MIMI_NVS_KEY_FEISHU_APP_ID` | `"app_id"` | Feishu app ID [main/mimi_config.h:147]() |
| `MIMI_NVS_KEY_FEISHU_APP_SECRET` | `"app_secret"` | Feishu app secret [main/mimi_config.h:148]() |
| `MIMI_NVS_KEY_API_KEY` | `"api_key"` | LLM API key [main/mimi_config.h:149]() |
| `MIMI_NVS_KEY_TAVILY_KEY` | `"tavily_key"` | Tavily API key [main/mimi_config.h:150]() |
| `MIMI_NVS_KEY_MODEL` | `"model"` | LLM model name [main/mimi_config.h:151]() |
| `MIMI_NVS_KEY_PROVIDER` | `"provider"` | LLM provider name [main/mimi_config.h:152]() |
| `MIMI_NVS_KEY_PROXY_HOST` | `"host"` | Proxy hostname [main/mimi_config.h:153]() |
| `MIMI_NVS_KEY_PROXY_PORT` | `"port"` | Proxy port [main/mimi_config.h:154]() |
| `MIMI_NVS_KEY_PROXY_TYPE` | `"proxy_type"` | Proxy type (http/socks5) [main/mimi_config.h:155]() |

**NVS Storage Organization**

```mermaid
graph TB
    subgraph "NVS Flash Partition"
        WiFiNS["wifi_config namespace<br/>MIMI_NVS_WIFI"]
        TGNS["tg_config namespace<br/>MIMI_NVS_TG"]
        FeishuNS["feishu_config namespace<br/>MIMI_NVS_FEISHU"]
        LLMNS["llm_config namespace<br/>MIMI_NVS_LLM"]
        ProxyNS["proxy_config namespace<br/>MIMI_NVS_PROXY"]
        SearchNS["search_config namespace<br/>MIMI_NVS_SEARCH"]
    end
    
    WiFiNS --> SSID["key: ssid<br/>MIMI_NVS_KEY_SSID"]
    WiFiNS --> Pass["key: password<br/>MIMI_NVS_KEY_PASS"]
    TGNS --> Token["key: bot_token<br/>MIMI_NVS_KEY_TG_TOKEN"]
    FeishuNS --> AppID["key: app_id<br/>MIMI_NVS_KEY_FEISHU_APP_ID"]
    FeishuNS --> AppSecret["key: app_secret<br/>MIMI_NVS_KEY_FEISHU_APP_SECRET"]
    LLMNS --> APIKey["key: api_key<br/>MIMI_NVS_KEY_API_KEY"]
    LLMNS --> Model["key: model<br/>MIMI_NVS_KEY_MODEL"]
    LLMNS --> Provider["key: provider<br/>MIMI_NVS_KEY_PROVIDER"]
    SearchNS --> TavilyKey["key: tavily_key<br/>MIMI_NVS_KEY_TAVILY_KEY"]
    ProxyNS --> ProxyHost["key: host<br/>MIMI_NVS_KEY_PROXY_HOST"]
    ProxyNS --> ProxyPort["key: port<br/>MIMI_NVS_KEY_PROXY_PORT"]
    ProxyNS --> ProxyType["key: proxy_type<br/>MIMI_NVS_KEY_PROXY_TYPE"]
```

**Sources:** [main/mimi_config.h:135-155]()

---

## WiFi Onboarding (Captive Portal) Configuration

Constants for first-boot WiFi configuration via captive portal.

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIMI_ONBOARD_AP_PREFIX` | `"MimiClaw-"` | Access point SSID prefix [main/mimi_config.h:158]() |
| `MIMI_ONBOARD_AP_PASS` | `""` | Access point password (empty = open) [main/mimi_config.h:159]() |
| `MIMI_ONBOARD_HTTP_PORT` | `80` | HTTP configuration server port [main/mimi_config.h:160]() |
| `MIMI_ONBOARD_DNS_STACK` | `4 * 1024` | DNS server task stack size (4KB) [main/mimi_config.h:161]() |
| `MIMI_ONBOARD_MAX_SCAN` | `20` | Maximum WiFi networks to scan [main/mimi_config.h:162]() |

**Sources:** [main/mimi_config.h:157-163]()

---

## Constant Naming Conventions

MimiClaw configuration constants follow consistent naming patterns:

| Prefix Pattern | Usage | Examples |
|----------------|-------|----------|
| `MIMI_SECRET_*` | Build-time secrets (credentials, API keys) | `MIMI_SECRET_API_KEY` |
| `MIMI_*_STACK` | FreeRTOS task stack sizes (in bytes) | `MIMI_AGENT_STACK` |
| `MIMI_*_PRIO` | FreeRTOS task priorities (0-24) | `MIMI_AGENT_PRIO` |
| `MIMI_*_CORE` | CPU core assignment (0 or 1) | `MIMI_AGENT_CORE` |
| `MIMI_*_MAX_*` | Size/count limits | `MIMI_AGENT_MAX_HISTORY` |
| `MIMI_*_FILE` | SPIFFS file paths | `MIMI_MEMORY_FILE` |
| `MIMI_NVS_*` | NVS namespace names | `MIMI_NVS_WIFI` |
| `MIMI_NVS_KEY_*` | NVS key names | `MIMI_NVS_KEY_SSID` |

**Sources:** [main/mimi_config.h:1-163]()

---

# Page: Message Structures

# Message Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/llm/llm_proxy.h](main/llm/llm_proxy.h)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)
- [main/tools/tool_web_search.c](main/tools/tool_web_search.c)
- [main/tools/tool_web_search.h](main/tools/tool_web_search.h)

</details>



This document provides a technical reference for the message data structures and message bus API used throughout MimiClaw. It covers the `mimi_msg_t` structure, channel identifiers, and the LLM-specific response structures used during tool execution and agent reasoning.

---

## Core Message Structure

The `mimi_msg_t` structure is the fundamental data type for all messages flowing through MimiClaw's message bus. It provides a uniform interface for messages originating from any communication channel.

### mimi_msg_t Definition

```c
typedef struct {
    char channel[16];       /* "telegram", "websocket", "cli" */
    char chat_id[96];       /* Telegram/Feishu chat_id, open_id, or WS client id */
    char *content;          /* Heap-allocated message text (caller must free) */
} mimi_msg_t;
```

**Field Specifications:**

| Field | Type | Size | Purpose |
|-------|------|------|---------|
| `channel` | `char[]` | 16 bytes | Identifies the originating or destination channel using predefined constants. |
| `chat_id` | `char[]` | 96 bytes | Channel-specific session identifier (Telegram chat ID, Feishu open_id, WebSocket client ID). |
| `content` | `char*` | Heap-allocated | Message text content. Must be dynamically allocated and freed by the consumer. |

**Memory Ownership Rules:**

- When pushing to a queue via `message_bus_push_inbound()` or `message_bus_push_outbound()`, the bus takes ownership of `msg->content` [main/bus/message_bus.h:28-29]().
- When popping from a queue via `message_bus_pop_inbound()` or `message_bus_pop_outbound()`, the caller must free `msg->content` when done [main/bus/message_bus.h:34-35]().

**Sources:** [main/bus/message_bus.h:15-19]()

---

## Channel Identifiers

MimiClaw defines standard channel identifiers as preprocessor constants. These are used in the `mimi_msg_t.channel` field to route messages correctly.

### Channel Constants

```c
#define MIMI_CHAN_TELEGRAM   "telegram"
#define MIMI_CHAN_FEISHU     "feishu"
#define MIMI_CHAN_WEBSOCKET  "websocket"
#define MIMI_CHAN_CLI        "cli"
#define MIMI_CHAN_SYSTEM     "system"
```

**Diagram: Channel Identifier to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SysEvt["System Event"]
    end

    subgraph "Code Entity Space"
        MB["mimi_msg_t"]
        
        subgraph "Message Bus Logic (main/bus/message_bus.c)"
            INBOUND["message_bus_push_inbound"]
            OUTBOUND["message_bus_push_outbound"]
        end

        subgraph "Channel Implementations"
            TG["MIMI_CHAN_TELEGRAM"]
            FS["MIMI_CHAN_FEISHU"]
            WS["MIMI_CHAN_WEBSOCKET"]
            CLI["MIMI_CHAN_CLI"]
            SYS["MIMI_CHAN_SYSTEM"]
        end
    end

    UserMsg --> MB
    SysEvt --> MB
    MB -- "push" --> INBOUND
    OUTBOUND -- "pop" --> MB

    MB -. "routing" .-> TG
    MB -. "routing" .-> FS
    MB -. "routing" .-> WS
    MB -. "routing" .-> CLI
    MB -. "routing" .-> SYS
```

**Sources:** [main/bus/message_bus.h:7-12](), [main/bus/message_bus.c:25-59]()

---

## LLM Response Structures

When the Agent Loop interacts with the `llm_proxy`, it uses structured types to handle text generation and tool calls simultaneously.

### llm_tool_call_t

Represents a single tool invocation requested by the LLM.

```c
typedef struct {
    char id[64];        /* "toolu_xxx" */
    char name[32];      /* "web_search" */
    char *input;        /* heap-allocated JSON string */
    size_t input_len;
} llm_tool_call_t;
```

### llm_response_t

The container for a complete LLM turn, potentially containing both text and multiple tool calls.

```c
typedef struct {
    char *text;                                  /* accumulated text blocks */
    size_t text_len;
    llm_tool_call_t calls[MIMI_MAX_TOOL_CALLS];
    int call_count;
    bool tool_use;                               /* stop_reason == "tool_use" */
} llm_response_t;
```

**Sources:** [main/llm/llm_proxy.h:32-45]()

---

## Message Bus API

The message bus provides thread-safe FreeRTOS queue wrappers for inter-module communication.

### Initialization

```c
esp_err_t message_bus_init(void);
```
Creates `s_inbound_queue` and `s_outbound_queue` with depth `MIMI_BUS_QUEUE_LEN` [main/bus/message_bus.c:13-14]().

### Inbound & Outbound Operations

| Function | Direction | Description |
|----------|-----------|-------------|
| `message_bus_push_inbound` | Channel -> Agent | Pushes a message to the Agent Loop. [main/bus/message_bus.c:25-32]() |
| `message_bus_pop_inbound` | Agent -> Agent | Blocks until a message arrives for the Agent. [main/bus/message_bus.c:34-41]() |
| `message_bus_push_outbound` | Agent -> Channel | Pushes a response to the dispatch task. [main/bus/message_bus.c:43-50]() |
| `message_bus_pop_outbound` | Dispatcher -> Channel | Blocks until a response is ready for delivery. [main/bus/message_bus.c:52-59]() |

---

## Data Flow: From Tool to Message

The following diagram bridges the "Natural Language" intent of a tool (like searching the web) to the specific "Code Entities" that handle the data structures.

**Diagram: Tool Execution to Message Bus Flow**

```mermaid
sequenceDiagram
    participant LLM as "LLM API (Anthropic/OpenAI)"
    participant Proxy as "llm_proxy.c"
    participant Resp as "llm_response_t"
    participant Tool as "tool_web_search.c"
    participant Bus as "message_bus.c"

    LLM-->>Proxy: JSON Response (tool_use)
    Proxy->>Resp: llm_chat_tools() parses response
    Note right of Resp: name: "web_search"<br/>input: '{"query": "..."}'
    
    Resp->>Tool: tool_web_search_execute(input_json, output, size)
    Tool-->>Resp: Formatted Results (char* output)
    
    Note over Resp: Agent Loop processes results...
    
    Resp->>Bus: message_bus_push_outbound(mimi_msg_t)
    Note right of Bus: channel: "telegram"<br/>content: "Final Answer"
```

**Sources:** [main/llm/llm_proxy.h:58-61](), [main/tools/tool_web_search.h:19](), [main/bus/message_bus.h:42]()

---

## Cron and Autonomous Structures

The Cron service uses a specialized structure that is eventually converted into a `mimi_msg_t` to trigger the agent.

### cron_job_t

```c
typedef struct {
    char id[9];            /* 8-char hex ID + null */
    char name[32];
    bool enabled;
    cron_kind_t kind;      /* CRON_KIND_EVERY or CRON_KIND_AT */
    uint32_t interval_s;   /* For EVERY: interval in seconds */
    int64_t at_epoch;      /* For AT: unix timestamp */
    char message[256];     /* Message to inject into inbound queue */
    char channel[16];      /* Reply channel (default "system") */
    char chat_id[96];      /* Reply chat_id/open_id (default "cron") */
    int64_t last_run;      /* Last run epoch */
    int64_t next_run;      /* Next run epoch */
    bool delete_after_run; /* Remove job after firing (for AT jobs) */
} cron_job_t;
```

When a job fires, the `cron_service` populates a `mimi_msg_t` using the `message`, `channel`, and `chat_id` fields and pushes it to the inbound queue using `message_bus_push_inbound`.

**Sources:** [main/cron/cron_service.h:14-27](), [main/tools/tool_cron.h:10-22]()

---

# Page: Tool Protocol

# Tool Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)
- [main/tools/tool_registry.c](main/tools/tool_registry.c)
- [main/tools/tool_registry.h](main/tools/tool_registry.h)

</details>



This page specifies the tool execution protocol used by MimiClaw. It defines the interface contract that all tools must implement, the data structures used for tool calls, and the conventions for input/output formatting and error handling.

For information about how the Agent Loop orchestrates tool execution within the ReAct pattern, see [Agent Loop and ReAct Pattern](). For an overview of available tools and their capabilities, see [Tool System]().

## Tool Execution Interface

All tools in MimiClaw implement a standardized function signature that accepts JSON input and writes plain text or structured output to a caller-provided buffer. Tools are managed by a central registry that handles registration and dispatching.

### Standard Signature

```c
esp_err_t tool_<name>_execute(const char *input_json, char *output, size_t output_size);
```

**Parameters:**
- `input_json`: Null-terminated JSON string containing tool-specific parameters.
- `output`: Caller-allocated buffer for writing results.
- `output_size`: Size of the output buffer in bytes.

**Return Value:**
- `ESP_OK` on successful execution.
- `ESP_ERR_INVALID_ARG` for malformed input JSON or missing required fields.
- `ESP_ERR_NOT_FOUND` if a requested tool is not in the registry.

### mimi_tool_t Structure

The `mimi_tool_t` struct defines the metadata and execution entry point for every tool:

```c
typedef struct {
    const char *name;
    const char *description;
    const char *input_schema_json;  /* JSON Schema string for input */
    esp_err_t (*execute)(const char *input_json, char *output, size_t output_size);
} mimi_tool_t;
```

**Sources:** [main/tools/tool_registry.h:6-11]()

## Tool Call Structure from LLM

When an LLM decides to invoke a tool, it returns structured data parsed into the `llm_tool_call_t` type. The Agent Loop extracts these calls from the LLM response and executes them sequentially.

### llm_tool_call_t Structure

```c
typedef struct {
    char id[64];        /* Tool call identifier, e.g. "toolu_xxx" */
    char name[32];      /* Tool name, e.g. "web_search" */
    char *input;        /* Heap-allocated JSON string with parameters */
    size_t input_len;   /* Length of input string */
} llm_tool_call_t;
```

The `input` field is a JSON string generated by the LLM that conforms to the tool's expected input schema. This string is passed directly to the tool's `execute()` function via `tool_registry_execute`.

**Sources:** [main/agent/agent_loop.c:155-156]()

### llm_response_t Structure

The complete LLM response structure contains both text output and tool calls:

```c
typedef struct {
    char *text;                                  /* Accumulated text blocks */
    size_t text_len;
    llm_tool_call_t calls[MIMI_MAX_TOOL_CALLS];
    int call_count;
    bool tool_use;                               /* true if stop_reason == "tool_use" */
} llm_response_t;
```

When `tool_use` is `true`, the response contains tool calls. The `agent_loop_task` iterates through `calls[]` and executes each tool.

**Sources:** [main/agent/agent_loop.c:140-169]()

## Tool Execution Flow

The following diagram illustrates how the `agent_loop_task` coordinates with the `tool_registry` and specific tool implementations.

### Tool Orchestration Diagram

```mermaid
sequenceDiagram
    participant Agent as "agent_loop_task (agent_loop.c)"
    participant Registry as "tool_registry_execute (tool_registry.c)"
    participant Tool as "tool_xxx_execute (tool_*.c)"
    
    Agent->>Registry: "tool_registry_execute(call->name, input, output, size)"
    
    alt "Tool: web_search"
        Registry->>Tool: "tool_web_search_execute"
        Tool-->>Registry: "Search results (text)"
    else "Tool: cron_add"
        Registry->>Tool: "tool_cron_add_execute"
        Tool-->>Registry: "Confirmation (text)"
    else "Tool: gpio_write"
        Registry->>Tool: "tool_gpio_write_execute"
        Tool-->>Registry: "Pin status (text)"
    end
    
    Registry-->>Agent: "esp_err_t + output buffer"
    
    Note over Agent: "Wraps output in tool_result block"
    Agent->>Agent: "Update session history"
```

**Sources:** [main/agent/agent_loop.c:140-169](), [main/tools/tool_registry.c:215-228]()

## Tool Input and Context Patching

Before execution, certain tools (like `cron_add`) require context from the current message turn that the LLM might not provide correctly, such as the `chat_id` or `channel`. The `agent_loop.c` includes logic to "patch" these JSON inputs.

### Context Patching Logic

If the LLM calls `cron_add` but omits the `chat_id` or `channel`, the system automatically injects the values from the current `mimi_msg_t`.

```c
static char *patch_tool_input_with_context(const llm_tool_call_t *call, const mimi_msg_t *msg)
{
    if (!call || !msg || strcmp(call->name, "cron_add") != 0) {
        return NULL;
    }
    // ... logic to inject msg->channel and msg->chat_id into JSON ...
}
```

**Sources:** [main/agent/agent_loop.c:91-137]()

## Tool-Specific Protocols

### Cron Tool Protocol (`cron_add`)

The `cron_add` tool accepts a JSON object to schedule tasks. It supports recurring (`every`) and one-shot (`at`) schedules.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Short name for the job |
| `schedule_type` | string | `'every'` or `'at'` |
| `interval_s` | integer | Seconds between runs (for `'every'`) |
| `at_epoch` | integer | Unix timestamp (for `'at'`) |
| `message` | string | The message injected into the agent when triggered |
| `channel` | string | Destination channel (e.g., `'telegram'`) |
| `chat_id` | string | Numeric ID for Telegram delivery |

**Sources:** [main/tools/tool_registry.c:136-154]()

### File Tool Protocol (`read_file`, `write_file`)

File tools strictly enforce path prefixes starting with `MIMI_SPIFFS_BASE` (usually `/spiffs/`).

- **read_file**: Requires `path`.
- **write_file**: Requires `path` and `content`.
- **edit_file**: Requires `path`, `old_string`, and `new_string` for find-and-replace.

**Sources:** [main/tools/tool_registry.c:86-123]()

## Tool Registration and Schema Discovery

The `tool_registry` maintains a list of up to 16 tools and generates a cached JSON array containing the names, descriptions, and input schemas to be sent to the LLM.

### Code-to-System Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (LLM Prompt)"
        P1["web_search: 'Search the web'"]
        P2["cron_add: 'Schedule a task'"]
        P3["gpio_write: 'Set a pin'"]
    end

    subgraph "Code Entity Space (tool_registry.c)"
        REG["s_tools[MAX_TOOLS]"]
        T1["mimi_tool_t ws"]
        T2["mimi_tool_t ca"]
        T3["mimi_tool_t gw"]
        
        T1_FN["tool_web_search_execute"]
        T2_FN["tool_cron_add_execute"]
        T3_FN["tool_gpio_write_execute"]
    end

    P1 -.-> T1
    P2 -.-> T2
    P3 -.-> T3

    T1 --> T1_FN
    T2 --> T2_FN
    T3 --> T3_FN
    
    REG --- T1
    REG --- T2
    REG --- T3
```

**Sources:** [main/tools/tool_registry.c:15-18](), [main/tools/tool_registry.c:55-213]()

## Memory Management

### Buffer Allocation

The Agent Loop allocates a large buffer (8KB) from PSRAM for tool outputs to handle verbose search results or file listings without overflowing the stack.

```c
#define TOOL_OUTPUT_SIZE  (8 * 1024)
char *tool_output = heap_caps_calloc(1, TOOL_OUTPUT_SIZE, MALLOC_CAP_SPIRAM);
```

**Sources:** [main/agent/agent_loop.c:19](), [main/agent/agent_loop.c:178]()

### Cleanup Responsibilities

- **Tools**: Must free any internal temporary buffers and `cJSON` objects created during execution.
- **Registry**: Does not own the input/output buffers; it only dispatches.
- **Agent Loop**: Responsible for freeing the `tool_output` buffer and the `llm_response_t` structure.

**Sources:** [main/agent/agent_loop.c:260-262]()

## Error Handling Conventions

Tools write human-readable error messages directly into the `output` buffer. This allows the LLM to understand why a tool failed and potentially retry with corrected parameters.

**Example Error Output:**
- `Error: invalid JSON input`
- `Error: missing required fields (name, schedule_type, message)`

**Sources:** [main/tools/tool_registry.c:69-152]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.png](assets/banner.png)
- [docs/tool-setup/README.md](docs/tool-setup/README.md)
- [main/agent/agent_loop.c](main/agent/agent_loop.c)
- [main/agent/context_builder.c](main/agent/context_builder.c)
- [main/bus/message_bus.c](main/bus/message_bus.c)
- [main/bus/message_bus.h](main/bus/message_bus.h)
- [main/cron/cron_service.h](main/cron/cron_service.h)
- [main/mimi.c](main/mimi.c)
- [main/mimi_config.h](main/mimi_config.h)
- [main/tools/tool_cron.h](main/tools/tool_cron.h)

</details>



This page defines codebase-specific terminology, architectural concepts, and jargon used within the MimiClaw project. It serves as a reference for onboarding engineers to understand how high-level AI concepts (like "Agents" or "Tools") are mapped to specific ESP-IDF implementations.

## Core Architectural Terms

### Message Bus
The central asynchronous communication hub of the system. It uses two FreeRTOS queues to decouple I/O channels (Telegram, WebSocket, Feishu) from the AI processing logic.

*   **Inbound Queue**: Carries `mimi_msg_t` structures from external channels to the `agent_loop_task`. [main/bus/message_bus.h:30-31]()
*   **Outbound Queue**: Carries response messages from the `agent_loop_task` to the `outbound_dispatch_task` for delivery to specific channels. [main/bus/message_bus.h:39-42]()

| Entity | Code Pointer |
| :--- | :--- |
| `mimi_msg_t` | [main/bus/message_bus.h:15-19]() |
| `message_bus_init` | [main/bus/message_bus.c:11-23]() |
| `outbound_dispatch_task` | [main/mimi.c:66-103]() |

### Agent Loop
The primary control logic running on **Core 1**. It implements a ReAct (Reasoning + Acting) pattern, repeatedly calling the LLM and executing tools until a final answer is generated.

*   **Iteration Limit**: Defined by `MIMI_AGENT_MAX_TOOL_ITER` (default 10) to prevent infinite loops. [main/mimi_config.h:78-78]()
*   **Context Building**: The process of assembling the system prompt from various flash files (`SOUL.md`, `USER.md`, `MEMORY.md`) and current turn metadata. [main/agent/context_builder.c:28-103]()

**Agent Data Flow**

Title: "Agent Reasoning and Tool Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message (Telegram/WS)"]
        BotResp["Assistant Text Response"]
    end

    subgraph "Code Entity Space (ESP32-S3)"
        MB_IN["message_bus_pop_inbound()"]
        CB["context_build_system_prompt()"]
        LLM["llm_proxy_chat()"]
        TR["tool_registry_execute()"]
        MB_OUT["message_bus_push_outbound()"]
    end

    UserMsg --> MB_IN
    MB_IN --> CB
    CB --> LLM
    LLM -- "llm_tool_call_t" --> TR
    TR -- "observation (tool_output)" --> LLM
    LLM -- "llm_response_t (text)" --> MB_OUT
    MB_OUT --> BotResp
```
Sources: [main/agent/agent_loop.c:171-260](), [main/agent/context_builder.c:28-103](), [main/bus/message_bus.h:7-13]()

---

## AI & Tooling Jargon

### Tool Registry
A management layer that maps string identifiers (e.g., `"web_search"`, `"cron_add"`) to C function implementations. It handles JSON parsing of tool arguments and returns string results to the LLM.

*   **Tool Execution**: Managed via `tool_registry_execute`. [main/agent/agent_loop.c:155-155]()
*   **Cron Tools**: Specialized tools for scheduling tasks (`tool_cron_add_execute`). [main/tools/tool_cron.h:10-10]()

### ReAct Pattern
A prompting technique where the LLM generates "Thoughts" and "Actions" (Tool Calls). MimiClaw intercepts these actions in `agent_loop_task`, runs local C code via `tool_registry`, and feeds the "Observation" back to the LLM. [main/agent/agent_loop.c:220-250]()

### Skill
A specialized Markdown file located in `/spiffs/skills/`. Skills provide detailed, domain-specific instructions that are too large to fit in the permanent system prompt. The Agent is made aware of available skills via a summary built by `skill_loader_build_summary`. [main/agent/context_builder.c:91-99]()

| Entity | Code Pointer |
| :--- | :--- |
| Skill Loader Init | [main/mimi.c:128-128]() |
| Skill Summary | [main/agent/context_builder.c:93-93]() |

---

## Storage & Memory Concepts

### NVS (Non-Volatile Storage)
A flash-based key-value store used for small configuration items like WiFi credentials, API keys, and model selections. NVS values override build-time defaults in `mimi_secrets.h`. [main/mimi_config.h:5-8]()

*   **Namespaces**: Categorized by service (e.g., `MIMI_NVS_WIFI`, `MIMI_NVS_LLM`). [main/mimi_config.h:135-141]()
*   **Keys**: Specific settings like `MIMI_NVS_KEY_API_KEY`. [main/mimi_config.h:149-149]()

### SPIFFS (SPI Flash File System)
The primary filesystem for large text data and persistent files. It stores the bot's personality, user profile, and long-term memory.

*   **Mount Point**: `/spiffs`. [main/mimi_config.h:103-103]()
*   **Structure**: Includes directories for `/config`, `/memory`, `/sessions`, and `/skills`. [main/mimi_config.h:104-106]()

**Storage Mapping**

Title: "Mapping Persistence Layers to Code Entities"
```mermaid
graph LR
    subgraph "Hardware Flash"
        NVS["NVS Partition"]
        SPIFFS["SPIFFS Partition"]
    end

    subgraph "Logic Entities"
        WiFiCfg["MIMI_NVS_WIFI"]
        APIKey["MIMI_NVS_KEY_API_KEY"]
        Soul["MIMI_SOUL_FILE"]
        Mem["MIMI_MEMORY_FILE"]
        Sess["MIMI_SPIFFS_SESSION_DIR"]
    end

    WiFiCfg -.-> NVS
    APIKey -.-> NVS
    Soul -.-> SPIFFS
    Mem -.-> SPIFFS
    Sess -.-> SPIFFS

    style NVS stroke-dasharray: 5 5
    style SPIFFS stroke-dasharray: 5 5
```
Sources: [main/mimi.c:32-63](), [main/mimi_config.h:102-156]()

---

## Network & Communication

### Captive Portal
An "Onboarding Mode" triggered when no WiFi credentials are found. The ESP32-S3 creates an Access Point (`MimiClaw-XXXX`) and serves a web page to collect credentials. [main/mimi_config.h:157-163]()

*   **Trigger**: `wifi_onboard_start(WIFI_ONBOARD_MODE_CAPTIVE)`. [main/mimi.c:162-162]()

### Heartbeat
A proactive service that checks a checklist file (`HEARTBEAT.md`) every 30 minutes. If tasks are unchecked, it can trigger an agent turn to remind the user. [main/mimi_config.h:117-118]()

---

## Abbreviations Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **IDF** | IoT Development Framework | The official development framework for ESP32 by Espressif. [README.md:48-49]() |
| **PSRAM** | Pseudo-Static RAM | External RAM (8MB) used for large buffers like `MIMI_CONTEXT_BUF_SIZE`. [main/mimi.c:118-118]() |
| **STA** | Station Mode | The mode where the ESP32 connects to an existing WiFi router. [main/mimi.c:144-153]() |
| **AP** | Access Point | The mode where the ESP32 acts as a router (used for onboarding). [main/mimi_config.h:158-158]() |
| **JSONL** | JSON Lines | The format used for session history files (one JSON object per line). [main/mimi_config.h:111-111]() |

Sources: [README.md:18-49](), [main/mimi.c:115-118](), [main/mimi_config.h:102-163]()