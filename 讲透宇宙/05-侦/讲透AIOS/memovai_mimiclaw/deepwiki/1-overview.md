<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 1 Overview · fetched 2026-11-16 -->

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

