<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 6 Notification System · fetched 2026-11-12 -->

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/notification.py](app/notification.py)
- [app/notifiers/gmail_client.py](app/notifiers/gmail_client.py)
- [app/notifiers/slack_client.py](app/notifiers/slack_client.py)
- [app/notifiers/telegram_client.py](app/notifiers/telegram_client.py)
- [app/notifiers/utils.py](app/notifiers/utils.py)
- [docs/config.md](docs/config.md)

</details>



## Purpose and Scope

The Notification System in CryptoSignal is responsible for alerting users when technical analysis indicators meet specific conditions. It processes analysis results, determines when alerts should be triggered, formats notification messages, and delivers them through various communication channels. This document covers the architecture, components, and configuration of the notification system.

For information about configuring specific notification channels, see [Notification Configuration](#2.3).

## System Architecture

The notification system is designed to process analysis results and deliver alerts through multiple communication channels when configured conditions are met.

```mermaid
graph TD
    A["Analysis Results"] --> B["Notifier"]
    B --> C["Alert Decision Logic"]
    C --> D["Message Templating"]
    D --> E["Notification Delivery"]
    
    E --> F1["Twilio SMS"]
    E --> F2["Slack"]
    E --> F3["Discord"]
    E --> F4["Gmail"]
    E --> F5["Telegram"]
    E --> F6["Webhook"]
    E --> F7["Console Output"]
    
    subgraph "Configuration"
        G["Notification Channels"]
        H["Message Templates"]
        I["Alert Thresholds"]
        J["Alert Frequency"]
    end
    
    G --> B
    H --> D
    I --> C
    J --> C
```

Sources: [app/notification.py:1-92](), [docs/config.md:83-146]()

## Notifier Class

The `Notifier` class serves as the central component of the notification system. It initializes all configured notification channels and orchestrates the notification process.

```mermaid
classDiagram
    class Notifier {
        +__init__(notifier_config)
        +notify_all(new_analysis)
        +notify_discord(new_analysis)
        +notify_slack(new_analysis)
        +notify_twilio(new_analysis)
        +notify_gmail(new_analysis)
        +notify_telegram(new_analysis)
        +notify_webhook(new_analysis)
        +notify_stdout(new_analysis)
        -_validate_required_config(notifier, notifier_config)
        -_indicator_message_templater(new_analysis, template)
    }
    
    Notifier --> TwilioNotifier
    Notifier --> SlackNotifier
    Notifier --> DiscordNotifier
    Notifier --> GmailNotifier
    Notifier --> TelegramNotifier
    Notifier --> WebhookNotifier
    Notifier --> StdoutNotifier
```

Sources: [app/notification.py:16-92]()

### Initialization

When the `Notifier` class is initialized, it:

1. Loads the notification configuration
2. Validates required configuration for each notifier
3. Initializes each configured notification client
4. Tracks the last analysis state for determining alert frequency

Sources: [app/notification.py:20-91]()

### Notification Workflow

The main notification workflow is handled by the `notify_all()` method which:

1. Receives analysis results from the analysis system
2. Calls individual notification methods for each configured channel
3. Each channel formats messages using templates
4. Sends notifications through the appropriate service

Sources: [app/notification.py:94-107]()

### Alert Decision Logic

The notification system determines whether to send alerts based on:

1. Whether the indicator is hot or cold (crossed the configured threshold)
2. Alert frequency configuration (once vs. always)
3. Whether alerts are enabled for that indicator

```mermaid
flowchart TD
    A["Analysis Result"] --> B{"Is Hot or Cold?"}
    B -->|"No"| C["No Alert"]
    B -->|"Yes"| D{"Alert Enabled?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Alert Frequency = 'once'?"}
    E -->|"No"| F["Send Alert"]
    E -->|"Yes"| G{"Status Changed?"}
    G -->|"No"| C
    G -->|"Yes"| F
```

Sources: [app/notification.py:308-335]()

## Notification Channels

The notification system supports multiple channels for delivering alerts:

| Channel | Description | Configuration Requirements |
|---------|-------------|----------------------------|
| Twilio | SMS notifications | API key, secret, sender number, receiver number |
| Slack | Messages to Slack channels | Webhook URL |
| Discord | Messages to Discord channels | Webhook URL, username |
| Gmail | Email notifications | Username, password, destination emails |
| Telegram | Messages to Telegram chats | Bot token, chat ID |
| Webhook | HTTP POST requests | URL endpoint, optional authentication |
| Stdout | Console output | Enable flag |

Sources: [app/notification.py:109-223](), [docs/config.md:86-300]()

### Channel Implementation

Each notification channel is implemented as a separate client class with a consistent interface:

```mermaid
classDiagram
    class NotifierUtils {
        +chunk_message(message, max_message_size)
    }
    
    class TwilioNotifier {
        +__init__(twilio_key, twilio_secret, twilio_sender_number, twilio_receiver_number)
        +notify(message)
    }
    
    class SlackNotifier {
        +__init__(slack_webhook)
        +notify(message)
    }
    
    class DiscordNotifier {
        +__init__(webhook, username, avatar)
        +notify(message)
    }
    
    class GmailNotifier {
        +__init__(username, password, destination_addresses)
        +notify(message)
    }
    
    class TelegramNotifier {
        +__init__(token, chat_id, parse_mode)
        +notify(message)
    }
    
    class WebhookNotifier {
        +__init__(url, username, password)
        +notify(message)
    }
    
    class StdoutNotifier {
        +notify(message)
    }
    
    NotifierUtils <|-- TwilioNotifier
    NotifierUtils <|-- SlackNotifier
    NotifierUtils <|-- DiscordNotifier
    NotifierUtils <|-- GmailNotifier
    NotifierUtils <|-- TelegramNotifier
    NotifierUtils <|-- WebhookNotifier
    NotifierUtils <|-- StdoutNotifier
```

Sources: [app/notifiers/gmail_client.py:1-53](), [app/notifiers/telegram_client.py:1-48](), [app/notifiers/slack_client.py:1-36](), [app/notifiers/utils.py:1-41]()

## Message Templating

The notification system uses Jinja2 templates to format notification messages. This allows for customized, context-rich notifications that include specific information about the analysis results.

### Template Variables

The following variables are available in notification templates:

| Variable | Description |
|----------|-------------|
| exchange | Name of the exchange (e.g., Bittrex, Binance) |
| market | Name of the market pair (e.g., BTC/USD) |
| base_currency | The base currency in the market pair |
| quote_currency | The quote currency in the market pair |
| indicator | Name of the technical indicator |
| indicator_number | Index of the configured indicator instance |
| status | Current indicator status (hot, cold, neutral) |
| last_status | Previous indicator status |
| values.&lt;signal&gt; | Stringified value from the selected signal line |
| analysis.result.&lt;signal&gt; | Raw value from the selected signal line |
| analysis.result.is_hot | Boolean value indicating if indicator is hot |
| analysis.result.is_cold | Boolean value indicating if indicator is cold |
| analysis.config.* | Various configuration values for the indicator |

Sources: [docs/config.md:302-325](), [app/notification.py:243-335]()

### Template Processing Flow

```mermaid
flowchart TD
    A["Analysis Results"] --> B["_indicator_message_templater()"]
    B --> C["Loop through exchanges"]
    C --> D["Loop through markets"]
    D --> E["Loop through indicator types"]
    E --> F["Loop through indicators"]
    F --> G["Loop through analysis instances"]
    
    G --> H{"Is hot or cold?"}
    H -->|"No"| C
    
    H -->|"Yes"| I{"Should alert?"}
    I -->|"No"| C
    
    I -->|"Yes"| J["Format message with template"]
    J --> K["Add to new_message"]
    
    K --> L["Return formatted message"]
```

Sources: [app/notification.py:243-339]()

## Configuration

The notification system is configured in the `config.yml` file under the `notifiers` section.

### Basic Configuration Structure

```yaml
notifiers:
  <notifier_name>:
    required:
      # Required configuration parameters
    optional:
      # Optional configuration parameters
```

Where `<notifier_name>` can be: twilio, slack, discord, gmail, telegram, webhook, or stdout.

Sources: [docs/config.md:83-300]()

### Alert Configuration

Alerts are configured at the indicator level with the following parameters:

| Parameter | Description |
|-----------|-------------|
| alert_enabled | Whether to enable alerts for this indicator |
| alert_frequency | "once" (only alert on status change) or "always" |
| hot | Threshold for hot condition |
| cold | Threshold for cold condition |

Sources: [docs/config.md:336-345]()

## Integration with Analysis System

The notification system integrates with the analysis system through the `notify_all()` method which receives analysis results in a nested dictionary structure.

```mermaid
sequenceDiagram
    participant BS as "Behaviour System"
    participant SA as "Strategy Analyzer"
    participant N as "Notifier"
    participant NC as "Notification Channels"
    
    BS->>SA: Process market data
    SA->>BS: Return analysis results
    BS->>N: notify_all(results)
    
    N->>N: Process results
    N->>N: Apply alert logic
    
    alt Alert Triggered
        N->>N: Format message with template
        N->>NC: Send notification
    end
```

Sources: [app/notification.py:94-107](), [app/notification.py:243-339]()

### Alert Conditions

The system checks for "hot" and "cold" conditions in the analysis results:

1. **Hot**: The indicator value has crossed above a specific threshold (bullish signal)
2. **Cold**: The indicator value has crossed below a specific threshold (bearish signal)

The notification system tracks the previous status of each indicator to support the "once" alert frequency, which only sends alerts when the status changes.

Sources: [app/notification.py:308-322]()

---

