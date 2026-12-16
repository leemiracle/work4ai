<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 5 Notification System · fetched 2026-11-13 -->

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/ai/filter.py](trendradar/ai/filter.py)
- [trendradar/ai/translator.py](trendradar/ai/translator.py)
- [trendradar/crawler/rss/fetcher.py](trendradar/crawler/rss/fetcher.py)
- [trendradar/notification/__init__.py](trendradar/notification/__init__.py)
- [trendradar/notification/dispatcher.py](trendradar/notification/dispatcher.py)

</details>



The Notification System is responsible for delivering processed news reports to various communication platforms and services. It handles content formatting, batch splitting, size limits enforcement, multi-account support, and delivery reliability across 9+ notification channels (`NotificationDispatcher`) [trendradar/notification/dispatcher.py:43-49]().

**Scope**: This page covers the overall notification architecture, supported channels, core sending functions, and integration points. For specific topics, see:
- Configuration details for all channels: [Multi-Channel Configuration](#5.1)
- Display regions and content ordering: [Display Regions and Content Control](#5.2)
- Message formatting and splitting: [Message Formatting and Batching](#5.3)

---

## Supported Notification Channels

TrendRadar supports multiple notification channels, each with platform-specific formatting and size constraints managed by `NotificationDispatcher` [trendradar/notification/dispatcher.py:43-49]().

| Channel | Type | Format | Max Size | Multi-Account Support |
|---------|------|--------|----------|-----------------------|
| **Feishu (飞书/Lark)** | Instant Messaging | Text/Interactive | 29KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **DingTalk (钉钉)** | Instant Messaging | Markdown | 20KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **WeWork (企业微信)** | Instant Messaging | Markdown/Text | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Telegram** | Instant Messaging | HTML | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Email** | Email | HTML File | N/A | Yes (multiple recipients) |
| **ntfy** | Mobile Push | Markdown | 3.8KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Bark** | Mobile Push (iOS) | Markdown | 3.6KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Slack** | Collaboration | mrkdwn | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Generic Webhook** | Custom | JSON | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |

Sources: [trendradar/notification/dispatcher.py:1-11](), [trendradar/notification/__init__.py:37-47]()

---

## Architecture Overview

Title: Notification Dispatch and Routing Architecture

```mermaid
graph TB
    subgraph "ReportSources"
        ReportData["report_data<br/>(stats, new_titles)"]
        RSSData["rss_items / rss_new_items"]
        StandaloneData["standalone_data"]
    end
    
    subgraph "NotificationOrchestrator"
        Dispatcher["NotificationDispatcher<br/>dispatcher.py"]
        Translator["AITranslator<br/>translator.py"]
        AccountRouter["parse_multi_account_config<br/>config.py"]
    end
    
    subgraph "ContentProcessing"
        Splitter["split_content_into_batches<br/>splitter.py"]
        BatchBuilder["add_batch_headers<br/>batch.py"]
    end
    
    subgraph "ChannelSenders"
        Feishu["send_to_feishu<br/>senders.py"]
        DingTalk["send_to_dingtalk<br/>senders.py"]
        WeWork["send_to_wework<br/>senders.py"]
        Telegram["send_to_telegram<br/>senders.py"]
        Email["send_to_email<br/>senders.py"]
        Ntfy["send_to_ntfy<br/>senders.py"]
        Bark["send_to_bark<br/>senders.py"]
        Slack["send_to_slack<br/>senders.py"]
        Generic["send_to_generic_webhook<br/>senders.py"]
    end
    
    ReportData --> Dispatcher
    RSSData --> Dispatcher
    StandaloneData --> Dispatcher
    
    Dispatcher --> Translator
    Translator --> AccountRouter
    AccountRouter --> Splitter
    
    Splitter --> BatchBuilder
    
    BatchBuilder --> Feishu
    BatchBuilder --> DingTalk
    BatchBuilder --> WeWork
    BatchBuilder --> Telegram
    BatchBuilder --> Email
    BatchBuilder --> Ntfy
    BatchBuilder --> Bark
    BatchBuilder --> Slack
    BatchBuilder --> Generic
```

Sources: [trendradar/notification/dispatcher.py:43-188](), [trendradar/notification/__init__.py:37-47]()

---

## Core Code Components

### Notification Dispatcher

The `NotificationDispatcher` class serves as the central hub for all outgoing messages. It manages multi-account parsing, optional AI translation, and routes data to specific sender functions [trendradar/notification/dispatcher.py:43-71]().

Key methods include:
- `translate_content`: Uses `AITranslator` to translate titles across all display regions (Hotlist, RSS, Standalone) before pushing [trendradar/notification/dispatcher.py:73-97]().
- `dispatch_all`: Iterates through enabled channels, handles multi-account splitting via `parse_multi_account_config`, and invokes sender functions [trendradar/notification/dispatcher.py:18-23]().

### Sender Functions

Each notification channel is implemented as a dedicated sender function in `trendradar/notification/senders.py`. All sender functions share a pattern that integrates content batching and size checking.

- `send_to_feishu`: Supports Card 2.0 and standard Text [trendradar/notification/__init__.py:38]()
- `send_to_dingtalk`: Markdown format with title keyword support [trendradar/notification/__init__.py:39]()
- `send_to_wework`: Markdown/Text modes, observing size limits [trendradar/notification/__init__.py:40]()
- `send_to_telegram`: HTML format with bot token/chat ID [trendradar/notification/__init__.py:41]()
- `send_to_email`: SMTP auto-config via `SMTP_CONFIGS` [trendradar/notification/__init__.py:46-47]()
- `send_to_ntfy`: Markdown, batching with reverse order for mobile [trendradar/notification/__init__.py:43]()
- `send_to_bark`: Markdown, batching with reverse order for iOS [trendradar/notification/__init__.py:44]()
- `send_to_slack`: `mrkdwn` format conversion [trendradar/notification/__init__.py:45]()
- `send_to_generic_webhook`: Custom JSON template support [trendradar/notification/dispatcher.py:34]()

Sources: [trendradar/notification/dispatcher.py:25-35](), [trendradar/notification/__init__.py:19-48]()

---

## Multi-Account and Credential Parsing

Title: Multi-Account Credential Resolution Pipeline

```mermaid
graph LR
    subgraph "ConfigurationSpace"
        Config["config.yaml"] --> Parse["parse_multi_account_config<br/>config.py"]
        Parse --> Validate["validate_paired_configs<br/>config.py"]
        Validate --> Limit["limit_accounts<br/>config.py"]
    end
    
    subgraph "ExecutionSpace"
        Limit --> Loop["NotificationDispatcher.dispatch_all<br/>dispatcher.py"]
        Loop --> S1["Account 1 Sender"]
        Loop --> S2["Account 2 Sender"]
        Loop --> S3["Account 3 Sender"]
    end
```

**Constraints**:
- **Maximum Accounts**: Controlled by `MAX_ACCOUNTS_PER_CHANNEL` (default: 3) [trendradar/notification/dispatcher.py:70]().
- **Paired Parameters**: For channels like Telegram, the number of `bot_token` entries must match the number of `chat_id` entries [trendradar/core/config.py]() (validated via `validate_paired_configs`) [trendradar/notification/dispatcher.py:22]().

Sources: [trendradar/notification/dispatcher.py:18-71](), [trendradar/core/config.py]()

---

## AI Translation Integration

The notification system can translate news titles before delivery using `AITranslator` [trendradar/ai/translator.py:37-50]().

1. **Scope Selection**: Translation can be toggled for `HOTLIST`, `RSS`, and `STANDALONE` regions [trendradar/notification/dispatcher.py:118-156]().
2. **Batch Processing**: Titles are collected and sent to the AI in batches (default size 100) to optimize API usage and speed [trendradar/notification/dispatcher.py:164-188]().
3. **Template-Based**: Uses prompt templates to instruct the AI on the target language and formatting [trendradar/ai/translator.py:60-63]().

Sources: [trendradar/notification/dispatcher.py:73-188](), [trendradar/ai/translator.py:37-63]()

---

## Content Delivery Details

### Message Batching and Splitting
Because platforms have strict size limits (e.g., 4KB for Telegram/Slack), the system uses `split_content_into_batches` to break large reports into multiple messages [trendradar/notification/__init__.py:33-35]().
- **Headers**: `add_batch_headers` adds sequence indicators (e.g., `(1/3)`) to messages [trendradar/notification/__init__.py:27]().
- **Intervals**: Batch intervals prevent triggering platform rate limits during multi-message bursts [trendradar/notification/dispatcher.py:180-181]().

### Mobile Push Optimization
For mobile-centric channels like **Bark** and **ntfy**, the dispatcher reverses the batch order. This ensures that when a user opens their notification center, the first batch (containing the summary and top news) appears prominently at the top.

### Email Delivery
The email sender uses a dictionary of `SMTP_CONFIGS` to automatically configure server settings for common providers like Gmail, QQ, and Outlook based on the sender's address [trendradar/notification/__init__.py:46-47]().

Sources: [trendradar/notification/__init__.py:19-47](), [trendradar/notification/dispatcher.py:179-181]()

---

## Related Sub-Pages

For deep technical details on specific notification components, refer to:
- [Multi-Channel Configuration](#5.1) — Detailed setup for all 9+ channels.
- [Display Regions and Content Control](#5.2) — Managing what content appears in which order.
- [Message Formatting and Batching](#5.3) — Technical implementation of splitting and formatting.

---

