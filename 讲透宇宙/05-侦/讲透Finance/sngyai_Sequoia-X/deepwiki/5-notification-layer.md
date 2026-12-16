<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 5 Notification Layer · fetched 2026-11-12 -->

# Notification Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sequoia_x/notify/__init__.py](sequoia_x/notify/__init__.py)
- [sequoia_x/notify/feishu.py](sequoia_x/notify/feishu.py)

</details>



The Notification Layer, implemented in the `sequoia_x/notify/` package, is responsible for formatting strategy outputs into human-readable interactive cards and delivering them to Feishu (Lark) communication channels. It serves as the final stage of the Sequoia-X pipeline, bridging the gap between raw stock symbols and actionable investor alerts.

## Overview

The notification system is centered around the `FeishuNotifier` class [sequoia_x/notify/feishu.py:14-14](). It transforms lists of stock symbols into structured JSON payloads compatible with the Feishu Webhook API. The layer supports dynamic routing, allowing different strategies to broadcast their results to specific chat groups based on configuration.

### System Data Flow: From Symbols to Cards

The following diagram illustrates how the `FeishuNotifier` processes data and interacts with external services to build a notification.

**Notification Construction and Delivery Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User in Feishu Group"]
        Xueqiu["Xueqiu (Snowball) Website"]
    end

    subgraph "Code Entity Space"
        Strategy["Strategy.run() Output"]
        Notifier["FeishuNotifier.send()"]
        Builder["FeishuNotifier._build_card()"]
        Resolver["FeishuNotifier._get_stock_names()"]
        XQFormatter["FeishuNotifier._to_xueqiu_code()"]
        BaoStock["baostock.query_stock_basic()"]
    end

    Strategy -- "List[symbols]" --> Notifier
    Notifier --> Builder
    Builder --> Resolver
    Resolver -- "API Request" --> BaoStock
    BaoStock -- "Stock Names" --> Resolver
    Builder --> XQFormatter
    XQFormatter -- "SH/SZ/BJ Codes" --> Builder
    Builder -- "interactive card" --> Notifier
    Notifier -- "HTTP POST" --> User
    User -- "Click Markdown Link" --> Xueqiu
```
**Sources:** [sequoia_x/notify/feishu.py:14-141]()

---

## Core Components

### FeishuNotifier: Card Building and Delivery
The `FeishuNotifier` handles the lifecycle of a notification, including data enrichment and HTTP delivery. Key responsibilities include:
*   **Data Enrichment**: Using `_get_stock_names()` to resolve raw symbols (e.g., `600000`) into Chinese company names via the `baostock` library [sequoia_x/notify/feishu.py:41-53]().
*   **Card Formatting**: The `_build_card()` method constructs an "interactive" message type featuring a blue header, summary statistics (date and count), and a Markdown-formatted list of stocks [sequoia_x/notify/feishu.py:55-95]().
*   **External Linking**: Stock codes are converted to Snowball (Xueqiu) compatible formats (e.g., `SH600000`) using `_to_xueqiu_code()` to provide direct deep-linking for users [sequoia_x/notify/feishu.py:32-38]().

For a detailed breakdown of the card schema and error handling, see **[FeishuNotifier: Card Building and Delivery](#5.1)**.

### Webhook Routing Model
The notification layer does not use a single hardcoded endpoint. Instead, it utilizes a routing model that maps strategies to specific webhooks:
*   **Strategy Association**: Every strategy defines a `webhook_key`.
*   **Dynamic Lookup**: The `FeishuNotifier` calls `self.settings.get_webhook_url(webhook_key)` to retrieve the target URL [sequoia_x/notify/feishu.py:117-117]().
*   **Fallback Logic**: If no specific environment variable is found for a strategy, the system falls back to a global default `FEISHU_WEBHOOK_URL` [sequoia_x/notify/feishu.py:15-20]().

For details on configuring environment variables for routing, see **[Webhook Routing Model](#5.2)**.

---

## Code Entity Mapping

The following diagram maps the logical notification process to the specific class methods and external dependencies.

**Entity Mapping: Notification Logic**
```mermaid
classDiagram
    class FeishuNotifier {
        +send(symbols, strategy_name, webhook_key)
        -_build_card(symbols, strategy_name)
        -_get_stock_names(symbols)
        -_to_xueqiu_code(code)
    }

    class Settings {
        +get_webhook_url(webhook_key)
    }

    class External_API {
        <<Service>>
        baostock
        Feishu_Webhook
    }

    FeishuNotifier ..> Settings : "resolves URL"
    FeishuNotifier ..> External_API : "fetches names & posts JSON"
```
**Sources:** [sequoia_x/notify/feishu.py:14-141](), [sequoia_x/core/config.py:1-70]()

## Implementation Details

| Feature | Description | File Reference |
| :--- | :--- | :--- |
| **Response Validation** | Checks both HTTP 200 and Feishu internal `code == 0`. | [sequoia_x/notify/feishu.py:131-131]() |
| **Error Handling** | Catches `requests.RequestException` and logs errors without crashing the main process. | [sequoia_x/notify/feishu.py:139-140]() |
| **Message Type** | Uses `interactive` (Card) rather than `text` for better readability. | [sequoia_x/notify/feishu.py:68-68]() |
| **Market Support** | Logic for SH (Shanghai), SZ (Shenzhen), and BJ (Beijing) exchanges. | [sequoia_x/notify/feishu.py:32-38]() |

**Sources:** [sequoia_x/notify/feishu.py:1-141]()

---

