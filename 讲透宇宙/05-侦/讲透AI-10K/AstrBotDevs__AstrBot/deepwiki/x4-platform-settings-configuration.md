<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · extra page Platform Settings Configuration · fetched 2026-11-19 -->

# Platform Settings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/assets/mdi-subset/materialdesignicons-subset.css](dashboard/src/assets/mdi-subset/materialdesignicons-subset.css)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2)
- [dashboard/src/i18n/locales/en-US/features/config-metadata.json](dashboard/src/i18n/locales/en-US/features/config-metadata.json)
- [dashboard/src/i18n/locales/ru-RU/features/config-metadata.json](dashboard/src/i18n/locales/ru-RU/features/config-metadata.json)
- [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json](dashboard/src/i18n/locales/zh-CN/features/config-metadata.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



The **platform_settings** configuration domain governs platform-agnostic settings applied to all platform adapters within AstrBot. These settings control the global behavior concerning message filtering, reply formatting, rate limiting, whitelist handling, and platform connection modes. This page details the implementation, data flow, key entities involved, and unified webhook support that enables multiple platform adapters to share webhook endpoints.

This section corresponds to the `platform_settings` domain inside the default configuration (`DEFAULT_CONFIG`) and closely ties into platform adapter runtime behavior and platform manager orchestration.

---

## Configuration Structure Overview

The `platform_settings` dictionary is declared in the default configuration at `astrbot/core/config/default.py` [astrbot/core/config/default.py:65-108](). It defines diverse global behavioral switches and nested groups that influence core message-processing logic across all platform adapters.

Key groups within `platform_settings` include:

| Group | Purpose | Key Settings |
|---|---|---|
| Rate Limiting | Defines message throughput constraints | `rate_limit.time`, `rate_limit.count`, `rate_limit.strategy` |
| Whitelisting | Control message acceptance by session IDs | `enable_id_white_list`, `id_whitelist`, `wl_ignore_admin_on_group`, `wl_ignore_admin_on_friend` |
| Reply Behavior | Adjusts reply prefix, mention and quoting | `reply_prefix`, `reply_with_mention`, `reply_with_quote` |
| Segmented Reply | Controls splitting of long bot responses | `segmented_reply.enable`, `segmented_reply.only_llm_result`, etc. |
| Path Mapping | Maps media file paths | `path_mapping` |
| Special Flags | Miscellaneous control options | `empty_mention_waiting`, `ignore_bot_self_message`, `ignore_at_all`, etc. |

This global configuration acts as the root policy layer before platform-specific adaptations are applied.

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Configuration Flow Through System

Configuration values in `platform_settings` are loaded and merged by the central configuration management class `AstrBotConfig`. This unified configuration object is referenced by core platform management (`PlatformManager`) and multiple pipeline stages during runtime to enforce platform-wide policies such as whitelist filtering and wake prefix enforcement.

The data flow from user-set JSON config → default config merging → platform runtime usage is bridged mainly by `PlatformManager` and pipeline stages responsible for filtering and waking.

```mermaid
graph TB
    subgraph "Configuration Space"
        A["cmd_config.json"]
        B["DEFAULT_CONFIG"]
    end
    
    subgraph "Core Entity Space"
        C["AstrBotConfig"]
        D["PlatformManager"]
        E["WhitelistCheckStage"]
        F["WakingCheckStage"]
    end

    A --> C
    B --> C
    C --> D
    D -->|"self.settings"| G["Platform_Instances"]
    C -->|"enable_id_white_list"| E
    C -->|"friend_message_needs_wake_prefix"| F
```
**Title: Platform Settings Data Flow**

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Rate Limiting Configuration

To mitigate abuse or overload, AstrBot implements rate limiting configurable globally via the `rate_limit` group inside `platform_settings` [astrbot/core/config/default.py:69-73](). This controls how many messages are allowed within a fixed time window and what strategy to apply when limits are exceeded.

### Rate Limiting Schema

```json
{
  "rate_limit": {
    "time": 60,
    "count": 30,
    "strategy": "stall"
  }
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| time | int | 60 | Time window in seconds |
| count | int | 30 | Max number of messages in the window |
| strategy | string | "stall" | Behavior: `"stall"` (queue) or `"discard"` (drop) |

- **Stall** strategy queues incoming messages for later processing when the rate limit is exceeded.
- **Discard** strategy drops messages over the limit.

These parameters ultimately influence the rate limiting stage in the message processing pipeline to throttle message flow.

Sources:
[astrbot/core/config/default.py:69-73]()

---

## Whitelisting System

The whitelist filters incoming messages by session ID patterns, enabling granular control over which conversations the bot responds to. This is crucial for environment isolation and operational security.

### Whitelist Configuration

| Field | Type | Default | Description |
|---|---|---|---|
| `enable_id_white_list` | bool | true | Master switch for enabling whitelist filtering |
| `id_whitelist` | list[str] | [] | List of allowed session ID patterns |
| `id_whitelist_log` | bool | true | Logs rejected messages for monitoring |
| `wl_ignore_admin_on_group` | bool | true | Admin user messages in groups bypass whitelist |
| `wl_ignore_admin_on_friend` | bool | true | Admin user messages in direct messages bypass whitelist |

These configs affect `WhitelistCheckStage` and other pipeline parts that evaluate if an event's session id matches whitelist patterns, enabling or denying further processing.

Sources:
[astrbot/core/config/default.py:76-81]()

---

## Reply Behavior and Segmentation

AstrBot supports modifying reply formatting globally with options for auto prefixing, selective quoting, mentioning users, and segmentation of responses to avoid exceeding platform limits.

### Reply Configuration Example

```json
{
  "reply_prefix": "",
  "reply_with_mention": false,
  "reply_with_quote": false,
  "segmented_reply": {
    "enable": false,
    "only_llm_result": true,
    "interval_method": "random",
    "interval": "1.5,3.5",
    "split_mode": "regex",
    "regex": ".*?[。？！~…]+|.+$"
  }
}
```

- **reply_prefix**: Text pre-pended to all bot replies [astrbot/core/config/default.py:74]().
- **reply_with_mention**: If true, bot replies @ mention sender [astrbot/core/config/default.py:81]().
- **reply_with_quote**: If true, quotes the original message in reply [astrbot/core/config/default.py:82]().
- **segmented_reply** group: Enables splitting long replies into smaller chunks, with interval timing and splitting modes [astrbot/core/config/default.py:84-101]():

  - `split_mode`: text splitting mode (`regex` or `words`) [astrbot/core/config/default.py:90]().
  - `regex`: pattern to split by sentences or paragraphs [astrbot/core/config/default.py:91]().
  - `interval_method`, `interval`: Delay strategy between segments [astrbot/core/config/default.py:87-88]().

### Platform-Specific Constraints - Telegram Example

Telegram enforces a hard limit of 4096 characters per message. The `TelegramPlatformEvent` class enforces this via the internal `_split_message` method that splits text according to predefined patterns like paragraphs and sentences for natural breaks. It then sends these chunks sequentially ensuring compliance with Telegram limits.

```mermaid
classDiagram
    class TelegramPlatformEvent {
      +MAX_MESSAGE_LENGTH: int = 4096
      +SPLIT_PATTERNS: dict
      +_split_message(text: str) -> list[str]
      +_send_text_chunks(client, text: str, payload) -> None
    }
```
**Title: Telegram Platform Event Segmentation**

Sources:
[astrbot/core/config/default.py:74-101]()

---

## Unified Webhook Configuration

AstrBot provides a unified webhook system for a subset of supported platforms, allowing multiple platform instances to share a single webhook endpoint managed centrally by the dashboard. This abstraction simplifies deployment and scaling by consolidating webhook handlers.

### Supported Unified Webhook Platforms

The platforms supporting unified webhook mode are enumerated in the constant `WEBHOOK_SUPPORTED_PLATFORMS` [astrbot/core/config/default.py:54-60]():

```python
WEBHOOK_SUPPORTED_PLATFORMS = [
    "qq_official_webhook",
    "weixin_official_account",
    "wecom",
    "wecom_ai_bot",
    "slack",
    "lark",
    "line",
]
```

These platforms can enable unified webhook mode via config flags and provide a webhook UUID to denote the shared webhook endpoint. For example, `QQOfficialWebhookPlatformAdapter` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-98]() checks for `unified_webhook_mode` in its configuration [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109](). The `QQOfficialWebhook` class handles the webhook callback logic, including signature verification [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:165-170]().

### Unified Webhook Flow

```mermaid
graph TD
    TP["ThirdPartyPlatform"] -->|"HTTP POST/GET /webhooks/platforms/{webhook_uuid}"| FAPI["astrbot/dashboard/api/platform.py"]
    FAPI -->|"handle_webhook_callback"| PS["PlatformService"]
    PS -->|"dispatch"| PA["QQOfficialWebhookPlatformAdapter"]
    PA -->|"verify"| PA_VERIFY["QQOfficialWebhook._verify_qq_webhook_signature"]
    PA_VERIFY -->|"valid"| PA_PROCESS["QQOfficialWebhook._commit"]
    PA_PROCESS -->|"create_event"| ABM["AstrBotMessage"]
    ABM -->|"commit_event"| EQ["event_queue"]
    EQ -->|"consumed"| EB["EventBus"]
```
**Title: Unified Webhook Data Flow**

Sources:
[astrbot/core/config/default.py:54-60]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-98]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:94]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:165-170]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:199-201]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:188-198]()
[astrbot/dashboard/api/platform.py:96-98]()

---

## Platform-Specific Connection Settings: Personal WeChat (weixin_oc)

The Personal WeChat adapter uses QR code scan login and polling for message retrieval. Its connection parameters are customizable through `PERSONAL_WECHAT_CONFIG_METADATA` in the configuration [astrbot/core/config/default.py:14-52]().

### Key Connection Settings

| Setting | Type | Description |
|---|---|---|
| `weixin_oc_base_url` | string | Base API URL, default `https://ilinkai.weixin.qq.com` |
| `weixin_oc_bot_type` | string | Bot `bot_type` scan parameter, default `"3"` |
| `weixin_oc_qr_poll_interval` | int | QR code status polling interval in seconds |
| `weixin_oc_long_poll_timeout_ms` | int | Long polling timeout for `getUpdates` endpoint (milliseconds) |
| `weixin_oc_api_timeout_ms` | int | HTTP request timeout in milliseconds |
| `weixin_oc_token` | string | Authentication token written automatically post-login, can be manually filled |

These settings govern how the adapter polls and maintains the Personal WeChat session state.

Sources:
[astrbot/core/config/default.py:14-52]()

---

## Platform Manager and Configuration Integration

`PlatformManager` is the core platform orchestration class that loads platform adapter instances based on configuration and applies global `platform_settings`. It initializes adapters asynchronously and manages their lifecycle tasks.

- The manager accesses `platform_settings` for shared behavior flags like `unique_session`.
- The manager calls `ensure_platform_webhook_config()` to set up unified webhook config if enabled.
- During platform loading, it validates and sanitizes platform IDs and dynamically imports platform adapter classes based on config.

```mermaid
graph LR
  subgraph "Configuration"
    PC["platform_settings dict"]
  end

  subgraph "Core Systems"
    PM["PlatformManager"]
  end

  subgraph "Platform Runtime"
    PA["QQOfficialWebhookPlatformAdapter"]
    EQ["event_queue"]
  end

  PC --> PM
  PM -->|"Initializes with platform_settings"| PA
  PA -->|"Commits events to"| EQ
```
**Title: Platform Manager and Configuration Integration**

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Configuration to Code Entity Mapping

To bridge from natural language configuration concepts to specific code entities, the following associations are critical:

```mermaid
graph LR
    subgraph "Code Entities"
        DC["DEFAULT_CONFIG astrbot/core/config/default.py"]
        PW["PERSONAL_WECHAT_CONFIG_METADATA astrbot/core/config/default.py"]
        QOWA["QQOfficialWebhookPlatformAdapter qo_webhook_adapter.py"]
        QOW["QQOfficialWebhook qo_webhook_server.py"]
    end
    
    subgraph "Settings Keys"
        PS["platform_settings"]
        WHP["WEBHOOK_SUPPORTED_PLATFORMS"]
        WEIXIN_OC_SETTINGS["weixin_oc_* settings"]
        UNIFIED_WEBHOOK_MODE["unified_webhook_mode"]
    end

    DC --> PS
    DC --> WHP
    DC --> PW
    PS --> UNIFIED_WEBHOOK_MODE
    PW --> WEIXIN_OC_SETTINGS
    QOWA -->|"Uses"| UNIFIED_WEBHOOK_MODE
    QOWA -->|"Initializes"| QOW
    QOW -->|"Handles"| WEIXIN_OC_SETTINGS
```
**Title: Platform Settings Code Entity Mapping**

Sources:
[astrbot/core/config/default.py:14-60]()
[astrbot/core/config/default.py:65-108]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-110]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:74-82]()

