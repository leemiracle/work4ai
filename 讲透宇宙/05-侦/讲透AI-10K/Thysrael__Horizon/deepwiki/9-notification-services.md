<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 9 Notification Services · fetched 2026-11-19 -->

# Notification Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/markdown_utils.py](src/ai/markdown_utils.py)
- [src/services/email.py](src/services/email.py)
- [src/services/webhook.py](src/services/webhook.py)
- [src/services/webhook_cli.py](src/services/webhook_cli.py)
- [tests/test_email.py](tests/test_email.py)
- [tests/test_webhook.py](tests/test_webhook.py)

</details>



Horizon provides two primary channels for automated notification delivery: the **Webhook Notifier** and the **Email Service**. These services allow the system to push generated AI summaries directly to users' chat platforms or inboxes, ensuring that important updates are delivered immediately after the pipeline completes.

The `HorizonOrchestrator` coordinates these services at specific points in the execution lifecycle. It first checks for new email subscriptions via IMAP before fetching content [src/orchestrator.py:58-66](), and then triggers delivery to both webhooks and email subscribers after the final Markdown summaries are generated and saved [src/orchestrator.py:180-205]().

### Delivery Architecture

The following diagram illustrates how the `HorizonOrchestrator` interacts with the notification entities defined in the codebase.

**Notification Flow and Code Entities**
```mermaid
graph TD
    subgraph "Orchestrator Logic"
        ORCH["HorizonOrchestrator"]
        RUN["run()"]
    end

    subgraph "Notification Services"
        WN["WebhookNotifier"]
        EM["EmailManager"]
    end

    subgraph "Configuration & Storage"
        WC["WebhookConfig"]
        EC["EmailConfig"]
        SM["StorageManager"]
        SUB["subscribers.json"]
    end

    ORCH -->|instantiates| WN
    ORCH -->|instantiates| EM
    ORCH -->|calls| RUN
    
    RUN -->|1. check_subscriptions| EM
    EM -->|loads/saves| SM
    SM -->|persists| SUB
    
    RUN -->|2. send_daily_summary| EM
    RUN -->|3. notify| WN
    
    WN -.->|reads| WC
    EM -.->|reads| EC
```
Sources: [src/orchestrator.py:30-48](), [src/orchestrator.py:58-67](), [src/orchestrator.py:180-205](), [src/services/email.py:28-43](), [src/services/webhook.py:218-235]()

---

### Webhook Notifier
The `WebhookNotifier` is a flexible service designed to push summaries to various chat platforms (e.g., Feishu/Lark, DingTalk, Slack, Discord). It supports a sophisticated templating system and platform-specific rendering optimizations.

Key features include:
*   **Environment Variable Substitution**: Webhook URLs can be stored in environment variables using the `url_env` pattern to keep secrets out of `config.json` [src/services/webhook.py:228-233]().
*   **Placeholder Engine**: Supports a custom syntax `#{key?limit=N&split=DELIM}` for dynamic content insertion and truncation, ensuring messages fit within platform character limits [src/services/webhook.py:52-143]().
*   **Platform-Specific Layouts**: Automatically generates Card 2.0 collapsible panels for Feishu/Lark to handle long summaries gracefully [src/services/webhook.py:184-201]().
*   **Error Reporting**: Includes a `send_failure` method used by the orchestrator to notify administrators if the pipeline crashes [src/services/webhook.py:448-466]().
*   **CLI Testing**: A dedicated `webhook_cli.py` entry point allows for dry-runs and variable rendering previews without sending real network requests [src/services/webhook_cli.py:156-196]().

For details, see [Webhook Notifier](#9.1).

---

### Email Service
The `EmailManager` provides a complete loop for managing a mailing list and delivering summaries via SMTP. It also handles inbound subscription requests via IMAP.

Key features include:
*   **Subscription Management**: Polls a configured IMAP inbox for messages with specific subjects (e.g., `subscribe_keyword` or `unsubscribe_keyword`) and updates a local `subscribers.json` file [src/services/email.py:44-143]().
*   **Secure Delivery**: Sends multi-part (MIME) emails containing both plain text and HTML versions of the summary using `MIMEMultipart` [src/services/email.py:162-206]().
*   **Content Sanitization**: Uses `clean_app_summary_markdown` to strip internal HTML anchors and details tags that are incompatible with most email clients [src/services/email.py:167-168](), [src/ai/markdown_utils.py:96-103]().
*   **Safety**: Automatically escapes raw HTML to prevent injection and filters out "noreply" addresses to prevent mail loops [src/services/email.py:78-82](), [tests/test_email.py:125-141]().

For details, see [Email Service](#9.2).

---

### Integration in Orchestrator

The orchestrator ensures that notifications are sent for every language version generated. If multiple languages are configured in `config.ai.languages`, the `EmailManager` and `WebhookNotifier` are invoked for each one, allowing for localized delivery to different channels.

**Summary Delivery Logic**
| Stage | Action | Code Reference |
| :--- | :--- | :--- |
| **Pre-run** | Poll IMAP for new subscribers | [src/orchestrator.py:59-66]() |
| **Post-Summary** | Send email to all subscribers | [src/orchestrator.py:182-187]() |
| **Post-Summary** | Push to all configured webhooks | [src/orchestrator.py:189-191]() |
| **On Error** | Push failure alert to webhooks | [src/orchestrator.py:210-213]() |

**Data Flow from Summary to Delivery**
```mermaid
graph LR
    SUMM["DailySummarizer"] -->|Markdown| MD["summary_md"]
    MD -->|clean_app_summary_markdown| CLEAN["Sanitized Content"]
    CLEAN -->|SMTP| EMAIL["Email Subscribers"]
    CLEAN -->|_render| WEB["Webhook Payload"]
    WEB -->|HTTP POST| CHAT["Chat Platforms"]
```
Sources: [src/orchestrator.py:130-191](), [src/services/email.py:167-168](), [src/services/webhook.py:88-143](), [src/ai/markdown_utils.py:96-103]()

---

