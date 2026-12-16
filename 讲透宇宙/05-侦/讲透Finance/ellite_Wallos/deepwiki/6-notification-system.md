<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 6 Notification System · fetched 2026-11-12 -->

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/cronjobs/sendcancellationnotifications.php](endpoints/cronjobs/sendcancellationnotifications.php)
- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [endpoints/cronjobs/sendresetpasswordemails.php](endpoints/cronjobs/sendresetpasswordemails.php)
- [endpoints/cronjobs/sendverificationemails.php](endpoints/cronjobs/sendverificationemails.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



The Wallos Notification System provides multiple channels for users to receive automated alerts about upcoming subscription renewals and cancellation dates. This document details the architecture, configuration, and operation of the notification subsystem within Wallos.

For information about internationalization of notification content, see [Internationalization](#5).

## 1. System Overview

The notification system enables Wallos to alert users before subscription payments are due or when cancellation dates are approaching. It supports multiple notification channels and provides configurable timing options for alerts.

### 1.1 Supported Notification Channels

Wallos supports the following notification channels:

| Channel | Description |
|---------|-------------|
| Email | SMTP-based email notifications via `PHPMailer` |
| Discord | Notifications via Discord webhooks |
| Telegram | Notifications via Telegram bot API |
| Gotify | Notifications via self-hosted Gotify server |
| Pushover | Notifications via Pushover service |
| Ntfy | Notifications via self-hosted Ntfy server |
| Mattermost | Notifications via Mattermost webhooks |
| PushPlus | Notifications via PushPlus service |
| Serverchan | Notifications via Serverchan service |
| Custom Webhook | Customizable HTTP webhook integration with SSRF protection |

Sources: [endpoints/cronjobs/sendnotifications.php:92-101](), [endpoints/cronjobs/sendnotifications.php:119-186](), [endpoints/cronjobs/sendcancellationnotifications.php:27-33]()

### 1.2 System Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInterface["Settings Page UI"]
        Automation["Scheduled Alerts"]
    end

    subgraph "Code Entity Space"
        CronJob["endpoints/cronjobs/sendnotifications.php"]
        SettingsJS["scripts/notifications.js"]
        SaveEndpoint["endpoints/notifications/savenotificationsettings.php"]
        TestEndpoint["endpoints/notifications/testwebhooknotifications.php"]
        SSRFHelper["includes/ssrf_helper.php"]
    end

    UserInterface -- "saveNotifications()" --> SettingsJS
    SettingsJS -- "POST" --> SaveEndpoint
    Automation -- "CLI/HTTP Execution" --> CronJob
    CronJob -- "validate_webhook_url_for_ssrf()" --> SSRFHelper
    TestEndpoint -- "validate_webhook_url_for_ssrf()" --> SSRFHelper
```

Sources: [scripts/notifications.js:47-60](), [endpoints/cronjobs/sendnotifications.php:8-12](), [endpoints/notifications/testwebhooknotifications.php:157]()

## 2. Notification Triggers

The notification system operates based on two primary triggers:

### 2.1 Payment Due Notifications

Payment due notifications alert users about upcoming subscription payments. These are triggered when a subscription's next payment date is approaching, based on the configured notification period.

The system compares the current date with each subscription's next payment date and sends notifications when the difference matches the configured "days before" setting. It can also include a period summary if `period_summary_at_period_start` is enabled.

Sources: [endpoints/cronjobs/sendnotifications.php:104-116](), [endpoints/cronjobs/sendnotifications.php:33-54](), [endpoints/cronjobs/sendnotifications.php:56-82]()

### 2.2 Cancellation Notifications

Cancellation notifications alert users when a subscription reaches its cancellation date. This helps users remember to take action on subscriptions that are set to be canceled.

Sources: [endpoints/cronjobs/sendcancellationnotifications.php:1-15]()

## 3. Notification Channels

### 3.1 Email Notifications

Email notifications use SMTP to send alerts about upcoming subscription payments or cancellations. The system uses the `PHPMailer` library to handle email delivery. Configuration includes SMTP address, port, encryption, and authentication credentials.

For details, see [Email Notifications](#6.1).

Sources: [endpoints/cronjobs/sendnotifications.php:2-4](), [endpoints/cronjobs/sendnotifications.php:119-133](), [scripts/notifications.js:62-87]()

### 3.2 External Notification Services

Wallos supports a wide range of external services including Discord, Telegram, Gotify, Mattermost, and generic Webhooks. All webhook-based services are protected by an SSRF validation helper located in `includes/ssrf_helper.php`.

For details, see [External Notification Services](#6.2).

```mermaid
graph TD
    subgraph "External Services Integration"
        Webhook["webhook_notifications table"]
        Discord["discord_notifications table"]
        Mattermost["mattermost_notifications table"]
        Gotify["gotify_notifications table"]
    end

    subgraph "Security Layer"
        SSRF["includes/ssrf_helper.php"]
        Validation["validate_webhook_url_for_ssrf()"]
    end

    Webhook -- "URL Check" --> Validation
    Discord -- "URL Check" --> Validation
    Mattermost -- "URL Check" --> Validation
    Gotify -- "URL Check" --> Validation
    Validation -- "Helper" --> SSRF
```

Sources: [endpoints/cronjobs/sendnotifications.php:8](), [endpoints/notifications/testwebhooknotifications.php:157](), [endpoints/notifications/savewebhooknotifications.php:132]()

## 4. Configuration and Settings

### 4.1 System-Wide Settings

The notification system has system-wide settings that apply to all notification channels:

- **Days before notification**: The default number of days before a subscription payment to send notifications (stored in `notification_settings`).
- **Period Summary**: Option to send a summary at the start of the billing period.
- **Enabled notification channels**: Which notification channels are active for the specific user.

Sources: [scripts/notifications.js:47-60](), [endpoints/cronjobs/sendnotifications.php:104-116]()

### 4.2 Per-Subscription Settings

Individual subscriptions can override or trigger specific notification behaviors:

- **Notify**: Whether notifications are enabled for the specific subscription.
- **Next Payment Date**: Used to calculate when to trigger the `sendnotifications.php` cron job.

Sources: [endpoints/cronjobs/sendnotifications.php:26-29]()

## 5. Cron Jobs and Automation

The notification system relies on cron jobs to scan for upcoming payments and trigger notifications.

### 5.1 Notification Cron Jobs

- `sendnotifications.php`: Handles standard renewal alerts based on user settings.
- `sendcancellationnotifications.php`: Handles alerts for subscriptions nearing their end date.
- `sendverificationemails.php`: Sends email verification links for new accounts using admin SMTP settings.
- `sendresetpasswordemails.php`: Sends password reset links using admin SMTP settings.

Sources: [endpoints/cronjobs/sendnotifications.php:1-12](), [endpoints/cronjobs/sendcancellationnotifications.php:1-10](), [endpoints/cronjobs/sendverificationemails.php:48-84](), [endpoints/cronjobs/sendresetpasswordemails.php:41-78]()

## 6. Testing and Troubleshooting

### 6.1 Testing Configuration

Wallos provides specific endpoints for testing each notification service (e.g., `testemailnotifications.php`, `testwebhooknotifications.php`, `testtelegramnotifications.php`). These allow users to verify credentials and connectivity immediately after configuration.

Sources: [scripts/notifications.js:89-110](), [scripts/notifications.js:135-158](), [scripts/notifications.js:177-193]()

### 6.2 Notification Formatting

Notification messages are constructed dynamically:
- **Subscription Details**: Subscription name and price.
- **Price Formatting**: Price with currency symbol (formatted via `CurrencyFormatter::format`).
- **Timing Context**: Days until payment (formatted via `getDaysText` as "Today", "Tomorrow", or "In X days").

Sources: [endpoints/cronjobs/sendnotifications.php:33-54](), [endpoints/cronjobs/sendnotifications.php:56-82]()

---