---

## Special Message Handling Flags

Several miscellaneous flags in `platform_settings` control corner cases in message handling:

| Field | Type | Default | Description |
|---|---|---|---|
| `unique_session` | bool | false | Each platform connection maintains separate contexts [astrbot/core/config/default.py:68]() |
| `empty_mention_waiting` | bool | true | Whether to hold messages that contain only a mention [astrbot/core/config/default.py:103]() |
| `empty_mention_waiting_need_reply` | bool | true | Whether to reply to trigger the bot when holding [astrbot/core/config/default.py:104]() |
| `friend_message_needs_wake_prefix` | bool | false | Direct friend messages require wake prefix [astrbot/core/config/default.py:105]() |
| `ignore_bot_self_message` | bool | false | Ignore messages sent by the bot's own account [astrbot/core/config/default.py:106]() |
| `ignore_at_all` | bool | false | Ignore @all or @everyone mentions [astrbot/core/config/default.py:107]() |

These settings refine how the bot reacts in nuanced conversation scenarios.

Sources:
[astrbot/core/config/default.py:68]()
[astrbot/core/config/default.py:103-107]()

---

# Summary

The **Platform Settings Configuration** domain defines global, platform-agnostic settings that govern message filtering, rate limiting, reply formatting, and platform connection strategies across all platform adapters in AstrBot.

Key configuration elements are maintained in `DEFAULT_CONFIG` [astrbot/core/config/default.py:65-108]() and accessed by platform management and pipeline processing stages during runtime. Unified webhook support simplifies deployments by enabling central webhook routing for supported platforms like WeCom and QQ official webhook [astrbot/core/config/default.py:54-60]().

Platform-specific connection parameters like those for Personal WeChat (`weixin_oc`) are also integrated into this configuration layer [astrbot/core/config/default.py:14-52](), providing a unified declarative approach to managing multi-platform behavior.

Sources:
- [astrbot/core/config/default.py:14-60]()
- [astrbot/core/config/default.py:65-108]()
- [astrbot/core/config/default.py:68]()
- [astrbot/core/config/default.py:103-107]()
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-110]()
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:74-82]()
- [astrbot/dashboard/api/platform.py:96-98]()

---

