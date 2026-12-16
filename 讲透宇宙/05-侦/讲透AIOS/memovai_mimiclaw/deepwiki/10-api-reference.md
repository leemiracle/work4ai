<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 10 API Reference · fetched 2026-11-16 -->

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

