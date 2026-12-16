<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [includes/version.php](includes/version.php)
- [styles/styles.css](styles/styles.css)

</details>



This page provides a high-level overview of Wallos, an open-source, self-hosted web application designed for managing personal subscriptions. This document covers the system's architecture, core features, data flow, and technical stack.

For detailed installation instructions, see [Installation & Setup](#2).

## What is Wallos?

Wallos is a powerful, open-source personal subscription tracker [README.md:8](). It simplifies the process of tracking recurring expenses and helps users gain control over their financial life without relying on complicated spreadsheets [README.md:44](). It supports multi-currency tracking, category management, and automated notifications [README.md:48-59]().

```mermaid
graph TD
    subgraph "Wallos Ecosystem"
        User(["User"]) -- "Interacts with" --> UI["Web Interface"]
        UI -- "PHP / JS" --> AppLogic["Application Logic"]
        AppLogic -- "SQL" --> DB_FILE["/db/wallos.db"]
        
        subgraph "Core Subsystems"
            AppLogic --> SubMgmt["Subscription Management"]
            AppLogic --> AI_System["generaterecommendations.php"]
            AppLogic --> Notify_Engine["sendnotifications.php"]
            AppLogic --> Currency_Sync["updateexchange.php"]
        end
        
        Cron["crontab"] -- "Triggers" --> CronJobs["endpoints/cronjobs/"]
        AI_System -- "API Calls" --> LLM["ChatGPT / Gemini / Ollama"]
        Currency_Sync -- "Fixer API" --> FX["Exchange Rates"]
    end
```

Sources: [README.md:8-61](), [README.md:108-118]()

## Technical Architecture

Wallos is built with a PHP backend, an SQLite database, and a responsive frontend utilizing the Barlow font [styles/styles.css:6](). The application is designed to be lightweight and supports OIDC/OAuth for authentication [README.md:60]().

```mermaid
flowchart TD
    subgraph "Frontend Space"
        UI["Web Browser"]
        PWA["Service Worker / Manifest"]
        I18N_JS["scripts/i18n/"]
    end
    
    subgraph "Code Entity Space (Backend)"
        Entry["index.php / admin.php"]
        Endpoints["endpoints/"]
        CronJobs["endpoints/cronjobs/"]
        Migrate["endpoints/db/migrate.php"]
        OIDC["includes/oidc_settings.php"]
    end
    
    subgraph "Data Space"
        DB_FILE["/db/wallos.db"]
        Logos["/images/uploads/logos/"]
    end
    
    UI <--> Entry
    Entry --> Endpoints
    Entry --> OIDC
    CronJobs --> Endpoints
    Endpoints --> DB_FILE
    Migrate --> DB_FILE
    UI -.-> PWA
    Entry --> I18N_JS
```

Sources: [README.md:80-94](), [admin.php:1-40](), [includes/oidc_settings.php:3-21]()

## Key Components

### Core Subscription System
The central component handling recurring payment logic. It tracks next payment dates and manages billing cycles [README.md:48](). It features a dashboard with list and grid views, and a calendar for visualization [CHANGELOG.md:88-93]().

### Database & Migrations
Wallos uses SQLite for data storage. Database schema updates are handled automatically via a migration system located in `endpoints/db/migrate.php` [README.md:126-129]().

### AI Recommendations
Wallos integrates with AI providers (OpenAI, Gemini, or local Ollama) to provide financial recommendations based on subscription data [README.md:61](). This logic is triggered by `generaterecommendations.php` [README.md:116-117]().

### Notification System
The system supports a wide array of notification methods to alert users of upcoming payments [README.md:58]():
- Email (via PHPMailer)
- Discord, Telegram, Pushover, Gotify, Ntfy
- Mattermost, PushPlus, Serverchan, and generic Webhooks.

For details, see [Key Features](#1.1).

### Automated Maintenance (Cron Jobs)
Automated tasks ensure the system stays up-to-date. Key scripts include:

| Script | Purpose |
| :--- | :--- |
| `updatenextpayment.php` | Calculates the next due date for all subscriptions [README.md:108](). |
| `updateexchange.php` | Fetches latest rates via Fixer API [README.md:109](). |
| `sendnotifications.php` | Dispatches alerts for upcoming payments [README.md:111](). |
| `checkforupdates.php` | Checks GitHub for newer versions of Wallos [README.md:114](). |
| `generaterecommendations.php` | Processes data for AI insights [README.md:116](). |

Sources: [README.md:108-118]()

## Deployment Options

Wallos is primarily distributed as a Docker image but supports baremetal installation.

- **Docker:** Uses a `docker-compose.yaml` for easy orchestration [docker-compose.yaml:1-32](). It supports configuration via environment variables for OIDC and SSRF protection [docker-compose.yaml:9-27]().
- **Baremetal:** Requires a web server (Nginx/Apache) and PHP 8.3 with specific modules like `sqlite3`, `gd`, `intl`, and `mbstring` [README.md:82-92]().

For details, see [Installation & Setup](#2).

## Current Version
The current version of the codebase is **v5.4.2** [includes/version.php:2](). Recent updates include a complete UI overhaul and enhanced logo management [CHANGELOG.md:84, 50]().

## Contributing & Security
Wallos is an open-source project. Contributions are welcomed via GitHub [README.md:36](). The project includes OIDC support with security features like SSRF allowlists for webhooks and discovery [admin.php:21-22](), [includes/oidc_settings.php:92-123]().

For details, see [Contributing & Security](#1.2).

Sources: [CHANGELOG.md:1-25](), [includes/version.php:1-3](), [admin.php:1-40]()

---

