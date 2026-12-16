<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 6 Storage and Memory · fetched 2026-11-16 -->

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

