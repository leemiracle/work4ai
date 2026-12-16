<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 11 Glossary · fetched 2026-11-16 -->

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