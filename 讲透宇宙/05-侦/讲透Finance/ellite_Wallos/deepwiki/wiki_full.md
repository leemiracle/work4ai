# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [index.php](index.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [stats.php](stats.php)

</details>



This page outlines the core features of Wallos, a self-hosted subscription management system. It covers the main capabilities that enable users to track, manage, and analyze recurring subscriptions, including advanced AI integration and multi-currency logic.

## Core Subscription Management

Wallos provides comprehensive subscription tracking, allowing users to manage recurring payments in one place.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User adds/views subscription"]
    end

    subgraph "Code Entity Space (PHP/JS)"
        Index["index.php"]
        GetSub["endpoints/subscriptions/get.php"]
        ListSubHelper["includes/list_subscriptions.php"]
        DB["SQLite: wallos.db"]
    end

    UserAction --> Index
    Index --> ListSubHelper
    Index --> GetSub
    GetSub --> DB
    ListSubHelper -- "getBillingCycle()" --> DB
    ListSubHelper -- "getSubscriptionProgress()" --> DB
```

Sources: [index.php:75-103](), [endpoints/subscriptions/get.php:39-173](), [includes/list_subscriptions.php:5-62]()

### Key Subscription Features

1.  **Flexible Billing Cycles**: Support for Daily (1), Weekly (2), Monthly (3), Yearly (4), and One-time (5) cycles with customizable frequency values. [includes/list_subscriptions.php:5-19]()
2.  **Auto-renewal and Manual Tracking**: Distinguish between subscriptions that renew automatically and those requiring manual action. Overdue manual renewals are highlighted on the dashboard. [index.php:85-92](), [endpoints/subscriptions/get.php:195-195]()
3.  **Subscription Progress Visualization**: A calculation engine determines the percentage of the current billing cycle elapsed, even for stale payment dates. [includes/list_subscriptions.php:21-62]()
4.  **Logo Management**: Automatic search for logos via external APIs or manual upload. The system generates themed (dark/light) variants of logos to match the UI. [CHANGELOG.md:23-23](), [CHANGELOG.md:50-50](), [index.php:164-164]()

Sources: [includes/list_subscriptions.php:5-62](), [index.php:85-103](), [endpoints/subscriptions/get.php:175-210]()

## AI Recommendations

Wallos integrates with AI providers to analyze spending and suggest cost-saving measures.

*   **Supported Providers**: ChatGPT, Gemini, and Local Ollama instances. [README.md:61-61]()
*   **Data Analysis**: The system analyzes subscription data to generate recommendations which are stored in the `ai_recommendations` table. [index.php:97-103]()
*   **Interactive UI**: Recommendations are displayed on the dashboard with expand/collapse functionality and the ability to delete specific suggestions. [scripts/dashboard.js:11-48]()
*   **Automated Generation**: Weekly and monthly generation tasks are handled via cron jobs. [README.md:116-117]()

Sources: [index.php:97-103](), [scripts/dashboard.js:1-50](), [README.md:116-117]()

## Financial and Statistics Features

Wallos provides tools to visualize spending habits through various metrics and charts.

*   **Multi-Currency support**: Integrates with the Fixer API for live exchange rates, allowing a unified view of costs in a "Main Currency". [README.md:50-51](), [stats.php:7-15]()
*   **Cost Normalization**: The `getPricePerMonth` function calculates the monthly cost impact of any subscription regardless of its actual cycle (e.g., converting yearly to monthly). [includes/list_subscriptions.php:64-82]()
*   **Advanced Statistics**: The `stats.php` page provides breakdowns by category, household member, and payment method using Chart.js. [stats.php:143-182]()
*   **Filtering**: Real-time filtering of statistics by member, category, or payment method. [stats.php:38-138]()

Sources: [includes/list_subscriptions.php:64-99](), [stats.php:7-182](), [README.md:50-51]()

## Notification System

The system alerts users about upcoming payments and required actions across multiple channels.

*   **Notification Channels**: Support for Email, Discord, Telegram, Pushover, Gotify, Ntfy, and Webhooks. [README.md:58-58]()
*   **Automation**: Dedicated cron jobs process pending notifications for upcoming payments and cancellations. [README.md:110-113]()
*   **Security**: Webhook and SMTP configurations include SSRF protection to prevent internal network probing. [CHANGELOG.md:107-113]()

Sources: [README.md:58-58](), [README.md:110-113](), [CHANGELOG.md:107-113]()

## Deployment and Administration

```mermaid
graph LR
    subgraph "Deployment Options"
        Docker["Docker / Docker Compose"]
        Baremetal["Baremetal (PHP 8.3 + Nginx/Apache)"]
    end

    subgraph "Security & Auth"
        OIDC["OIDC / OAuth"]
        LocalAuth["Local SQLite Auth"]
        SSRF["SSRF Allowlist"]
    end

    subgraph "Admin Controls (admin.php)"
        UserMgmt["User Management"]
        SMTP["SMTP Settings"]
        RegSettings["Registration Controls"]
    end

    Docker --> SSRF
    Baremetal --> LocalAuth
    OIDC --> UserMgmt
    RegSettings --> LocalAuth
```

Sources: [README.md:79-166](), [admin.php:1-120](), [includes/oidc_settings.php:125-200]()

*   **Authentication**: Supports standard local login and OIDC/OAuth with features like "Auto-create user" and "Disable password login". [includes/oidc_settings.php:5-20](), [admin.php:101-114]()
*   **User Management**: Administrators can manage registrations, set maximum user limits, and delete accounts. [admin.php:44-162]()
*   **Environment Configuration**: Many security and OIDC settings can be managed via environment variables, which override database settings and are marked as "managed" in the UI. [admin.php:16-27](), [docker-compose.yaml:9-27]()
*   **PWA Support**: The application is a Progressive Web App, enabling mobile installation and offline-ready manifests. [README.md:56-56]()

Sources: [admin.php:1-162](), [includes/oidc_settings.php:1-203](), [docker-compose.yaml:1-32]()

---

# Page: Contributing & Security

# Contributing & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yaml](.github/workflows/build-release.yaml)
- [.gitignore](.gitignore)
- [SECURITY.md](SECURITY.md)
- [endpoints/currency/fixer_api_key.php](endpoints/currency/fixer_api_key.php)
- [endpoints/currency/update_exchange.php](endpoints/currency/update_exchange.php)
- [endpoints/subscriptions/export.php](endpoints/subscriptions/export.php)
- [images/screenshots/desktop.png](images/screenshots/desktop.png)
- [images/screenshots/mobile.png](images/screenshots/mobile.png)
- [images/siteicons/pwa/about.png](images/siteicons/pwa/about.png)
- [images/siteicons/pwa/settings.png](images/siteicons/pwa/settings.png)
- [images/siteicons/pwa/stats.png](images/siteicons/pwa/stats.png)
- [images/siteicons/pwa/subscriptions.png](images/siteicons/pwa/subscriptions.png)
- [includes/currency_formatter.php](includes/currency_formatter.php)
- [profile.php](profile.php)
- [robots.txt](robots.txt)

</details>



This page provides technical documentation on how to contribute to the Wallos project, the established security protocols, and the automated release infrastructure. Wallos is an open-source subscription management system that relies on community contributions for features, bug fixes, and internationalization.

## Contributing to Wallos

The project welcomes contributions through GitHub's pull request workflow. Contributors are expected to follow specific guidelines to maintain code quality and project consistency.

### Development Workflow
The contribution process follows a standard fork-and-pull model:
1. **Fork and Clone**: Contributors fork the `ellite/wallos` repository and clone it locally.
2. **Branching**: Changes should be made on feature-specific branches (e.g., `feature/your-feature-name` or `fix/your-bug-fix-name`).
3. **Commits**: Messages should be clear and concise.
4. **Pull Request (PR)**: PRs must be made against the `main` branch of the original repository.

### Pull Request Guidelines
To ensure efficient review, the project mandates:
* **Atomicity**: One feature or fix per pull request.
* **Coding Style**: Adherence to existing project conventions and PHP/JS styles.
* **Testing**: Contributors should verify changes locally before submission.

### Internationalization (i18n) Contributions
Wallos supports multiple languages through a dual-layered translation system (PHP for server-side, JS for client-side).
* **Language Registration**: New languages must be added to `includes/i18n/languages.php` with their ISO code, native name, and text direction (`ltr` or `rtl`).
* **File Requirements**: A complete translation requires creating both a PHP file in `includes/i18n/` and a JS file in `scripts/i18n/`.

---

## Security Policy

Security is a priority for Wallos. The project maintains a formal security policy and vulnerability reporting process.

### Reporting Vulnerabilities
Vulnerabilities should not be disclosed via public issues. Instead, they must be reported via email to `wallos@henrique.pt` [SECURITY.md:5-5](). The developer requests reasonable time for "Responsible Disclosure" before any public announcement [SECURITY.md:28-30]().

### Supported Versions
Security updates are provided for the following branches:
| Version | Supported |
| :--- | :--- |
| `latest` | ✅ |
| `main` | ✅ |
| `1.x.x` | ❌ |

*Source: [SECURITY.md:11-15]()*

### Active Security Measures
* **Image Scanning**: Docker images are periodically scanned for vulnerabilities using **Trivy** [SECURITY.md:22-22]().
* **Session Validation**: Core endpoints verify session state before processing requests to prevent unauthorized data access [endpoints/subscriptions/export.php:4-9]().
* **Input Sanitization**: Database queries utilize prepared statements with bound parameters to prevent SQL injection [endpoints/currency/update_exchange.php:11-13](), [profile.php:7-9]().
* **SSRF Protection**: Webhook and API key validation logic includes server-side checks when fetching external data [endpoints/currency/fixer_api_key.php:13-25]().
* **Bot Protection**: A `robots.txt` file is present to discourage search engine indexing of private instances [robots.txt:1-2]().

**Sources:** [SECURITY.md:1-32](), [endpoints/subscriptions/export.php:4-9](), [endpoints/currency/update_exchange.php:11-13](), [profile.php:7-9](), [robots.txt:1-2]()

---

## Release & Build Infrastructure

Wallos uses GitHub Actions to automate the build, tagging, and deployment of the application to Docker Hub and GitHub Container Registry (GHCR).

### Build & Release Workflow
The workflow `.github/workflows/build-release.yaml` is triggered on pushes to any branch and pull requests to `main` [.github/workflows/build-release.yaml:2-8]().

#### Release Creation
The project uses `google-github-actions/release-please-action` to automate versioning and changelog generation [.github/workflows/build-release.yaml:32-34](). It follows Semantic Versioning (SemVer) patterns based on the major, minor, and patch outputs of the release action [.github/workflows/build-release.yaml:40-44]().

#### Multi-Platform Docker Builds
The build job utilizes QEMU and Docker Buildx to generate images for multiple architectures [.github/workflows/build-release.yaml:89-93]():
* `linux/amd64` [.github/workflows/build-release.yaml:63-63]()
* `linux/arm64` [.github/workflows/build-release.yaml:64-64]()
* `linux/arm/v7` [.github/workflows/build-release.yaml:65-65]()

### Data Flow: From Commit to Release
The following diagram illustrates the automated pipeline from a developer's push to the final multi-platform manifest.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "GitHub Actions: Build & Release"
        A["push to main"] --> B["release-please-action"]
        B -- "release_created == 'true'" --> C["Generate SemVer Tags"]
        C --> D["build job (Matrix)"]
        
        subgraph "Build Matrix"
            D1["linux/amd64"]
            D2["linux/arm64"]
            D3["linux/arm/v7"]
        end
        
        D1 & D2 & D3 --> E["docker/build-push-action"]
        E --> F["Upload Digests"]
        F --> G["merge job"]
        G --> H["docker buildx imagetools create"]
        H --> I["Push Manifest to DockerHub/GHCR"]
        I --> L["Ilshidur/action-discord"]
    end
    
    subgraph "External Registries"
        I --> J["docker.io/ellite/wallos"]
        I --> K["ghcr.io/ellite/wallos"]
    end
```
**Sources:** [.github/workflows/build-release.yaml:1-172]()

---

## Implementation Details: Security & Validation

The codebase implements security at the endpoint level through shared includes and rigorous parameter binding.

### Endpoint Protection Flow
Most backend endpoints follow a standardized authentication and validation sequence.

**Code Entity Interaction: Endpoint Security**
```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "endpoints/subscriptions/export.php"
    participant Connect as "includes/connect_endpoint.php"
    participant DB as "SQLite3 Database"

    Client->>Endpoint: HTTP GET/POST Request
    Endpoint->>Connect: require_once
    Note over Connect: Checks $_SESSION['loggedin']
    alt Session Invalid
        Connect-->>Client: JSON {success: false, message: 'session_expired'}
    else Session Valid
        Endpoint->>DB: $db->prepare("SELECT * FROM subscriptions WHERE user_id = :userId")
        Endpoint->>DB: $stmt->bindValue(':userId', $userId, SQLITE3_INTEGER)
        DB->>Endpoint: Returns SQLITE3_ASSOC rows
        Endpoint-->>Client: JSON {success: true, subscriptions: [...]}
    end
```

### Key Security Entities
| Entity | Path | Role |
| :--- | :--- | :--- |
| **Session Check** | `includes/connect_endpoint.php` | Ensures user is authenticated before DB access. |
| **Input Sanitization** | `profile.php:28` | Uses `enctype="multipart/form-data"` and server-side validation for avatar uploads [profile.php:71-73](). |
| **CSRF/Access Control** | `endpoints/subscriptions/export.php:4-9` | Explicitly checks `$_SESSION['loggedin']` before executing logic. |
| **SQL Injection Prevention** | `endpoints/currency/update_exchange.php:107-110` | Uses `bindParam` for all user-controlled or external data variables. |
| **API Key Storage** | `endpoints/currency/fixer_api_key.php:43-48` | Stores external service keys in the `fixer` table, associated with `user_id`. |

**Sources:** [endpoints/subscriptions/export.php:1-18](), [profile.php:7-13](), [endpoints/currency/update_exchange.php:106-111](), [endpoints/currency/fixer_api_key.php:1-76]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [health.php](health.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [migrations/000001.php](migrations/000001.php)
- [startup.sh](startup.sh)

</details>



This document provides comprehensive instructions for installing and configuring Wallos, an open-source personal subscription tracker. Whether you're deploying using Docker (recommended) or installing directly on a server (baremetal), this guide covers all necessary steps to get your instance up and running.

## System Requirements

Before installing Wallos, ensure your system meets the following requirements:

### Docker Deployment Requirements

- Docker Engine.
- Docker Compose (optional but recommended).

### Baremetal Deployment Requirements

- Web server (NGINX or Apache).
- PHP 8.3 with the following modules:
  - `curl`, `dom`, `gd`, `intl`, `openssl`, `sqlite3`, `zip`, `mbstring`, `fpm`.

Sources: [README.md:78-98](), [Dockerfile:1-17]()

## Deployment Options Comparison

Wallos offers two primary installation methods. Choose the one that best suits your environment and technical expertise:

| Feature | Docker Deployment | Baremetal Deployment |
|---------|-------------------|----------------------|
| **Ease of installation** | Simple one-command setup | Requires manual configuration |
| **Dependency management** | Handled automatically via `Dockerfile` | Manual installation required |
| **Updating** | Pull new image | Manual `git pull` and migration |
| **System isolation** | Containerized (Alpine-based) | Integrated with host system |
| **Init Logic** | Managed by `startup.sh` | Manual setup of DB and Crons |

### Installation Method Decision Flow

```mermaid
flowchart TD
    start["Choose Installation Method"]
    hasDocker{"Do you have Docker?"}
    expertiseLevel{"Comfortable with 
    server configuration?"}
    customization{"Need deep customization?"}
    resources{"Limited system resources?"}
    chooseDocker["Use Docker Installation
    (Recommended)"]
    chooseBaremetal["Use Baremetal Installation"]
    
    start --> hasDocker
    hasDocker -->|"Yes"| expertiseLevel
    hasDocker -->|"No"| chooseBaremetal
    expertiseLevel -->|"No"| chooseDocker
    expertiseLevel -->|"Yes"| customization
    customization -->|"Yes"| chooseBaremetal
    customization -->|"No"| resources
    resources -->|"Yes"| chooseBaremetal
    resources -->|"No"| chooseDocker
```

Sources: [README.md:74-139](), [Dockerfile:1-53]()

## Docker Installation

The Docker installation is the simplest method to deploy Wallos, with all dependencies pre-configured in a `php:8.3-fpm-alpine` base image. For details, see [Docker Deployment](#2.1).

### Docker Compose (Recommended)
The project provides a `docker-compose.yaml` for easy orchestration, supporting both basic setup and advanced configurations like OIDC and SSRF allowlists.

```yaml
services:
  wallos:
    container_name: wallos
    image: bellamy/wallos:latest
    ports:
      - "8282:80/tcp"
    environment:
      TZ: 'America/Toronto'
    volumes:
      - './db:/var/www/html/db'
      - './logos:/var/www/html/images/uploads/logos'
    restart: unless-stopped
```

### Docker Runtime Architecture
The following diagram bridges the high-level Docker components to the specific scripts and configurations defined in the codebase.

```mermaid
graph TD
    subgraph "Container_Runtime"
        ENTRY["startup.sh"]
        INIT["dumb-init"]
        NGINX_CFG["nginx.conf"]
    end

    subgraph "Code_Entities"
        PHP_FPM["php-fpm -F"]
        CRON_D["crond -f"]
        NGINX["nginx"]
        MIGRATE["endpoints/db/migrate.php"]
        HEALTH["health.php"]
        DB_INIT["endpoints/cronjobs/createdatabase.php"]
    end

    INIT --> ENTRY
    ENTRY --> PHP_FPM
    ENTRY --> CRON_D
    ENTRY --> NGINX
    ENTRY -- "Creates DB if missing" --> DB_INIT
    ENTRY -- "Runs migrations" --> MIGRATE
    NGINX_CFG -- "Configures" --> NGINX
    HEALTH -- "Used by" --> HEALTHCHECK
```

Sources: [Dockerfile:22-53](), [startup.sh:45-67](), [docker-compose.yaml:1-32](), [health.php:1-8]()

## Baremetal Installation

For direct server installation, you must manually manage the environment and background tasks. For details, see [Baremetal Deployment](#2.2).

### Installation Steps

1. **Clone & Move**: Move files to web root (e.g., `/var/www/html`).
2. **Database Init**: Rename `/db/wallos.empty.db` to `/db/wallos.db`.
3. **Permissions**: Ensure `www-data` has write access to `/db` and `/images/uploads/logos`.
4. **Migrations**: Run `php /var/www/html/endpoints/db/migrate.php`.
5. **Cron Jobs**: Add the mandatory schedules to `crontab -e`.

### Background Task Mapping
This diagram maps the natural language "Background Tasks" to the specific PHP entities that execute them via Cron.

```mermaid
graph LR
    subgraph "Natural_Language_Tasks"
        T1["Update Next Payments"]
        T2["Currency Exchange"]
        T3["Send Notifications"]
        T4["Check Updates"]
        T5["AI Recommendations"]
        T6["Yearly Cost Storage"]
    end

    subgraph "PHP_Cron_Entities"
        C1["endpoints/cronjobs/updatenextpayment.php"]
        C2["endpoints/cronjobs/updateexchange.php"]
        C3["endpoints/cronjobs/sendnotifications.php"]
        C4["endpoints/cronjobs/checkforupdates.php"]
        C5["endpoints/cronjobs/generaterecommendations.php"]
        C6["endpoints/cronjobs/storetotalyearlycost.php"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
    T5 --> C5
    T6 --> C6
```

Sources: [README.md:101-119](), [startup.sh:82-89](), [Dockerfile:27-33]()

## Post-Installation Configuration

Once installed, Wallos requires initial configuration through the web interface.

- **Admin Settings**: Accessed via `admin.php`, allowing for registration management, OIDC setup, and SMTP configuration. [admin.php:11-120]()
- **OIDC/OAuth**: Can be configured via environment variables (e.g., `OIDC_ENABLED`, `OIDC_ISSUER`) or the Admin UI. [includes/oidc_settings.php:126-200]()
- **Security**: SSRF protection for webhooks and OIDC can be managed via the `SSRF_ALLOWLIST`. [admin.php:21-27](), [docker-compose.yaml:26-27]()

## Update Procedures

### Updating Docker
Simply pull the latest image and recreate the container. The `startup.sh` script will automatically run `migrate.php` to ensure the database schema is current.

### Updating Baremetal
1. Perform a `git pull`.
2. Execute the migration script manually: `php /var/www/html/endpoints/db/migrate.php`.
3. Verify that any new PHP dependencies are installed.

Sources: [README.md:123-131](), [startup.sh:67](), [migrations/000001.php:1-8]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [health.php](health.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [migrations/000001.php](migrations/000001.php)
- [startup.sh](startup.sh)

</details>



This page provides detailed information about deploying Wallos using Docker, which is the recommended deployment method. Docker allows for easy installation, updates, and maintenance of Wallos without dealing with dependencies or system configuration. For baremetal deployment without Docker, see [Baremetal Deployment]().

## Deployment Options

Wallos offers two primary Docker deployment methods: using a single Docker container with the `docker run` command or using Docker Compose for a more structured approach.

### Single Container Deployment

To deploy Wallos as a single Docker container, use the following command:

```bash
docker run -d --name wallos \
  -v /path/to/config/wallos/db:/var/www/html/db \
  -v /path/to/config/wallos/logos:/var/www/html/images/uploads/logos \
  -e TZ=Europe/Berlin \
  -p 8282:80 \
  --restart unless-stopped \
  bellamy/wallos:latest
```

Sources: [README.md:132-139]()

### Docker Compose Deployment

For a more maintainable setup, you can use Docker Compose:

1. Create a `docker-compose.yaml` file with the following content:

```yaml
services:
  wallos:
    container_name: wallos
    image: bellamy/wallos:latest
    ports:
      - "8282:80/tcp"
    environment:
      TZ: 'America/Toronto'
    # Volumes store your data between container upgrades
    volumes:
      - './db:/var/www/html/db'
      - './logos:/var/www/html/images/uploads/logos'
    restart: unless-stopped
```

2. Run the following command in the same directory as your `docker-compose.yaml` file:

```bash
docker-compose up -d
```

Sources: [docker-compose.yaml:1-32](), [README.md:151-167]()

## Container Architecture

The Wallos Docker container integrates several components to provide a complete, self-contained application environment.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Wallos_Docker_Container"
        direction TB
        Nginx["Nginx_Web_Server\n(Port 80)"]
        PHPFPM["PHP-FPM_8.3\n(Application_Runtime)"]
        Cron["dcron\n(Scheduled_Tasks)"]
        
        subgraph "PHP_Extensions"
            PDO["pdo_sqlite"]
            GD["gd"]
            Intl["intl"]
            Zip["zip"]
            Calendar["calendar"]
        end
        
        subgraph "Persistent_Storage"
            DBVol["/var/www/html/db"]
            LogosVol["/var/www/html/images/uploads/logos"]
        end
        
        subgraph "Boot_Sequence"
            Startup["startup.sh"]
            CreateDB["createdatabase.php"]
            Migrate["migrate.php"]
        end
    end
    
    User["User_Browser"] <--> Nginx
    Nginx --> PHPFPM
    PHPFPM --> PDO & GD & Intl & Zip & Calendar
    PHPFPM --> DBVol
    PHPFPM --> LogosVol
    Cron --> PHPFPM
    
    Startup --> CreateDB
    Startup --> Migrate
    Startup --> Cron
    Startup --> PHPFPM
    Startup --> Nginx
```

Sources: [Dockerfile:1-50](), [startup.sh:1-93]()

The container is built on Alpine Linux with PHP 8.3-FPM and includes:

- **Nginx**: Web server that handles HTTP requests [Dockerfile:19-20]().
- **PHP-FPM**: PHP FastCGI Process Manager configured with `pm.max_children = 15` and `pm.max_requests = 500` [Dockerfile:36-37]().
- **dcron**: Runs scheduled tasks defined in `/etc/cron.d/cronjobs` [Dockerfile:9, 27-32]().
- **SQLite**: Embedded database engine using `pdo_sqlite` [Dockerfile:10-11]().
- **Healthcheck**: Built-in health check using `curl` against `health.php` [Dockerfile:45-46]().

## Container Configuration

### Volumes

Wallos uses two Docker volumes to persist data:

| Volume Path | Purpose | Notes |
|-------------|---------|-------|
| `/var/www/html/db` | SQLite database storage | Contains `wallos.db` [startup.sh:70-71]() |
| `/var/www/html/images/uploads/logos` | Logo and avatar storage | Contains `avatars/` and subscription logos [startup.sh:73-77]() |

These volumes ensure your data is preserved across container upgrades or restarts.

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TZ` | Container timezone (e.g., `Europe/Berlin`) | None |
| `PUID` | User ID for file ownership | 82 |
| `PGID` | Group ID for file ownership | 82 |
| `OIDC_ENABLED` | Enable OIDC authentication | False |
| `SSRF_ALLOWLIST` | Overrides security allowlist in UI | None |

Setting the correct `PUID` and `PGID` allows the container to match the file permissions of the host user, preventing permission denied errors on the mounted volumes. Wallos also supports extensive OIDC configuration via environment variables [docker-compose.yaml:9-25](), which are processed by `wallos_get_effective_oidc_configuration` [includes/oidc_settings.php:125-189]().

Sources: [startup.sh:9-14](), [README.md:160-161](), [docker-compose.yaml:7-27](), [includes/oidc_settings.php:125-189]()

## Container Startup Process

When the Wallos container starts, it executes `startup.sh` via `dumb-init`.

### Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant S as "startup.sh"
    participant U as "usermod/groupmod"
    participant P as "php-fpm"
    participant C as "crond"
    participant N as "nginx"
    participant DB as "createdatabase.php"
    participant M as "migrate.php"

    S->>U: "Change www-data UID to PUID"
    S->>U: "Change www-data GID to PGID"
    S->>P: "Launch php-fpm -F (Background)"
    S->>C: "Launch crond -f (Background)"
    S->>N: "Launch nginx (Background)"
    S->>DB: "php createdatabase.php"
    Note right of DB: "Ensures wallos.db exists"
    S->>M: "php migrate.php"
    Note right of M: "Runs SQL migrations"
    S->>S: "chmod/chown /db and /logos"
    S->>S: "Run initial cron tasks"
    Note right of S: "updatenextpayment.php, updateexchange.php"
    S->>S: "wait (Blocks until processes exit)"
```

Sources: [startup.sh:1-93](), [Dockerfile:42-49]()

The startup script handles:

1. **Permission Alignment**: Updates the `www-data` user to match the provided `PUID`/`PGID` and fixes permissions for `/tmp` and webroot [startup.sh:12-17]().
2. **Service Initialization**: Launches PHP-FPM, Nginx, and the Cron daemon [startup.sh:46-56]().
3. **Database Readiness**: Automatically creates the database if it doesn't exist via `createdatabase.php` and runs all pending migrations via `migrate.php` [startup.sh:64-67]().
4. **Immediate Sync**: Triggers payment date updates (`updatenextpayment.php`), exchange rate updates (`updateexchange.php`), and update checks (`checkforupdates.php`) so the dashboard is accurate on first load [startup.sh:83-89]().
5. **Graceful Shutdown**: Traps `SIGTERM`, `SIGINT`, and `SIGQUIT` to trigger a graceful shutdown of Nginx, PHP-FPM, and Cron [startup.sh:25-43]().

## Updating Wallos

To update your Wallos installation:

### Single Container

```bash
docker pull bellamy/wallos:latest
docker stop wallos
docker rm wallos
# Run the original docker run command
```

### Docker Compose

```bash
docker-compose pull
docker-compose up -d
```

The update process is non-destructive as your data is stored in persistent volumes. Upon restart, the `migrate.php` script automatically detects and applies new database schema changes [startup.sh:67]().

## Troubleshooting

### Common Issues

1. **Permission Problems**:
   - Symptom: Unable to upload logos or database is read-only.
   - Solution: Ensure `PUID` and `PGID` match the owner of the host folders.
2. **Healthcheck Failures**:
   - Symptom: Container marked as "unhealthy" but accessible.
   - Solution: The healthcheck requires Docker 25+ for the `--start-interval` flag. If using older versions, you can disable it with `--health-cmd=NONE` [README.md:140-148]().

### Accessing Container Logs

To access container logs:

```bash
docker logs wallos
```

Internal startup logs are also written to `/var/log/startup.log` [startup.sh:5]().

Sources: [README.md:140-149](), [startup.sh:5, 25-40](), [Dockerfile:45-46]()

---

# Page: Baremetal Deployment

# Baremetal Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [admin.php](admin.php)
- [cronjobs](cronjobs)
- [docker-compose.yaml](docker-compose.yaml)
- [endpoints/admin/savesmtpsettings.php](endpoints/admin/savesmtpsettings.php)
- [endpoints/cronjobs/cleanupresettokens.php](endpoints/cronjobs/cleanupresettokens.php)
- [endpoints/db/import.php](endpoints/db/import.php)
- [endpoints/db/migrate.php](endpoints/db/migrate.php)
- [endpoints/db/restore.php](endpoints/db/restore.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [nginx.conf](nginx.conf)
- [nginx.default.conf](nginx.default.conf)
- [passwordreset.php](passwordreset.php)

</details>



This document provides detailed instructions for deploying Wallos directly on a server without using Docker containers. For Docker-based deployment options, see [Docker Deployment](2.1).

## Overview

Baremetal deployment involves installing Wallos directly on your web server with PHP and manually configuring the necessary components. This approach gives you more control over the server environment but requires more manual setup compared to containerized deployment.

```mermaid
flowchart TB
    subgraph "Baremetal Deployment Components"
        WebServer["Web Server (NGINX/Apache)"]
        PHP["PHP 8.3 Runtime"]
        SQLite["SQLite Database (wallos.db)"]
        CronJobs["System Cron Jobs (crontab)"]
        WallosApp["Wallos Application Files"]
    end
    
    WebServer --> PHP
    PHP --> WallosApp
    WallosApp --> SQLite
    CronJobs --> WallosApp
```

Sources: [README.md:80-94](), [README.md:101-122]()

## Prerequisites

Before beginning installation, ensure your server meets the following requirements:

### Server Requirements

- A web server with SSH access and sufficient permissions to:
  - Create and modify files in the web directory.
  - Set up and execute cronjobs via `crontab`.
  - Configure web server virtual hosts.

### Web Server Requirements

- **NGINX** or **Apache** web server running [README.md:82-82]().
- Server configured to process PHP files via FPM or module.
- Access to modify configuration files (e.g., `nginx.conf`).

### PHP Requirements

Wallos requires **PHP 8.3** with the following modules enabled [README.md:83-93]():

| Module | Purpose |
|--------|---------|
| `curl` | Network requests for API integration and updates [README.md:84-84]() |
| `dom` | XML/HTML document processing [README.md:85-85]() |
| `gd` | Image manipulation for logos and avatars [README.md:86-86]() |
| `intl` | Internationalization and localization support [README.md:87-87]() |
| `openssl` | Secure communications and encryption [README.md:88-88]() |
| `sqlite3` | Primary database engine operations [README.md:89-89]() |
| `zip` | Backup and restore file extraction [README.md:90-90]() |
| `mbstring` | Multi-byte string handling for translations [README.md:91-91]() |
| `fpm` | FastCGI Process Manager for web server integration [README.md:92-92]() |

Sources: [README.md:83-93]()

## Installation Process

### Step 1: Download and Place Files

1. Download or clone the Wallos repository into your web root (usually `/var/www/html`) [README.md:102-102]().
   ```bash
   git clone https://github.com/ellite/Wallos.git /var/www/html
   ```

### Step 2: Set Up Database

1. Navigate to the `/db` directory.
2. Rename the empty database template [README.md:103-103]():
   ```bash
   mv /var/www/html/db/wallos.empty.db /var/www/html/db/wallos.db
   ```
3. Ensure the web server user (e.g., `www-data`) has ownership and write permissions.

### Step 3: Configure Web Server (Nginx)

Wallos provides a sample `nginx.conf` and `nginx.default.conf`. You must ensure that sensitive files like `.db` are protected.

**Security Requirements in Nginx:**
- Deny access to `.db` files [nginx.conf:41-44]().
- Deny execution of PHP in the uploads directory [nginx.conf:46-49]().
- Deny access to the `/includes/` directory [nginx.conf:56-59]().

```nginx
server {
    listen 80;
    server_name your_domain.com;
    root /var/www/html;
    index index.php;

    location / {
        try_files $uri $uri/ /index.php?$args;
    }

    location ~ \.php$ {
        include fastcgi_params;
        fastcgi_pass unix:/var/run/php/php-fpm.sock; # Adjust path to your FPM socket
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    }

    # Deny access to SQLite database
    location ~ \.db$ {
        deny all;
        return 403;
    }
}
```
Sources: [nginx.conf:24-60](), [nginx.default.conf:1-18]()

### Step 4: Run Database Migrations

Access the registration page in your browser or run the migration script via CLI to initialize the schema [README.md:104-104](), [README.md:128-129]():
```bash
php /var/www/html/endpoints/db/migrate.php
```

### Step 5: Configure Cronjobs

Wallos relies on background tasks for notifications and data updates. Add these to your crontab (`crontab -e`) [README.md:107-118]():

```bash
0 1 * * * php /var/www/html/endpoints/cronjobs/updatenextpayment.php >> /var/log/cron/updatenextpayment.log 2>&1
0 2 * * * php /var/www/html/endpoints/cronjobs/updateexchange.php >> /var/log/cron/updateexchange.log 2>&1
0 8 * * * php /var/www/html/endpoints/cronjobs/sendcancellationnotifications.php >> /var/log/cron/sendcancellationnotifications.log 2>&1
0 9 * * * php /var/www/html/endpoints/cronjobs/sendnotifications.php >> /var/log/cron/sendnotifications.log 2>&1
*/2 * * * * php /var/www/html/endpoints/cronjobs/sendverificationemails.php >> /var/log/cron/sendverificationemail.log 2>&1
*/2 * * * * php /var/www/html/endpoints/cronjobs/sendresetpasswordemails.php >> /var/log/cron/sendresetpasswordemails.log 2>&1
0 */6 * * * php /var/www/html/endpoints/cronjobs/checkforupdates.php >> /var/log/cron/checkforupdates.log 2>&1
30 1 * * 1 php /var/www/html/endpoints/cronjobs/storetotalyearlycost.php >> /var/log/cron/storetotalyearlycost.log 2>&1
0 3 * * * php /var/www/html/endpoints/cronjobs/cleanupresettokens.php >> /var/log/cron/cleanupresettokens.log 2>&1
30 3 * * 1 php /var/www/html/endpoints/cronjobs/generaterecommendations.php weekly >> /var/log/cron/generaterecommendations.log 2>&1
0 4 1 * * php /var/www/html/endpoints/cronjobs/generaterecommendations.php monthly >> /var/log/cron/generaterecommendations.log 2>&1
```

Sources: [README.md:107-118](), [cronjobs:1-12]()

## Backend Architecture & Data Flow

The following diagram illustrates how the baremetal environment interacts with the PHP backend logic.

```mermaid
sequenceDiagram
    participant User as "Web Browser"
    participant Web as "Nginx/Apache"
    participant PHP as "PHP 8.3 FPM"
    participant Mig as "run_migrations.php"
    participant DB as "wallos.db (SQLite)"

    User->>Web: Request /index.php
    Web->>PHP: Forward via FastCGI
    PHP->>DB: Check for user/settings
    Note over PHP,DB: If new install, User redirects to register.php
    User->>PHP: Submit Registration
    PHP->>Mig: Include run_migrations.php
    Mig->>DB: Execute migrations scripts
    DB-->>User: Registration Success
```

Sources: [README.md:104-104](), [endpoints/db/migrate.php:26-26]()

## Updating the Installation

1. **Pull latest code**: `git pull` or re-download the repository [README.md:124-124]().
2. **Verify Prerequisites**: Ensure no new PHP modules are required [README.md:125-125]().
3. **Run Migrations**: Execute `migrate.php` via CLI or browser to apply schema changes [README.md:126-129]().
   ```bash
   php /var/www/html/endpoints/db/migrate.php
   ```

## Backup and Restore

On baremetal, you can use the built-in scripts or manual file copies.

### Manual Backup
Backup the following critical components:
- `/var/www/html/db/wallos.db`
- `/var/www/html/images/uploads/logos/`

### Restore via Application
The `endpoints/db/import.php` script allows restoring from a `restore.zip` if a valid `setup_token.db` is present [endpoints/db/import.php:13-21](). Administrators can also use the restore functionality via `endpoints/db/restore.php` [endpoints/db/restore.php:1-3]().

```mermaid
flowchart TD
    subgraph "Restore Logic (import.php)"
        Token["Check setup_token.db"] --> Extract["Extract restore.zip to .tmp/"]
        Extract --> ReplaceDB["Replace db/wallos.db"]
        ReplaceDB --> ReplaceLogos["Replace images/uploads/logos/"]
        ReplaceLogos --> RunMig["Run run_migrations.php"]
    end
```

Sources: [endpoints/db/import.php:41-116](), [endpoints/db/restore.php:18-75]()

## Troubleshooting

- **Permissions**: Ensure the web user owns `db/` and `images/uploads/logos/`.
- **PHP Version**: Wallos requires PHP 8.3 [README.md:83-83]().
- **Logs**: Check `/var/log/cron/` for task failures and the web server error logs for application crashes.
- **Admin Settings**: System-wide configurations such as SMTP and registrations can be managed via the `admin` table in the database [admin.php:12-14]().

Sources: [README.md:83-83](), [admin.php:12-14]()

---

# Page: Core Subscription Management

# Core Subscription Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/payment_methods/set_payment_methods.php](api/payment_methods/set_payment_methods.php)
- [api/subscriptions/set_subscriptions.php](api/subscriptions/set_subscriptions.php)
- [endpoints/payments/add.php](endpoints/payments/add.php)
- [endpoints/subscription/add.php](endpoints/subscription/add.php)
- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [endpoints/user/save_user.php](endpoints/user/save_user.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [index.php](index.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [scripts/i18n/nl.js](scripts/i18n/nl.js)
- [scripts/subscriptions.js](scripts/subscriptions.js)
- [stats.php](stats.php)
- [subscriptions.php](subscriptions.php)

</details>



The Core Subscription Management module is the central component of Wallos that handles the creation, modification, tracking, and visualization of subscription data. This document covers the main functionality, data structures, and processes related to managing subscriptions within the system.

For details on the primary subscription interface, see [Subscription Dashboard](#3.1). For information about how subscriptions are visualized in the calendar, see [Calendar View](#3.2). For details on subscription statistics, see [Statistics & Reports](#3.3).

## Overview and Purpose

The Core Subscription Management system provides the foundation for tracking recurring payments across different services. It allows users to:

- Add, edit, delete, and clone subscription records.
- Track payment cycles and renewal dates.
- Organize subscriptions by categories, payment methods, and household members.
- Filter and sort subscriptions based on various criteria.
- Handle both automatic and manual renewals.
- Track active and inactive subscriptions.

```mermaid
graph TD
    subgraph "Core Subscription Management System"
        A["Subscription Entity"] --> B["CRUD Operations"]
        A --> C["Display & Listing"]
        A --> D["Calculation Engine"]
        
        B --> B1["endpoints/subscription/add.php"]
        B --> B2["endpoints/subscription/get.php"]
        B --> B3["endpoints/subscription/renew.php"]
        B --> B4["scripts/subscriptions.js"]
        
        C --> C1["includes/list_subscriptions.php"]
        C --> C2["index.php (Dashboard)"]
        C --> C3["endpoints/subscriptions/get.php (Filtering)"]
        
        D --> D1["getBillingCycle()"]
        D --> D2["getSubscriptionProgress()"]
        D --> D3["getPricePerMonth()"]
        D --> D4["getPriceConverted()"]
    end
    
    E["User Interface (scripts/subscriptions.js)"] --> A
    A --> F["SQLite Database (subscriptions table)"]
    A --> G["includes/stats_calculations.php"]
```

Sources: [index.php:1-104](), [includes/list_subscriptions.php:1-161](), [endpoints/subscription/add.php:1-180]()

## Subscription Data Model

The subscription entity is the core data structure in Wallos. It captures all essential information about a recurring service payment stored in the `subscriptions` table.

### Key Attributes

```mermaid
classDiagram
    class Subscription {
        +id: Integer
        +name: String
        +logo: String
        +price: Float
        +currency_id: Integer
        +next_payment: Date
        +auto_renew: Boolean
        +start_date: Date
        +frequency: Integer
        +cycle: Integer
        +notes: String
        +payment_method_id: Integer
        +payer_user_id: Integer
        +category_id: Integer
        +notify: Boolean
        +notify_days_before: Integer
        +inactive: Boolean
        +url: String
        +cancellation_date: Date
        +replacement_subscription_id: Integer
    }
```

Sources: [endpoints/subscription/get.php:16-37](), [endpoints/subscriptions/get.php:175-210]()

### Field Descriptions

| Field | Description | Usage |
|-------|-------------|-------|
| `name` | Name of the subscription service | Required [endpoints/subscription/get.php:17]() |
| `logo` | Path to the subscription logo image | Optional [endpoints/subscription/get.php:18]() |
| `price` | Cost of the subscription | Required [endpoints/subscription/get.php:21]() |
| `currency_id` | Reference to the currency used | Required [endpoints/subscription/get.php:22]() |
| `next_payment` | Date when the next payment is due | Required [endpoints/subscription/get.php:25]() |
| `auto_renew` | Whether the subscription automatically renews | Boolean [endpoints/subscription/get.php:23]() |
| `frequency` | Number of time units in the billing cycle | Integer [endpoints/subscription/get.php:26]() |
| `cycle` | Type of time unit (1:Day, 2:Week, 3:Month, 4:Year, 5:One-time) | Required [includes/list_subscriptions.php:7-18]() |
| `payment_method_id` | Reference to the payment method used | Required [endpoints/subscription/get.php:29]() |
| `category_id` | Reference to the subscription category | Required [endpoints/subscription/get.php:31]() |
| `inactive` | Whether the subscription is no longer active | Boolean [endpoints/subscription/get.php:33]() |
| `replacement_subscription_id` | Reference to a replacement subscription | Optional [endpoints/subscription/get.php:37]() |

Sources: [endpoints/subscription/get.php:1-48](), [includes/list_subscriptions.php:5-19]()

## Subscription Creation and Modification

### Adding and Editing Subscriptions

Subscriptions are managed via the `subscriptions.js` frontend script which interacts with backend endpoints. The `addSubscription()` and `openEditSubscription()` functions handle the modal UI [scripts/subscriptions.js:140-174]().

```mermaid
sequenceDiagram
    participant User
    participant JS as "scripts/subscriptions.js"
    participant Endpoint as "endpoints/subscription/add.php" 
    participant DB as "SQLite Database"
    
    User->>JS: Click "Add" or "Edit"
    JS->>JS: fillEditFormFields() or resetForm()
    User->>JS: Submit Form
    JS->>Endpoint: POST data
    Endpoint->>Endpoint: resizeAndUploadLogo()
    Endpoint->>DB: INSERT/UPDATE subscriptions
    DB-->>Endpoint: Success
    Endpoint-->>JS: JSON response
```

Sources: [scripts/subscriptions.js:140-174](), [endpoints/subscription/add.php:142-191]()

### Logo Management

The system provides robust logo handling during subscription creation:
- **Logo Fetching**: `getLogoFromUrl` uses cURL with SSRF protection to download logos and validates IP addresses against private ranges [endpoints/subscription/add.php:29-89]().
- **Image Processing**: Logos are resized to standard dimensions (135x42), can have backgrounds removed via GD, and are cropped of transparent margins [endpoints/subscription/add.php:91-140]().

Sources: [endpoints/subscription/add.php:29-160]()

### Manual Renewal

For subscriptions where `auto_renew` is set to 0, the system tracks them as manual renewals. Overdue subscriptions are specifically identified on the dashboard if they are not set to auto-renew and the `next_payment` date has passed [index.php:84-91]().

Sources: [index.php:84-91](), [scripts/subscriptions.js:106-109]()

## Subscription Display and Organization

### Dashboard Listing

The main dashboard (`index.php`) fetches upcoming and overdue subscriptions. Overdue subscriptions are defined as enabled manual renewal subscriptions where `next_payment < date('now')` [index.php:84-91]().

For a detailed breakdown of the dashboard features, see [Subscription Dashboard](#3.1).

### Filtering and Sorting

The `endpoints/subscriptions/get.php` endpoint handles dynamic filtering and sorting:
- **Filters**: Categories, payment methods, household members, and active/inactive states [endpoints/subscriptions/get.php:41-115]().
- **Sorting**: Supported criteria include `name`, `next_payment`, `price`, and `renewal_type` [endpoints/subscriptions/get.php:121-135]().
- **Ordering**: The system can be configured to push disabled subscriptions to the bottom of the list [endpoints/subscriptions/get.php:138-151]().

Sources: [endpoints/subscriptions/get.php:33-157](), [index.php:75-91]()

## Subscription Calculations

The logic for calculating subscription metrics is centralized in `includes/list_subscriptions.php`.

### Billing and Progress

- **Billing Cycle String**: `getBillingCycle` returns localized strings like "Monthly" or "2 weeks" [includes/list_subscriptions.php:5-19]().
- **Progress Tracking**: `getSubscriptionProgress` calculates the percentage of the current billing period elapsed by walking back cycles from the next payment date [includes/list_subscriptions.php:21-62]().

### Financial Normalization

To compare subscriptions with different frequencies, Wallos normalizes costs:
- **Monthly Cost**: `getPricePerMonth` calculates the cost per 30-day period based on the billing cycle [includes/list_subscriptions.php:64-82]().
- **Currency Conversion**: `getPriceConverted` uses the `rate` stored in the `currencies` table to convert amounts to the user's main currency [includes/list_subscriptions.php:85-99]().

Sources: [includes/list_subscriptions.php:5-120]()

## Integration with Other Systems

- **Statistics**: Data is aggregated in `includes/stats_calculations.php` to generate reports on monthly/yearly spending [index.php:94](). For details, see [Statistics & Reports](#3.3).
- **Calendar**: The `next_payment` field is used to populate the calendar view [index.php:75](). For details, see [Calendar View](#3.2).
- **AI Recommendations**: Subscriptions are analyzed to generate savings recommendations, which can be viewed and managed on the dashboard [index.php:96-102](), [scripts/dashboard.js:17-48]().
- **Currency Updates**: Exchange rates are updated via `endpoints/user/save_user.php` using external providers like Fixer [endpoints/user/save_user.php:11-55]().

Sources: [index.php:93-102](), [endpoints/user/save_user.php:11-55](), [scripts/dashboard.js:17-48]()

---

# Page: Subscription Dashboard

# Subscription Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/payment_methods/set_payment_methods.php](api/payment_methods/set_payment_methods.php)
- [api/subscriptions/set_subscriptions.php](api/subscriptions/set_subscriptions.php)
- [endpoints/ai/fetch_models.php](endpoints/ai/fetch_models.php)
- [endpoints/ai/generate_recommendations.php](endpoints/ai/generate_recommendations.php)
- [endpoints/ai/save_settings.php](endpoints/ai/save_settings.php)
- [endpoints/logos/search.php](endpoints/logos/search.php)
- [endpoints/payments/add.php](endpoints/payments/add.php)
- [endpoints/payments/search.php](endpoints/payments/search.php)
- [endpoints/subscription/add.php](endpoints/subscription/add.php)
- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [endpoints/user/save_user.php](endpoints/user/save_user.php)
- [includes/ai_client.php](includes/ai_client.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [index.php](index.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [scripts/i18n/nl.js](scripts/i18n/nl.js)
- [scripts/subscriptions.js](scripts/subscriptions.js)
- [stats.php](stats.php)
- [subscriptions.php](subscriptions.php)

</details>



The Subscription Dashboard is the primary interface in Wallos for viewing and managing personal subscriptions. This dashboard serves as the main entry point of the application, providing tools to display, filter, sort, and interact with subscription data. It integrates core business logic such as billing cycle calculations, budget tracking, and AI-driven recommendations.

## Dashboard Architecture

The Subscription Dashboard combines PHP backend processing with JavaScript frontend interactivity to provide a responsive subscription management interface.

### Technical Architecture

```mermaid
graph TD
    Browser["User Browser"] --> IndexPHP["index.php (Main Dashboard)"]
    IndexPHP --> ListSubsPHP["includes/list_subscriptions.php\n(Subscription Rendering)"]
    IndexPHP --> GetSettingsPHP["includes/getsettings.php\n(User Preferences)"]
    IndexPHP --> StatsCalc["includes/stats_calculations.php\n(Budget & Cost Logic)"]
    
    Browser --> DashboardJS["scripts/dashboard.js\n(Client Interactions)"]
    DashboardJS --> GetSubsEndpoint["endpoints/subscriptions/get.php\n(Fetch Filtered Subscriptions)"]
    DashboardJS --> SubEndpoint["endpoints/subscription/get.php\n(Get Single Subscription)"]
    DashboardJS --> AIDelete["endpoints/ai/delete_recommendation.php"]
    
    GetSubsEndpoint --> ListSubsPHP
    GetSubsEndpoint --> SQLiteDB[("SQLite (wallos.db)")]
    SubEndpoint --> SQLiteDB
    
    IndexPHP --> SQLiteDB
```

Sources: [index.php:1-104](), [endpoints/subscriptions/get.php:1-10](), [includes/list_subscriptions.php:1-4](), [scripts/dashboard.js:1-50]()

### Code Entity Mapping

The following diagram maps UI logical components to their specific code implementations and data sources.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Dashboard["Subscription Dashboard"]
        Recommendations["AI Recommendations"]
        Overdue["Overdue Renewals"]
        Budget["Budget Tracking"]
    end

    subgraph "Code Entity Space"
        Index["index.php"]
        AI_Table[("ai_recommendations table")]
        StatsCalc["includes/stats_calculations.php"]
        ListSubs["includes/list_subscriptions.php"]
    end

    Dashboard --- Index
    Recommendations --- AI_Table
    Overdue --- Index
    Budget --- StatsCalc
    Index --- ListSubs
```

Sources: [index.php:75-102](), [includes/stats_calculations.php:1-50](), [includes/list_subscriptions.php:5-151]()

## Subscription Display System

The dashboard displays subscriptions as interactive cards. The primary logic for rendering these lists is contained within `includes/list_subscriptions.php`.

### Billing Cycle and Progress Logic

The system calculates billing cycles and payment progress dynamically:
- **`getBillingCycle($cycle, $frequency, $i18n)`**: Converts database integers (1-5) into human-readable strings like "Monthly" or "2 weeks" [includes/list_subscriptions.php:5-19]().
- **`getSubscriptionProgress($cycle, $frequency, $next_payment)`**: Calculates a percentage (0-100) based on the time elapsed since the last payment relative to the total cycle length [includes/list_subscriptions.php:21-62]().
- **`getPricePerMonth($cycle, $frequency, $price)`**: Normalizes costs to a monthly value (e.g., dividing a yearly price by 12) for budget comparisons [includes/list_subscriptions.php:64-82]().

### Subscription Card Structure

Each subscription is rendered with the following components:

```mermaid
graph LR
    subgraph "Subscription Item"
        Logo["Logo (images/uploads/logos/)"]
        Info["Info Container"]
        Actions["Action Menu"]
    end
    
    Info --> Name["Subscription Name"]
    Info --> Date["Formatted Next Payment"]
    Info --> Price["Formatted Price & Currency"]
    
    Actions --> Edit["Edit (scripts/dashboard.js)"]
    Actions --> Delete["Delete (endpoints/subscription/delete.php)"]
```

Sources: [index.php:155-173](), [includes/list_subscriptions.php:162-342]()

## Filtering and Sorting System

The dashboard provides comprehensive filtering and sorting, managed primarily through `endpoints/subscriptions/get.php` for AJAX updates and `subscriptions.php` for initial page loads.

### Filter Implementation

Filtering builds dynamic SQL queries based on `$_GET` parameters:
- **Categories**: `category_id` [endpoints/subscriptions/get.php:41-54]().
- **Payment Methods**: `payment_method_id` [endpoints/subscriptions/get.php:56-69]().
- **Household Members**: `payer_user_id` [endpoints/subscriptions/get.php:71-84]().
- **State**: `inactive` (0 for active, 1 for disabled) [endpoints/subscriptions/get.php:86-89]().
- **Renewal Type**: `auto_renew` or `cycle = 5` for one-time purchases [endpoints/subscriptions/get.php:91-98]().

### Sorting Logic

Sorting is controlled by the `sortOrder` cookie [endpoints/subscriptions/get.php:117-121]().

| Sort Criterion | SQL Logic |
| :--- | :--- |
| **Name** | `ORDER BY name ASC` (aliased from `alphanumeric`) [endpoints/subscriptions/get.php:125-127]() |
| **Price** | `ORDER BY price DESC` [endpoints/subscriptions/get.php:123]() |
| **Next Payment** | `ORDER BY next_payment ASC` [endpoints/subscriptions/get.php:130-131]() |
| **Inactive** | Handled via `disabledToBottom` setting to push disabled items to the end [endpoints/subscriptions/get.php:139-152]() |

## Budget and AI Recommendations

### Budget Tracking
The dashboard integrates `includes/stats_calculations.php` to calculate real-time financial metrics:
- **Total Monthly/Yearly Cost**: Sum of all active subscriptions converted to the user's main currency [index.php:94]().
- **Budget Used**: Compares the total monthly cost against the user-defined budget in the `user` table [index.php:94]().

### AI Recommendations
If enabled, the dashboard displays recommendations from the `ai_recommendations` table [index.php:97-103]().
- **Generation**: Recommendations are generated by `endpoints/ai/generate_recommendations.php` using an LLM to analyze overlaps (e.g., YouTube Premium including YouTube Music) [endpoints/ai/generate_recommendations.php:133-136]().
- **Display**: Shown as expandable items in the dashboard [scripts/dashboard.js:11-15]().
- **Management**: Users can dismiss recommendations via `endpoints/ai/delete_recommendation.php`, which triggers a UI update and re-numbers the remaining items [scripts/dashboard.js:17-48]().

## Data Flow: Subscription Fetching

```mermaid
sequenceDiagram
    participant JS as scripts/dashboard.js
    participant EP as endpoints/subscriptions/get.php
    participant DB as wallos.db
    participant FMT as includes/list_subscriptions.php

    JS->>EP: GET ?categories=X&sort=Y
    EP->>DB: SELECT * FROM subscriptions WHERE...
    DB-->>EP: Result Set
    EP->>FMT: getBillingCycle()
    EP->>FMT: getSubscriptionProgress()
    FMT-->>EP: Formatted Data
    EP-->>JS: JSON Response
    JS->>JS: Update DOM Container
```

Sources: [endpoints/subscriptions/get.php:160-218](), [scripts/dashboard.js:1-50]()

## Special Dashboard States

- **Overdue Renewals**: Displays subscriptions where `next_payment < date('now')` and `auto_renew = 0` (manual renewal), alerting the user to take action [index.php:85-92]().
- **Update Notifications**: Admins see a banner if `latest_version` (from settings) is greater than the current `$version` [index.php:109-124]().
- **Demo Mode**: A banner is displayed if the `DEMO_MODE` environment variable is active, informing the user of periodic database resets [index.php:125-132]().

Sources: [index.php:85-132]()

---

# Page: Calendar View

# Calendar View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/subscriptions/get_ical_feed.php](api/subscriptions/get_ical_feed.php)
- [api/subscriptions/get_monthly_cost.php](api/subscriptions/get_monthly_cost.php)
- [calendar.php](calendar.php)
- [endpoints/settings/week_starts_sunday.php](endpoints/settings/week_starts_sunday.php)
- [endpoints/subscription/exportcalendar.php](endpoints/subscription/exportcalendar.php)
- [endpoints/subscription/getcalendar.php](endpoints/subscription/getcalendar.php)
- [images/siteicons/svg/export_ical.php](images/siteicons/svg/export_ical.php)
- [includes/oidc/oidc_create_user.php](includes/oidc/oidc_create_user.php)
- [migrations/000048.php](migrations/000048.php)
- [scripts/calendar.js](scripts/calendar.js)

</details>



## Purpose and Scope

The Calendar View in Wallos provides a monthly visualization of subscription payments, allowing users to see when their subscriptions are due throughout each month. This view helps with financial planning and ensures no payments are missed. This page documents the Calendar View system, including its components, implementation in `calendar.php`, client-side interactions in `scripts/calendar.js`, and the iCalendar (iCal) export mechanisms.

## Calendar View Architecture

The Calendar View integrates with the core subscription system to display recurring payments in a calendar format. It processes subscription data and calculates which payments are due on each day of the selected month.

### System Entity Map

The following diagram maps natural language concepts to the specific code entities and files that implement them.

```mermaid
graph TD
    subgraph "User Interface Space"
        UI_Page["Calendar Page"] -- implemented by --> calendar_php["calendar.php"]
        UI_Logic["Client-side Logic"] -- implemented by --> calendar_js["scripts/calendar.js"]
    end
    
    subgraph "API & Export Space"
        iCal_Feed["iCal Feed API"] -- implemented by --> get_ical_feed["api/subscriptions/get_ical_feed.php"]
        Single_Export["Single Sub Export"] -- implemented by --> exportcalendar_php["endpoints/subscription/exportcalendar.php"]
    end
    
    subgraph "Data Space"
        DB_Subs["subscriptions table"] -- queried by --> calendar_php
        DB_User["user table"] -- queried by --> calendar_php
        DB_Settings["settings table"] -- "week_starts_sunday" --> calendar_php
    end

    calendar_php -- "fetches data via" --> DB_Subs
    calendar_js -- "calls" --> exportcalendar_php
    calendar_js -- "generates link to" --> get_ical_feed
```

Sources: [calendar.php:1-30](), [scripts/calendar.js:1-50](), [api/subscriptions/get_ical_feed.php:1-11]()

## Subscription Payment Date Calculation

The Calendar View uses an algorithm to determine which subscriptions are due on each day of the month. This is necessary because the database only stores the `next_payment` date [api/subscriptions/get_monthly_cost.php:117]().

### Calculation Logic Flow

```mermaid
flowchart TD
    subgraph "Calculation Loop (calendar.php)"
        Start["For each Subscription"] --> GetData["Get next_payment, cycle, frequency"]
        GetData --> CalcIncrement["Determine increment string via cycle switch"]
        CalcIncrement --> FindStart["Find first payment date of month (backwards iteration)"]
        FindStart --> CalcDates["Iterate forward through month using increment"]
        CalcDates --> MatchDay["If date matches calendar day, registerPayment()"]
    end

    subgraph "Cycle Mapping"
        C1["Cycle 1: days"]
        C2["Cycle 2: weeks"]
        C3["Cycle 3: months"]
        C4["Cycle 4: years"]
    end

    CalcIncrement -.-> C1
    CalcIncrement -.-> C2
    CalcIncrement -.-> C3
    CalcIncrement -.-> C4
```

The code calculates the monthly cost and payment occurrences by identifying the start of the month and moving backwards from the `next_payment` date until it finds the first occurrence in or before the target month [api/subscriptions/get_monthly_cost.php:140-146](). It then iterates forward using the `incrementString` (e.g., `+1 months`) to find all instances within the displayed month [api/subscriptions/get_monthly_cost.php:149-158](). In `calendar.php`, the `$registerPayment` closure handles the projection of these occurrences into the `$paymentsByDay` array [calendar.php:193-195]().

Sources: [api/subscriptions/get_monthly_cost.php:116-163](), [calendar.php:189-195]()

## iCalendar (iCal) Integration

Wallos supports two types of iCalendar integration: a live feed for all active subscriptions and a one-time export for individual subscriptions.

### iCal Feed API (`get_ical_feed.php`)
This endpoint allows external calendar applications (like Google Calendar or Outlook) to subscribe to Wallos data.
- **Authentication**: Requires an `api_key` or `apiKey` via GET or POST [api/subscriptions/get_ical_feed.php:19-21]().
- **Currency Conversion**: Optional `convert_currency` parameter to normalize costs to the user's main currency [api/subscriptions/get_ical_feed.php:143-147]().
- **Data Flow**: Fetches all active subscriptions [api/subscriptions/get_ical_feed.php:115](), joins data for categories, payment methods, and household members [api/subscriptions/get_ical_feed.php:149-151](), and outputs a `text/calendar` stream [api/subscriptions/get_ical_feed.php:159-160]().

### Single Subscription Export
Users can export a specific subscription's next payment date as a `.ics` file.
1. The request hits `endpoints/subscription/exportcalendar.php` [endpoints/subscription/exportcalendar.php:12-15]().
2. The server generates a `VCALENDAR` string containing a `VEVENT` with a `VALARM` reminder based on the subscription's `notify_days_before` or the global default [endpoints/subscription/exportcalendar.php:44-72]().
3. The response returns a JSON object containing the `ics` content [endpoints/subscription/exportcalendar.php:74-78]().

Sources: [api/subscriptions/get_ical_feed.php:1-178](), [endpoints/subscription/exportcalendar.php:1-85]()

## Month Navigation and Settings

Navigation is handled client-side via `scripts/calendar.js` and server-side via GET parameters in `calendar.php`.

| Function / Logic | File | Description |
| :--- | :--- | :--- |
| `nextMonth()` | `scripts/calendar.js` | Increments month; if > 12, resets to 1 and increments year [scripts/calendar.js:1-9](). |
| `prevMonth()` | `scripts/calendar.js` | Decrements month; if < 1, resets to 12 and decrements year [scripts/calendar.js:11-19](). |
| `currentMoth()` | `scripts/calendar.js` | Redirects to `calendar.php` without parameters to show today's month [scripts/calendar.js:21-23](). |
| PHP Validation | `calendar.php` | Validates `$_GET['month']` and `$_GET['year']`. Prevents viewing past months by defaulting to current month if selected date is in the past [calendar.php:33-56](). |
| `week_starts_sunday` | `calendar.php` | Checks user settings to determine if the calendar grid should start on Sunday or Monday [calendar.php:99-120](). |

Sources: [scripts/calendar.js:1-23](), [calendar.php:33-56](), [calendar.php:99-120](), [migrations/000048.php:8-10]()

## Financial Calculations and Currency

The Calendar View performs real-time currency conversion to show the total cost for the month in the user's main currency.

- **Main Currency Resolution**: The system identifies the user's main currency code by joining the `user` and `currencies` tables [calendar.php:88-96]().
- **Conversion Logic**: If a subscription uses a different currency, `getPriceConverted()` is called [calendar.php:4-19](). It retrieves the exchange rate for the specific currency and divides the price by that rate [calendar.php:16-17]().
- **Error Handling**: If multiple currencies are in use but no Fixer API key is configured, the `showCantConverErrorMessage` flag is set to true [calendar.php:76-85]().

Sources: [calendar.php:4-19](), [calendar.php:76-96](), [api/subscriptions/get_monthly_cost.php:101-113]()

## Budget Integration

The calendar tracks monthly spending against a user-defined budget.
- **Budget Retrieval**: The user's budget is fetched directly from the `user` table [calendar.php:22-27]().
- **Calculation**: As payments are registered for the month, they are added to `$totalCostThisMonth` [calendar.php:196]().
- **OIDC Default**: For users created via OIDC, the budget defaults to 0 [includes/oidc/oidc_create_user.php:12]().

Sources: [calendar.php:22-27](), [calendar.php:196](), [includes/oidc/oidc_create_user.php:12-27]()

---

# Page: Statistics & Reports

# Statistics & Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [includes/stats_calculations.php](includes/stats_calculations.php)
- [index.php](index.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [scripts/stats.js](scripts/stats.js)
- [stats.php](stats.php)

</details>



This page provides technical documentation on the Statistics & Reports functionality within Wallos, which enables users to view comprehensive data about their subscription costs, trends, and breakdowns. This system focuses on aggregating and visualizing subscription data to help users track spending patterns and make informed decisions.

## Overview

The Statistics & Reports feature serves as the analytical engine of Wallos, transforming raw subscription data into actionable insights. It calculates key metrics such as monthly/yearly costs, subscription counts, budget utilization, and savings from inactive subscriptions, displaying them through both numerical statistics and graphical visualizations.

Sources: [stats.php:1-35](), [includes/stats_calculations.php:1-21]()

## System Architecture

The following diagram maps the Statistics functionality to the specific code entities responsible for data processing and display. Wallos uses ApexCharts (referenced as `ApexCharts` in `scripts/stats.js`) for rendering visualizations.

```mermaid
flowchart TD
    subgraph "Presentation Layer"
        StatsPage["stats.php"]
        Dashboard["index.php"]
        ApexJS["scripts/stats.js (ApexCharts)"]
    end
    
    subgraph "Logic & Calculation Layer"
        CalcEngine["includes/stats_calculations.php"]
        ExtraCalc["includes/stats_extra_calculations.php"]
        SubUtils["includes/list_subscriptions.php"]
        CurrFormat["includes/currency_formatter.php"]
    end
    
    subgraph "Data & Persistence"
        SQLite[("SQLite DB")]
        TableSubs["subscriptions table"]
        TableCurr["currencies table"]
        TableHist["total_yearly_cost table"]
    end

    StatsPage --> CalcEngine
    StatsPage --> ExtraCalc
    Dashboard --> CalcEngine
    CalcEngine --> SubUtils
    SubUtils --> CurrFormat
    
    CalcEngine -- "SELECT" --> TableSubs
    SubUtils -- "SELECT" --> TableCurr
    StatsPage -- "SELECT" --> TableHist
    
    StatsPage -- "DataPoints" --> ApexJS
```

Sources: [stats.php:16-18](), [index.php:93-94](), [includes/stats_calculations.php:118-120](), [scripts/stats.js:34-36]()

## Data Processing Flow

The system calculates statistics by iterating through the user's subscriptions and normalizing costs into the user's `main_currency`.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Stats as "stats.php"
    participant Calc as "includes/stats_calculations.php"
    participant Utils as "includes/list_subscriptions.php"
    participant DB as "SQLite"
    
    User->>Stats: Request Statistics
    Stats->>DB: Query main_currency [stats.php:7-15]
    Stats->>Calc: Include calculations
    Calc->>DB: Fetch categories, members, payment methods [stats_calculations.php:41-81]
    Calc->>DB: Fetch subscriptions (filtered) [stats_calculations.php:119-167]
    
    loop Each Subscription
        Calc->>Calc: getPricePerMonth(cycle, frequency, price)
        Calc->>Calc: getPriceConverted(price, currency, DB, userId)
        Calc->>Calc: Aggregate Totals
    end
    
    Stats->>User: Render Stats & Charts
```

Sources: [stats.php:6-16](), [includes/stats_calculations.php:4-22](), [includes/stats_calculations.php:24-39](), [includes/stats_calculations.php:118-190]()

## Key Components and Functions

### Core Statistical Functions

The Statistics system relies on utility functions to normalize different billing cycles into a standard monthly metric. These functions exist in both `includes/list_subscriptions.php` and `includes/stats_calculations.php`.

| Function | Purpose | Source |
|----------|---------|--------|
| `getPricePerMonth($cycle, $freq, $price)` | Normalizes Daily (1), Weekly (2), Monthly (3), or Yearly (4) costs to a 30-day month. | [includes/list_subscriptions.php:64-82]() |
| `getPriceConverted($price, $curr, $db, $userId)` | Divides price by the stored `rate` in the `currencies` table for a specific user. | [includes/stats_calculations.php:24-39]() |
| `getSubscriptionProgress(...)` | Calculates percentage of time elapsed in the current billing cycle. | [includes/list_subscriptions.php:21-62]() |
| `formatPrice($price, $code, $currencies)` | Uses `CurrencyFormatter` to display localized currency strings and symbols. | [includes/list_subscriptions.php:101-120]() |

Sources: [includes/list_subscriptions.php:21-120](), [includes/stats_calculations.php:4-39]()

### Main Statistical Calculations

The system calculates several metrics used in both the main dashboard and the dedicated statistics page:

*   **Active vs Inactive**: Counts based on the `inactive` boolean. [includes/stats_calculations.php:108-109]()
*   **Total Monthly/Yearly Cost**: Sum of all recurring subscriptions (where `cycle != 5`) after currency conversion. [includes/stats_calculations.php:114-115]()
*   **Amount Due**: Sum of subscriptions where the `next_payment` falls within the current month. [includes/stats_calculations.php:113]()
*   **Filtering Context**: The system generates a subtitle `statsSubtitle` based on active filters. [includes/stats_calculations.php:161]()

Sources: [includes/stats_calculations.php:108-116](), [includes/stats_calculations.php:161]()

## Filtering Capabilities

Users can slice statistics using URL parameters (`member`, `category`, `payment`). The `stats_calculations.php` script dynamically builds the SQL query based on these `$_GET` inputs.

*   **Member Filtering**: Filters by `payer_user_id` using an `IN` clause. [includes/stats_calculations.php:123-131]()
*   **Category Filtering**: Filters by `category_id` using an `IN` clause. [includes/stats_calculations.php:133-141]()
*   **Payment Method Filtering**: Filters by `payment_method_id` using an `IN` clause. [includes/stats_calculations.php:143-151]()

The UI handles these filters via the filter menu in `stats.php`, which provides interactive items for selection. [stats.php:38-138]()

Sources: [includes/stats_calculations.php:123-151](), [stats.php:38-138]()

## Visual Reports (ApexCharts Integration)

Wallos uses **ApexCharts** to render visualizations. Data is passed from PHP to JavaScript as JSON objects. The frontend logic is encapsulated in `scripts/stats.js`.

1.  **Donut Charts**: Used for Category, Member, and Payment Method splits. These use the `loadGraph` function which supports toggling series via a custom legend. [scripts/stats.js:13-71]()
2.  **Area Charts**: Used for Cost Trends over time. The `loadLineGraph` function automatically identifies 12-month highs and lows to add discrete markers. [scripts/stats.js:73-131]()
3.  **Bar Charts**: Used for histograms and yearly comparisons. The `loadBarGraph` function supports an optional `thresholdLine` for budget visualization. [scripts/stats.js:133-160]()

Chart themes (colors, fonts, and dark mode support) are dynamically resolved via the `_chartTheme()` function which reads CSS variables like `--main-color` and `--text-color`. [scripts/stats.js:3-11]()

Sources: [scripts/stats.js:1-160](), [stats.php:144-182]()

## Budget Analysis

The system supports budget tracking for both standard monthly cycles and custom periods.

*   **Budget Progress**: Visualized via a progress bar in the UI. [stats.php:451-474]()
*   **Vs Budget Graph**: A bar chart comparing actual spending against the defined budget threshold. [stats.php:544-554]()
*   **Calculations**: The logic is supported by `includes/budget_period_calculations.php`. [includes/stats_calculations.php:2]()

Sources: [stats.php:451-474](), [stats.php:544-554](), [includes/stats_calculations.php:2]()

## Currency & Exchange Rates

Multi-currency support is handled by the `currencies` table, which stores exchange rates relative to a base.

*   **Conversion Logic**: The system retrieves the rate for the specific currency and user to calculate the base value: `price / fromRate`. [includes/stats_calculations.php:36-37]()
*   **Main Currency**: The user's `main_currency` preference is fetched from the `user` table to determine the primary display unit for statistics. [stats.php:7-15]()

Sources: [includes/stats_calculations.php:24-39](), [stats.php:7-15]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/icon/apple-touch-icon-152.png](images/icon/apple-touch-icon-152.png)
- [images/icon/apple-touch-icon-180.png](images/icon/apple-touch-icon-180.png)
- [images/icon/apple-touch-icon.png](images/icon/apple-touch-icon.png)
- [images/siteicons/pwa/calendar.png](images/siteicons/pwa/calendar.png)
- [includes/header.php](includes/header.php)
- [includes/version.php](includes/version.php)
- [login.php](login.php)
- [manifest.json](manifest.json)
- [service-worker.js](service-worker.js)
- [styles/styles.css](styles/styles.css)

</details>



This page provides a high-level overview of the Wallos frontend architecture. Wallos is designed as a responsive, themeable web application with Progressive Web App (PWA) capabilities, ensuring a consistent experience across desktop and mobile devices.

## UI Architecture Overview

The Wallos interface is rendered server-side using PHP, with dynamic interactions handled by vanilla JavaScript and styled via a comprehensive CSS system. The architecture prioritizes performance through PWA caching and accessibility through a responsive design.

```mermaid
graph TD
    subgraph "Client Layer"
        Browser["User Browser"]
        SW["service-worker.js"]
    end

    subgraph "Code Entity Space: Frontend"
        CSS["styles/styles.css"]
        ThemeJS["scripts/theme.js"]
        CommonJS["scripts/common.js"]
        MainCSS["styles/theme.css"]
    end

    subgraph "Code Entity Space: Backend"
        Header["includes/header.php"]
        Login["login.php"]
        Dashboard["index.php"]
    end

    Browser --> Header
    Header --> CSS
    Header --> MainCSS
    Header --> ThemeJS
    Header --> CommonJS
    SW -.-> |"Intercepts"| Browser
    Header --> Dashboard
    Login --> Header
```

Sources: [includes/header.php:1-118](), [service-worker.js:1-197]()

## Progressive Web App (PWA)

Wallos functions as a Progressive Web App, allowing it to be installed on mobile devices and providing limited offline capabilities. The core of this functionality resides in the service worker and the web app manifest.

*   **Manifest**: Defines the app's identity, including icons, start URL, and display mode [manifest.json:1-126]().
*   **Service Worker**: Manages three distinct caches: `STATIC_CACHE` for core assets, `PAGES_CACHE` for pre-fetched PHP pages, and `LOGOS_CACHE` for subscription icons [service-worker.js:1-3]().
*   **Offline Support**: Uses a fetch event handler to serve cached content when the network is unavailable [service-worker.js:199-234]().
*   **Prefetching**: The app initiates a prefetch of key pages (Dashboard, Subscriptions, Stats, etc.) via `postMessage` to the service worker once the user session is active [includes/header.php:155-162](), [service-worker.js:154-164]().

For technical details on the caching strategy and installation, see **[Progressive Web App](#4.1)**.

Sources: [service-worker.js:1-234](), [manifest.json:1-126](), [includes/header.php:155-162]()

## Styling & Theming

The styling system is built around CSS variables, enabling real-time theme switching and deep customization.

*   **Theme Modes**: Supports `light`, `dark`, and `automatic` (system preference) modes [includes/header.php:26-29]().
*   **Color Themes**: Provides several presets (blue, red, green, yellow, purple) and supports user-defined custom colors [includes/header.php:36-39](), [includes/header.php:119-151]().
*   **Responsive Design**: Utilizes a mobile-first approach with breakpoints at `768px` to toggle between desktop headers and mobile navigation bars [styles/styles.css:17-21](), [styles/styles.css:92-101]().
*   **Typography**: The application primarily uses the `Barlow` font family for a modern, clean look [styles/styles.css:6-11](), [styles/styles.css:23-29]().

```mermaid
graph LR
    subgraph "Natural Language: Theme Settings"
        T1["Dark Mode"]
        T2["Accent Color"]
        T3["Custom CSS"]
    end

    subgraph "Code Entity: CSS Implementation"
        V1["styles/dark-theme.css"]
        V2[":root { --main-color }"]
        V3["$settings['customCss']"]
    end

    T1 --> V1
    T2 --> V2
    T3 --> V3
```

For information on CSS variables, specific breakpoints, and custom theme implementation, see **[Styling & Theming](#4.2)**.

Sources: [includes/header.php:81-151](), [styles/styles.css:1-101](), [styles/styles.css:6-29]()

## Key UI Components

| Component | Description | Primary Files |
| :--- | :--- | :--- |
| **Header** | Handles global navigation, user dropdown, and logo rendering. | [includes/header.php:165-248]() |
| **Mobile Nav** | A bottom navigation bar optimized for touch targets on mobile devices. | [styles/styles.css:17-21](), [includes/header.php:78]() |
| **Dropdowns** | Interactive menus for user settings and navigation, with mobile-specific overrides. | [styles/styles.css:153-252]() |
| **Buttons** | Standardized `.button` and `.button-secondary` classes with hover transitions. | [styles/styles.css:287-332]() |
| **Password Fields** | Custom input wrapper with visibility toggling. | [styles/styles.css:333-362](), [scripts/password-toggle.js:1-40]() |
| **Error Boxes** | Standardized feedback for validation or system errors. | [styles/styles.css:69-88]() |

Sources: [includes/header.php:78-248](), [styles/styles.css:17-362](), [scripts/password-toggle.js:1-40]()

---

# Page: Progressive Web App

# Progressive Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/icon/apple-touch-icon-152.png](images/icon/apple-touch-icon-152.png)
- [images/icon/apple-touch-icon-180.png](images/icon/apple-touch-icon-180.png)
- [images/icon/apple-touch-icon.png](images/icon/apple-touch-icon.png)
- [images/siteicons/pwa/calendar.png](images/siteicons/pwa/calendar.png)
- [includes/header.php](includes/header.php)
- [login.php](login.php)
- [manifest.json](manifest.json)
- [screenshots/wallos-dashboard-mobile-dark.png](screenshots/wallos-dashboard-mobile-dark.png)
- [screenshots/wallos-dashboard-mobile-light.png](screenshots/wallos-dashboard-mobile-light.png)
- [screenshots/wallos-subscriptions-dark.png](screenshots/wallos-subscriptions-dark.png)
- [screenshots/wallos-subscriptions-light.png](screenshots/wallos-subscriptions-light.png)
- [screenshots/wallos-subscriptions-mobile-dark.png](screenshots/wallos-subscriptions-mobile-dark.png)
- [screenshots/wallos-subscriptions-mobile-light.png](screenshots/wallos-subscriptions-mobile-light.png)
- [service-worker.js](service-worker.js)

</details>



Wallos functions as a Progressive Web App (PWA), providing a native-like experience on mobile and desktop devices. This implementation includes offline capabilities, background caching strategies, and deep integration with the device's home screen via a manifest file.

## PWA Architecture

The PWA functionality is powered by a Service Worker that intercepts network requests and a JSON manifest that defines application metadata.

```mermaid
graph TD
    subgraph "Code Entity Space"
        H["includes/header.php"]
        SW["service-worker.js"]
        M["manifest.json"]
        A["scripts/all.js"]
    end

    subgraph "Natural Language Space"
        Install["PWA Installation"]
        Cache["Caching Strategy"]
        Offline["Offline Support"]
    end

    H -- "Links" --> M
    H -- "Injects" --> A
    A -- "Registers" --> SW
    SW -- "Implements" --> Cache
    SW -- "Enables" --> Offline
    M -- "Configures" --> Install
```

Sources: [includes/header.php:94-105](), [service-worker.js:1-3]()

## Service Worker & Caching Strategy

The service worker (`service-worker.js`) manages three distinct cache buckets to balance performance and data freshness.

### Cache Types
Wallos utilizes three specific constants for versioned caching:
1.  `STATIC_CACHE`: Stores core UI assets like CSS, JS, and fonts [service-worker.js:1]().
2.  `PAGES_CACHE`: Stores the main application PHP pages [service-worker.js:2]().
3.  `LOGOS_CACHE`: Stores uploaded subscription and payment method logos [service-worker.js:3]().

### Caching Logic
The service worker employs different strategies based on the resource type:

| Resource Type | Strategy | Implementation |
| :--- | :--- | :--- |
| **Static Assets** | Pre-cache | Cached during the `install` event from the `staticAssets` array [service-worker.js:5-152](), [service-worker.js:167-180](). |
| **App Pages** | Network-first | Prefetched after login via `postMessage` using `pagesToPrefetch` [service-worker.js:154-164](), [service-worker.js:197-203](). |
| **Logos** | Cache-first | Intercepted in `fetch` event if path contains `images/uploads` (Logic omitted in snippet but referenced by `LOGOS_CACHE`) [service-worker.js:3](). |

```mermaid
sequenceDiagram
    participant Browser
    participant SW as service-worker.js
    participant Cache as Cache Storage
    participant Server

    Browser->>SW: Fetch Request (GET)
    alt is Static Asset
        SW->>Cache: Match STATIC_CACHE
        Cache-->>SW: Return Asset
        SW-->>Browser: Display Asset
    else is App Page
        SW->>Server: Fetch from Network
        alt Network Success
            Server-->>SW: 200 OK
            SW->>Cache: Update PAGES_CACHE
            SW-->>Browser: Display Page
        else Network Failure (Offline)
            SW->>Cache: Match PAGES_CACHE
            Cache-->>SW: Return Offline Page
            SW-->>Browser: Display Cached Content
        end
    end
```

Sources: [service-worker.js:1-180](), [includes/header.php:155-161]()

## Manifest and Installation

The `manifest.json` file provides the metadata required for the browser to trigger an installation prompt and define the app's behavior in "standalone" mode.

### Key Manifest Properties
- **Display**: Set to `standalone` to hide browser UI elements [manifest.json:118]().
- **Shortcuts**: Provides quick access to Dashboard, Subscriptions, Calendar, and Stats from the app icon [manifest.json:30-103]().
- **Icons**: Includes maskable icons for Android and standard icons for iOS [manifest.json:4-27]().
- **Screenshots**: Defines desktop and mobile previews for app stores/installers [manifest.json:104-116]().

### Integration in Header
The application links the manifest and sets the `theme-color` dynamically based on the user's selected theme (Light/Dark) to ensure the device status bar matches the app UI.

- **Theme Color**: Dynamic assignment based on `$theme`. Light uses `#FFFFFF`, while dark (and others) uses `#12151C` [includes/header.php:88]().
- **Manifest Link**: Included with `crossorigin="use-credentials"` to allow authenticated requests [includes/header.php:94]().
- **iOS Support**: Specific `apple-touch-icon` links are provided for various sizes [includes/header.php:91-93]().

Sources: [manifest.json:1-126](), [includes/header.php:83-94]()

## Offline Capabilities

Wallos is designed to remain partially functional without an active internet connection.

1.  **Page Prefetching**: Upon detection of a service worker controller, `includes/header.php` sends a `PREFETCH_PAGES` message to the service worker [includes/header.php:156-161](). This triggers the service worker to download and cache the core application pages defined in `pagesToPrefetch` [service-worker.js:154-164]().
2.  **Asset Persistence**: All CSS (including themes like `dark-theme.css` and color variants), JS libraries (ApexCharts, Sortable.js), and webfonts are stored in `STATIC_CACHE` during installation [service-worker.js:5-152]().
3.  **Logo Availability**: The `LOGOS_CACHE` is initialized to store subscription and payment method icons, ensuring they are available even when the server is unreachable [service-worker.js:3]().

### Limitations
- **POST Requests**: The PWA logic focuses on caching `GET` requests for viewing data. Actions that modify data (adding/editing subscriptions) typically require an active connection.
- **Cache Cleanup**: The `activate` event in the service worker ensures that only the current versions of `STATIC_CACHE`, `PAGES_CACHE`, and `LOGOS_CACHE` are retained, deleting legacy caches [service-worker.js:183-194]().

Sources: [service-worker.js:1-194](), [includes/header.php:155-162]()

---

# Page: Styling & Theming

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/settings/colortheme.php](endpoints/settings/colortheme.php)
- [endpoints/settings/convert_currency.php](endpoints/settings/convert_currency.php)
- [endpoints/settings/customtheme.php](endpoints/settings/customtheme.php)
- [endpoints/settings/hide_disabled.php](endpoints/settings/hide_disabled.php)
- [endpoints/settings/monthly_price.php](endpoints/settings/monthly_price.php)
- [endpoints/settings/remove_background.php](endpoints/settings/remove_background.php)
- [endpoints/settings/theme.php](endpoints/settings/theme.php)
- [includes/version.php](includes/version.php)
- [styles/dark-theme.css](styles/dark-theme.css)
- [styles/login.css](styles/login.css)
- [styles/styles.css](styles/styles.css)

</details>



This documentation covers the styling and theming system in Wallos, explaining how the application's visual appearance is managed through CSS variables, theme settings, and customization options.

## Theme System Architecture

The Wallos styling system is built around CSS variables (custom properties) that define the color scheme and visual aspects of the application. This approach provides a centralized way to manage the application's appearance across light and dark modes.

### Code Entity Mapping
The following diagram bridges natural language theme concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L["Light Mode"]
        D["Dark Mode"]
        CC["Custom Colors"]
        BF["Typography"]
    end

    subgraph "Code Entity Space"
        styles_css["styles/styles.css"]
        dark_theme_css["styles/dark-theme.css"]
        endpoint_theme["endpoints/settings/theme.php"]
        endpoint_custom["endpoints/settings/customtheme.php"]
        font_barlow["Barlow Font"]
    end

    L -- "Default styles" --> styles_css
    D -- "Overrides :root vars" --> dark_theme_css
    D -- "Update settings table" --> endpoint_theme
    CC -- "Saves to custom_colors table" --> endpoint_custom
    BF -- "Primary font-family" --> styles_css
```
Sources: [styles/styles.css:1-11](), [styles/dark-theme.css:1-30](), [endpoints/settings/theme.php:1-32](), [endpoints/settings/customtheme.php:1-48]()

## Theme Implementation

### CSS Variables and Global Styles
The core of the application's look is defined in `styles/styles.css`. It sets the primary font to **Barlow** and establishes layout variables.

- **Font Family**: Wallos uses `Barlow, 'Helvetica Neue', Helvetica, sans-serif` globally for the body and form elements [styles/styles.css:5-11](), [styles/styles.css:23-29]().
- **Root Variables**: The `:root` selector initializes layout variables like `--logo-flex-basis` [styles/styles.css:1-3]().

### Dark Theme
Dark mode is implemented by overriding standard color variables with darker variants in `styles/dark-theme.css`. When enabled, the following variables are redefined:
- `--background-color`: `#0F1218` [styles/dark-theme.css:2]()
- `--box-background-color`: `#171B23` [styles/dark-theme.css:4]()
- `--text-color`: `#E4E8F1` [styles/dark-theme.css:10]()
- `--input-background-color`: `#1F2530` [styles/dark-theme.css:14]()
- `--surface-hover`: `#1F2530` [styles/dark-theme.css:22]()

The dark theme also applies specific adjustments to components like the avatar selection [styles/dark-theme.css:98-114](), mobile navigation icons [styles/dark-theme.css:204-216](), and select input SVG backgrounds [styles/dark-theme.css:181-183]().

### Color Themes and Custom Colors
Users can select predefined colors or define their own hex codes.
- **Predefined**: Managed via `endpoints/settings/colortheme.php`, which validates against an allowed list (`blue`, `red`, `green`, `yellow`, `purple`) before updating the `settings` table [endpoints/settings/colortheme.php:10-34]().
- **Custom**: Managed via `endpoints/settings/customtheme.php`. This endpoint validates hex formats (e.g., `#RRGGBB`) for `main_color`, `accent_color`, and `hover_color` [endpoints/settings/customtheme.php:9-19](). It ensures `main_color` and `accent_color` are not identical before storing them in the `custom_colors` table [endpoints/settings/customtheme.php:21-36]().

Sources: [styles/dark-theme.css:1-30](), [endpoints/settings/colortheme.php:10-18](), [endpoints/settings/customtheme.php:14-36]()

## Responsive Design & Breakpoints

Wallos uses a mobile-first approach with a primary breakpoint at **768px**.

| Breakpoint | Target | Key Style Changes |
|------------|--------|-------------------|
| `max-width: 768px` | Mobile Navigation | `margin-bottom` added to main to accommodate bottom bar [styles/styles.css:17-21](). |
| `max-width: 768px` | Login Page | Container borders and background-color are removed for a flat mobile look [styles/login.css:41-47](). |
| `max-width: 768px` | Settings | Adjusts padding for `.contain.settings` and shrinks `.header-subtitle` [styles/styles.css:109-118](). |
| `max-width: 768px` | Actions | `.main-actions` switches to `column-reverse` to put primary actions within thumb reach [styles/styles.css:280-285](). |

### Layout Components
- **.contain**: Centers content with a `max-width` of `970px` [styles/styles.css:62-67]().
- **.split-header**: A flexbox container for titles and actions, ensuring space-between alignment [styles/styles.css:89-95]().
- **Header**: Uses `sticky` positioning and a `backdrop-filter` for a modern glassmorphism effect [styles/styles.css:121-128]().

Sources: [styles/styles.css:17-21](), [styles/styles.css:62-67](), [styles/styles.css:121-128](), [styles/login.css:41-47]()

## Login Page Styles

The login page uses a dedicated stylesheet, `styles/login.css`, to maintain a clean interface distinct from the main dashboard.

- **Container**: The login box is centered using Flexbox on the `.content` class [styles/login.css:19-27]().
- **Form Elements**: Inputs and buttons are styled with a standard `15px` padding and `10px` border-radius [styles/login.css:113-124]().
- **Interactive States**: Inputs use a `box-shadow` focus ring based on the user's `main-color` [styles/login.css:142-148]().
- **Toggle Switches**: Checkboxes are transformed into toggle switches using CSS `:before` and `:after` pseudo-elements on the labels [styles/login.css:233-281]().

Sources: [styles/login.css:19-27](), [styles/login.css:113-124](), [styles/login.css:142-148](), [styles/login.css:233-281]()

## Data Flow for Theme Updates

When a user changes a theme setting, the frontend communicates with specific PHP endpoints to persist the change in the SQLite database.

```mermaid
sequenceDiagram
    participant UI as "Settings UI (JS)"
    participant EP as "PHP Endpoint"
    participant DB as "SQLite Database"

    UI->>EP: POST JSON {theme: 1}
    Note over EP: endpoints/settings/theme.php
    EP->>EP: Validate theme (0, 1, or 2)
    EP->>DB: UPDATE settings SET dark_theme = :theme
    DB-->>EP: Success
    EP-->>UI: {"success": true}
```

### Key Theme Endpoints
- **Theme Mode**: `endpoints/settings/theme.php` handles Light (0), Dark (1), and Auto (2) [endpoints/settings/theme.php:8-16]().
- **Color Theme**: `endpoints/settings/colortheme.php` handles predefined colors [endpoints/settings/colortheme.php:10-18]().
- **Custom Colors**: `endpoints/settings/customtheme.php` handles user-defined hex codes [endpoints/settings/customtheme.php:9-19]().
- **Display Preferences**: Various endpoints handle boolean UI toggles:
    - `monthly_price.php`: Toggles monthly price display [endpoints/settings/monthly_price.php:9-17]().
    - `hide_disabled.php`: Toggles visibility of inactive subscriptions [endpoints/settings/hide_disabled.php:8-16]().
    - `convert_currency.php`: Toggles currency conversion features [endpoints/settings/convert_currency.php:8-16]().
    - `remove_background.php`: Toggles subscription logo backgrounds [endpoints/settings/remove_background.php:8-16]().

Sources: [endpoints/settings/theme.php:8-16](), [endpoints/settings/colortheme.php:10-18](), [endpoints/settings/monthly_price.php:9-17](), [endpoints/settings/hide_disabled.php:8-16](), [endpoints/settings/convert_currency.php:8-16]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/i18n/ar.php](includes/i18n/ar.php)
- [includes/i18n/de.php](includes/i18n/de.php)
- [includes/i18n/en.php](includes/i18n/en.php)
- [includes/i18n/languages.php](includes/i18n/languages.php)
- [scripts/i18n/ar.js](scripts/i18n/ar.js)
- [scripts/i18n/hu.js](scripts/i18n/hu.js)
- [scripts/i18n/ro.js](scripts/i18n/ro.js)

</details>



This document describes the internationalization (I18N) system in Wallos, which enables the application to support multiple languages. For information about specific translation implementations, see [Server-side Translations](#5.1) and [Client-side Translations](#5.2).

## Overview

The Wallos internationalization system is designed to support a wide range of languages through a dual-layer implementation:

1.  **Server-side translations**: Using PHP associative arrays for content rendered on the server.
2.  **Client-side translations**: Using JavaScript objects for dynamic content handled in the browser, such as toast notifications and confirmation dialogs.

This approach ensures that all text elements throughout the application can be presented in the user's preferred language regardless of where the content is generated.

### System Architecture

The following diagram illustrates the relationship between the language configuration, the selection logic, and the localized resources.

```mermaid
graph TD
    subgraph "Internationalization System"
        direction TB
        I18N["I18N System"] --> Server["Server-side I18N"]
        I18N --> Client["Client-side I18N"]
        
        Server --> PHPArrays["PHP $i18n Arrays"]
        Client --> JSObjects["JavaScript i18n Objects"]
        
        PHPArrays --> LangConfig["languages.php"]
        PHPArrays --> ServerLangFiles["Language Files<br>(en.php, de.php, ar.php, etc.)"]
        
        JSObjects --> ClientLangFiles["JS Language Files<br>(ro.js, hu.js, ar.js, etc.)"]
        
        LangConfig --> LangSelection["getlang.php<br>Language Selection"]
        
        LangSelection --> Cookie["$_COOKIE['language']"]
        LangSelection --> Fallback["English (en) Fallback"]
    end
    
    User((User)) --> Cookie
    WebUI["Web Interface"] --> I18N
    I18N --> WebUI
```

Sources: [includes/i18n/languages.php:3-34](), [includes/i18n/en.php:3-200](), [scripts/i18n/ar.js:1-53]()

## Supported Languages

Wallos supports over 30 languages. All supported languages are defined in `languages.php` with their display name and text direction (LTR or RTL).

| Language Code | Language Name | Direction |
| :--- | :--- | :--- |
| `en` | English | ltr |
| `ar` | العربية | rtl |
| `de` | Deutsch | ltr |
| `es` | Español | ltr |
| `fr` | Français | ltr |
| `ja` | 日本語 | ltr |
| `ru` | Русский | ltr |
| `zh_cn` | 简体中文 | ltr |

The system also includes a migration path and correction mapping for language codes in the `$langname_corrections` array, such as correcting legacy `jp` to the standard ISO code `ja`.

Sources: [includes/i18n/languages.php:3-38]()

## Translation Flow

The translation process follows a standardized path from keys to translated text, depending on the execution context:

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant GL as "getlang.php"
    participant PHP as "Server-side (PHP)"
    participant JS as "Client-side (JS)"
    
    UI->>GL: Request page with Language Cookie
    GL->>GL: Resolve $lang (checks corrections)
    
    alt Server Rendering
        PHP->>PHP: Load includes/i18n/{$lang}.php
        PHP->>PHP: translate(key, $i18n)
        PHP-->>UI: HTML with translated strings
    else Client Interaction
        UI->>JS: Load scripts/i18n/{$lang}.js
        JS->>JS: Access i18n[key]
        JS-->>UI: Update DOM/Toasts
    end
```

Sources: [includes/i18n/languages.php:35-38]()

## Server-side Translations

Server-side translations are implemented using PHP associative arrays named `$i18n` stored in language-specific files within `includes/i18n/`. Each language file contains the same set of keys to maintain consistency across the UI.

### Translation Logic
The translation system utilizes a fallback mechanism. If a key is missing in the user's selected language file, the system is designed to fall back to the English (`en.php`) version to ensure the UI remains functional.

For details, see [Server-side Translations](#5.1).

Sources: [includes/i18n/en.php:3-100](), [includes/i18n/de.php:3-100]()

## Client-side Translations

Client-side translations use JavaScript objects to provide translations for dynamic content. These are essential for interactive elements like the subscription deletion confirmation or network error messages.

### JavaScript Translation Structure
Client-side language files in `scripts/i18n/` define a global `i18n` object:

```javascript
let i18n = {
  subscription_deleted: "تم حذف الاشتراك",
  confirm_delete_subscription: "هل أنت متأكد من رغبتك في حذف هذا الاشتراك؟",
  // ...
}
```

For details, see [Client-side Translations](#5.2).

Sources: [scripts/i18n/ar.js:1-10](), [scripts/i18n/hu.js:1-10]()

## Language Resolution

The system determines the active language via the following hierarchy:

1.  **Cookie Check**: Retrieves the language code from `$_COOKIE['language']`.
2.  **Correction Mapping**: Applies mappings from `$langname_corrections` in `languages.php`.
3.  **Validation**: Checks if the resolved code exists as a key in the `$languages` array.
4.  **Fallback**: Defaults to `en` (English) if no valid selection is found or the cookie is absent.

Sources: [includes/i18n/languages.php:3-38]()

## Code Entity Mapping

This diagram associates translation system concepts with specific code entities and variables.

```mermaid
graph LR
    subgraph "Code Entity Space"
        VAR_I18N["$i18n (PHP Array)"]
        JS_I18N["i18n (JS Object)"]
        VAR_LANGS["$languages (Array)"]
        VAR_CORR["$langname_corrections"]
        FILE_LANGS["languages.php"]
    end

    subgraph "Natural Language Space"
        TR_STR["Translated String"]
        KEY["Translation Key"]
        ISO["ISO Language Code"]
        DIR["Text Direction (ltr/rtl)"]
    end

    KEY --> VAR_I18N
    KEY --> JS_I18N
    VAR_I18N --> TR_STR
    JS_I18N --> TR_STR
    ISO --> VAR_LANGS
    VAR_LANGS --> FILE_LANGS
    ISO --> VAR_CORR
    VAR_LANGS --> DIR
```

Sources: [includes/i18n/languages.php:3-38](), [includes/i18n/en.php:3-15](), [scripts/i18n/ro.js:1-10]()

---

# Page: Server-side Translations

# Server-side Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/i18n/ar.php](includes/i18n/ar.php)
- [includes/i18n/de.php](includes/i18n/de.php)
- [includes/i18n/el.php](includes/i18n/el.php)
- [includes/i18n/en.php](includes/i18n/en.php)
- [includes/i18n/es.php](includes/i18n/es.php)
- [includes/i18n/fr.php](includes/i18n/fr.php)
- [includes/i18n/getlang.php](includes/i18n/getlang.php)
- [includes/i18n/it.php](includes/i18n/it.php)
- [includes/i18n/ko.php](includes/i18n/ko.php)
- [includes/i18n/languages.php](includes/i18n/languages.php)
- [includes/i18n/pl.php](includes/i18n/pl.php)
- [includes/i18n/pt.php](includes/i18n/pt.php)
- [includes/i18n/pt_br.php](includes/i18n/pt_br.php)
- [includes/i18n/ru.php](includes/i18n/ru.php)
- [includes/i18n/sr.php](includes/i18n/sr.php)
- [includes/i18n/sr_lat.php](includes/i18n/sr_lat.php)
- [includes/i18n/tr.php](includes/i18n/tr.php)
- [includes/i18n/zh_cn.php](includes/i18n/zh_cn.php)
- [includes/i18n/zh_tw.php](includes/i18n/zh_tw.php)
- [migrations/000045.php](migrations/000045.php)
- [scripts/i18n/ar.js](scripts/i18n/ar.js)
- [scripts/i18n/hu.js](scripts/i18n/hu.js)
- [scripts/i18n/ja.js](scripts/i18n/ja.js)
- [scripts/i18n/ro.js](scripts/i18n/ro.js)

</details>



This page documents the server-side translation system used in Wallos, which provides internationalization support for server-rendered content. For information about client-side translations, see [Client-side Translations](#5.2).

## Overview

Wallos implements a comprehensive internationalization system that supports multiple languages across the application. The server-side translation component handles localization of all text rendered by PHP, including UI elements, form labels, error messages, and notification content.

The system relies on a centralized list of supported languages, individual translation files containing associative arrays, and a resolution logic that prioritizes user settings or browser cookies with a fallback to English.

### Translation Data Flow

The following diagram illustrates how the system resolves a translation key to a localized string.

```mermaid
flowchart TB
    subgraph "Language Resolution"
        Cookie["getlang.php\n(Read 'wallos_lang' Cookie)"]
        Correction["ISO Code Correction\n(jp → ja)"]
    end

    subgraph "Data Source"
        LangList["languages.php\n($languages array)"]
        LangFile["includes/i18n/{lang}.php\n($i18n array)"]
        Fallback["includes/i18n/en.php\n(Default fallback)"]
    end

    subgraph "Application Logic"
        PHP["PHP Server-Side Scripts"]
        Render["Localized UI Output"]
    end

    Cookie --> Correction
    Correction --> LangList
    LangList --> LangFile
    LangFile -- "If key missing" --> Fallback
    LangFile --> PHP
    Fallback --> PHP
    PHP --> Render
```

Sources: [includes/i18n/languages.php:1-38](), [includes/i18n/getlang.php:1-25]()

## Supported Languages

Wallos provides built-in support for over 30 languages. Language definitions include the display name and the text direction (`ltr` for left-to-right or `rtl` for right-to-left).

| Language Code | Language Name | Text Direction |
| :--- | :--- | :--- |
| `en` | English | ltr |
| `ar` | العربية | rtl |
| `ca` | Català | ltr |
| `cs` | Čeština | ltr |
| `da` | Dansk | ltr |
| `de` | Deutsch | ltr |
| `el` | Ελληνικά | ltr |
| `es` | Español | ltr |
| `fr` | Français | ltr |
| `hu` | Magyar | ltr |
| `id` | bahasa indonesia | ltr |
| `it` | Italiano | ltr |
| `ja` | 日本語 | ltr |
| `ko` | 한국어 | ltr |
| `nl` | Nederlands | ltr |
| `pl` | Polski | ltr |
| `pt` | Português | ltr |
| `pt_br` | Português Brasileiro | ltr |
| `ro` | Română | ltr |
| `ru` | Русский | ltr |
| `sl` | Slovenščina | ltr |
| `sr_lat` | Srpski | ltr |
| `sr` | Српски | ltr |
| `tr` | Türkçe | ltr |
| `uk` | Українська | ltr |
| `vi` | Tiếng Việt | ltr |
| `zh_cn` | 简体中文 | ltr |
| `zh_tw` | 繁體中文 | ltr |

Sources: [includes/i18n/languages.php:3-34]()

## Language Resolution & ISO Migration

The file `includes/i18n/getlang.php` is responsible for determining the active language for the current session.

1.  **Cookie Check**: It checks for the `wallos_lang` cookie.
2.  **ISO Correction**: Wallos migrated certain language codes to align with standard ISO 639-1. Specifically, the code `jp` (Japanese) was migrated to `ja`. The system includes a correction array `$langname_corrections` in `languages.php` to handle this transition seamlessly.
3.  **File Loading**: Once the code is resolved (e.g., `zh_cn`), the system includes the corresponding file from `includes/i18n/`.

```php
// ISO Migration Mapping
$langname_corrections = [
    "jp" => "ja",
];
```

Sources: [includes/i18n/languages.php:36-38](), [includes/i18n/getlang.php:1-25]()

## Translation Array Structure (`$i18n`)

Each language file (e.g., `en.php`, `zh_cn.php`) defines a global `$i18n` associative array. Keys are standardized across all files to ensure that the UI remains consistent regardless of the selected language.

### Core Translation Categories

Translations are organized by their functional area within the array:

*   **Authentication**: `create_account`, `login`, `forgot_password`, `two_factor_authentication`.
*   **Dashboard & Subscriptions**: `upcoming_payments`, `budget_used`, `renewal_type`, `auto_renewal`.
*   **Statistics**: `monthly_cost`, `yearly_cost`, `cost_vs_budget`.
*   **Frequency/Cycles**: `Daily`, `Weekly`, `Monthly`, `Yearly`, `One-time`.
*   **Settings & Profile**: `monthly_budget`, `smtp_address`, `api_key`.

### Implementation Example

In `includes/i18n/zh_cn.php`, the array is defined as:

```php
$i18n = [
    "create_account" => "请创建帐号后登录",
    "username" => "用户名",
    "password" => "密码",
    // ...
    "Monthly" => "每月",
    "Yearly" => "每年",
];
```

Sources: [includes/i18n/en.php:3-125](), [includes/i18n/zh_cn.php:3-134](), [includes/i18n/es.php:3-130]()

## Code Entity Mapping

The following diagram bridges the natural language concepts to the specific code entities used in the translation system.

```mermaid
classDiagram
    class "Translation System" {
        +array $languages
        +array $langname_corrections
        +array $i18n
    }

    class "includes/i18n/languages.php" {
        <<file>>
        $languages : defines codes and names
        $langname_corrections : maps jp to ja
    }

    class "includes/i18n/getlang.php" {
        <<file>>
        logic : resolves wallos_lang cookie
        logic : includes correct translation file
    }

    class "includes/i18n/en.php" {
        <<file>>
        $i18n : English translation dictionary
    }

    "includes/i18n/getlang.php" ..> "includes/i18n/languages.php" : uses
    "includes/i18n/getlang.php" ..> "includes/i18n/en.php" : includes
```

Sources: [includes/i18n/languages.php:1-38](), [includes/i18n/getlang.php:1-25](), [includes/i18n/en.php:1-10]()

## Fallback Mechanism

If a user selects a language that does not exist or if a specific key is missing from a non-English translation file, the system is designed to fallback to English (`en`). This ensures that the application never displays empty labels or raw translation keys to the end-user.

1.  **Primary**: User's chosen language (from `user` table or `wallos_lang` cookie).
2.  **Secondary**: Default English file (`includes/i18n/en.php`).

Sources: [includes/i18n/getlang.php:1-25](), [includes/i18n/languages.php:4-5]()

## Adding a New Language

To integrate a new server-side language:

1.  **Register the language**: Add a new entry to the `$languages` array in `includes/i18n/languages.php`.
2.  **Create the translation file**: Create `includes/i18n/{code}.php`.
3.  **Populate strings**: Copy the keys from `includes/i18n/en.php` and provide the translated values in the `$i18n` array.

Sources: [includes/i18n/languages.php:3-34](), [includes/i18n/en.php:3-20]()

---

# Page: Client-side Translations

# Client-side Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/i18n/ca.js](scripts/i18n/ca.js)
- [scripts/i18n/cs.js](scripts/i18n/cs.js)
- [scripts/i18n/da.js](scripts/i18n/da.js)
- [scripts/i18n/de.js](scripts/i18n/de.js)
- [scripts/i18n/el.js](scripts/i18n/el.js)
- [scripts/i18n/en.js](scripts/i18n/en.js)
- [scripts/i18n/es.js](scripts/i18n/es.js)
- [scripts/i18n/fr.js](scripts/i18n/fr.js)
- [scripts/i18n/id.js](scripts/i18n/id.js)
- [scripts/i18n/it.js](scripts/i18n/it.js)
- [scripts/i18n/ko.js](scripts/i18n/ko.js)
- [scripts/i18n/pl.js](scripts/i18n/pl.js)
- [scripts/i18n/pt.js](scripts/i18n/pt.js)
- [scripts/i18n/pt_br.js](scripts/i18n/pt_br.js)
- [scripts/i18n/ru.js](scripts/i18n/ru.js)
- [scripts/i18n/sl.js](scripts/i18n/sl.js)
- [scripts/i18n/sr.js](scripts/i18n/sr.js)
- [scripts/i18n/sr_lat.js](scripts/i18n/sr_lat.js)
- [scripts/i18n/tr.js](scripts/i18n/tr.js)
- [scripts/i18n/uk.js](scripts/i18n/uk.js)
- [scripts/i18n/vi.js](scripts/i18n/vi.js)
- [scripts/i18n/zh_cn.js](scripts/i18n/zh_cn.js)
- [scripts/i18n/zh_tw.js](scripts/i18n/zh_tw.js)

</details>



## Purpose and Overview

The client-side translation system in Wallos provides internationalization for dynamic content manipulated by JavaScript in the browser. While server-side translations handle static content rendered by PHP, the client-side system focuses on translating dynamic elements such as toast notifications, error messages, confirmation dialogs, and AJAX-loaded content.

## Implementation and Data Structure

Client-side translations are implemented as standalone JavaScript files located in the `scripts/i18n/` directory. Each file defines a global JavaScript object named `i18n`. This structure allows the application to load only the required language file based on the user's settings, minimizing the browser's memory footprint.

### Code Entity Association

The following diagram bridges the natural language concepts to the specific code entities used in the translation system.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLS1["'Subscription deleted'"]
        NLS2["'Are you sure?'"]
        NLS3["'Budget must be a non-negative number'"]
    end

    subgraph "Code Entity Space (scripts/i18n/)"
        CE1["i18n.subscription_deleted"]
        CE2["i18n.confirm_delete_subscription"]
        CE3["i18n.invalid_budget"]
    end

    NLS1 -.-> CE1
    NLS2 -.-> CE2
    NLS3 -.-> CE3
```
Sources: [scripts/i18n/en.js:5-10](), [scripts/i18n/en.js:50-50](), [scripts/i18n/fr.js:5-10](), [scripts/i18n/fr.js:49-49]()

### The i18n Object Structure
Every language file (e.g., `en.js`, `fr.js`, `tr.js`) initializes a `let i18n` object. The keys are standardized across all files to ensure that JavaScript logic can access them regardless of the active language.

```javascript
let i18n = {
  // Dashboard
  error_reloading_subscription: "...",
  subscription_deleted: "...",
  confirm_delete_subscription: "...",
  
  // Settings
  network_response_error: "...",
  failed_save_member: "...",
  
  // Calendar
  price: "...",
  export: "...",
  
  // Validation
  invalid_budget: "..."
};
```
Sources: [scripts/i18n/en.js:1-53](), [scripts/i18n/fr.js:1-53](), [scripts/i18n/tr.js:1-53](), [scripts/i18n/zh_cn.js:1-53]()

## Synchronization with PHP Translations

The client-side system is designed to mirror the user's language preference resolved by the PHP backend.

1.  **Language Resolution**: The system determines the active language from user settings or cookies.
2.  **File Inclusion**: The application dynamically includes the corresponding script based on the resolved language code (e.g., `<script src="scripts/i18n/en.js"></script>`).
3.  **Global Availability**: Once loaded, the `i18n` object is available globally for any script executed on the page.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant DB as "SQLite (user table)"
    participant PHP as "PHP Backend"
    participant HTML as "Page Header"
    participant JS as "scripts/i18n/[lang].js"

    DB->>PHP: Current user language (e.g. 'fr')
    PHP->>HTML: Set language context
    HTML->>JS: Load <script src='scripts/i18n/fr.js'>
    JS->>JS: Initialize global 'i18n' object
    Note over JS: Client-side JS can now use i18n.success
```
Sources: [scripts/i18n/fr.js:1-1](), [scripts/i18n/en.js:1-1](), [scripts/i18n/it.js:1-1]()

## Key Translation Categories

The client-side strings are grouped into three main functional areas within each language file:

| Category | Key Examples | Usage Context |
| :--- | :--- | :--- |
| **Dashboard** | `subscription_deleted`, `confirm_delete_subscription` | Triggered during AJAX subscription deletions or UI refreshes. |
| **Settings** | `failed_save_member`, `cant_disable_payment_in_use`, `invalid_budget` | Used in the settings panel when managing categories, members, or budget validation. |
| **Calendar** | `price`, `paid_by`, `export` | Used for dynamic tooltips and export functionality in the calendar view. |

Sources: [scripts/i18n/en.js:2-10](), [scripts/i18n/en.js:11-41](), [scripts/i18n/en.js:42-52](), [scripts/i18n/de.js:2-55]()

## Supported Languages and Files

Wallos maintains a wide range of language files in `scripts/i18n/`. Every entry in the system's supported languages corresponds to a `.js` file in this directory.

| Code | Language File | Sample String (Success) |
| :--- | :--- | :--- |
| `en` | `en.js` | "Success" |
| `fr` | `fr.js` | "Succès" |
| `de` | `de.js` | "Erfolg" |
| `es` | `es.js` | "Éxito" |
| `tr` | `tr.js` | "Başarılı" |
| `it` | `it.js` | "Successo" |
| `zh_cn` | `zh_cn.js` | "成功" |
| `ko` | `ko.js` | "성공" |

Sources: [scripts/i18n/en.js:40-40](), [scripts/i18n/fr.js:40-40](), [scripts/i18n/de.js:42-42](), [scripts/i18n/es.js:40-40](), [scripts/i18n/tr.js:40-40](), [scripts/i18n/it.js:41-41](), [scripts/i18n/zh_cn.js:40-40](), [scripts/i18n/ko.js:40-40]()

## Error Handling and Maintenance

The application relies on the completeness of the loaded `i18n` object. If a key is missing in a specific language file, it may result in `undefined` being displayed in the UI. 

### Synchronization Requirement
It is critical for contributors to keep all `scripts/i18n/*.js` files synchronized with the keys defined in `scripts/i18n/en.js`. For example, when the `invalid_budget` keys were added to handle budget validation, they were propagated across files like `fr.js`, `tr.js`, and `de.js`.

Sources: [scripts/i18n/en.js:50-52](), [scripts/i18n/fr.js:49-51](), [scripts/i18n/tr.js:49-51](), [scripts/i18n/de.js:51-53]()

---

# Page: Notification System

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

# Page: Email Notifications

# Email Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/cronjobs/sendcancellationnotifications.php](endpoints/cronjobs/sendcancellationnotifications.php)
- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [endpoints/cronjobs/sendresetpasswordemails.php](endpoints/cronjobs/sendresetpasswordemails.php)
- [endpoints/cronjobs/sendverificationemails.php](endpoints/cronjobs/sendverificationemails.php)
- [endpoints/notifications/saveemailnotifications.php](endpoints/notifications/saveemailnotifications.php)
- [endpoints/notifications/testemailnotifications.php](endpoints/notifications/testemailnotifications.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



## Purpose and Scope

This document details the email notification system in Wallos, explaining how to configure, test, and understand the email notification process for subscription renewals, verification, and security. The system utilizes the **PHPMailer** library to provide reliable SMTP-based delivery for automated alerts and administrative tasks.

Sources: [endpoints/cronjobs/sendnotifications.php:2-12](), [endpoints/notifications/saveemailnotifications.php:1-4]()

## Configuration Overview

Email notifications in Wallos require a user-provided SMTP server. These settings are stored in the `email_notifications` table for subscription alerts, while global administrative emails (verification/resets) use settings from the `admin` table.

### User SMTP Settings
Users configure their personal notification settings via the settings UI, which interacts with `endpoints/notifications/saveemailnotifications.php`. The frontend logic for saving these settings is handled in `scripts/notifications.js`.

| Parameter | Database Column | Description |
|-----------|-----------------|-------------|
| SMTP Address | `smtp_address` | Hostname of the mail server. |
| SMTP Port | `smtp_port` | Port (commonly 587 for TLS or 465 for SSL). |
| Encryption | `encryption` | Protocol: `tls`, `ssl`, or `none`. |
| SMTP Username | `smtp_username` | Username for authentication. |
| SMTP Password | `smtp_password` | Password for authentication. |
| From Email | `from_email` | Sender address (defaults to `wallos@wallosapp.com`). |
| Other Emails | `other_emails` | Semicolon-separated list of additional recipients. |

Sources: [endpoints/notifications/saveemailnotifications.php:53-69](), [endpoints/cronjobs/sendnotifications.php:124-133](), [scripts/notifications.js:62-87]()

## Code Entity Mapping

The following diagram maps the logical notification types to their specific PHP implementations and database sources.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Subscription Reminders"]
        N2["Email Verification"]
        N3["Password Reset"]
        N4["Cancellation Alerts"]
    end

    subgraph "CodeEntitySpace"
        C1["sendnotifications.php"]
        C2["sendverificationemails.php"]
        C3["sendresetpasswordemails.php"]
        C4["sendcancellationnotifications.php"]
        
        DB1[("Table: email_notifications")]
        DB2[("Table: admin")]
        DB3[("Table: email_verification")]
        DB4[("Table: password_resets")]
        
        PHPM["PHPMailer Library"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4

    C1 --> DB1
    C2 --> DB2
    C2 --> DB3
    C3 --> DB2
    C3 --> DB4
    C4 --> DB1
    
    C1 & C2 & C3 & C4 --> PHPM
```

Sources: [endpoints/cronjobs/sendnotifications.php:2-12](), [endpoints/cronjobs/sendverificationemails.php:11-25](), [endpoints/cronjobs/sendresetpasswordemails.php:11-23](), [endpoints/cronjobs/sendcancellationnotifications.php:36-50]()

## Email Notification Process

### Subscription Renewal Alerts
The `sendnotifications.php` cron job iterates through users to check if email notifications are enabled. It formats the price using `CurrencyFormatter::format` and constructs a list of due subscriptions.

1. **Recipients**: The primary user email and any addresses in `other_emails` are merged into a unique list.
2. **Timing**: Notifications are sent based on the `days` setting in `notification_settings`.
3. **Formatting**: Relative dates (Today, Tomorrow, In X days) are calculated via `getDaysText()`.

Sources: [endpoints/cronjobs/sendnotifications.php:33-42](), [endpoints/cronjobs/sendnotifications.php:104-116](), [endpoints/cronjobs/sendnotifications.php:119-133]()

### Administrative Emails
Administrative emails (Verification and Password Resets) utilize global SMTP settings configured by the administrator in the `admin` table.

*   **Verification**: Triggered by `sendverificationemails.php`. It checks the `email_verification` table for unsent tokens (`email_sent = 0`) and sends an HTML email with a verification link.
*   **Password Reset**: Triggered by `sendresetpasswordemails.php`. It processes entries in the `password_resets` table and provides a link to `passwordreset.php`.

Sources: [endpoints/cronjobs/sendverificationemails.php:23-42](), [endpoints/cronjobs/sendresetpasswordemails.php:16-35]()

## PHPMailer Integration Flow

Wallos implements `PHPMailer\PHPMailer\PHPMailer` to abstract SMTP complexities. The logic flow for establishing a connection is consistent across all notification endpoints. Security is enhanced via `validate_smtp_host` to prevent SSRF by ensuring the SMTP host does not target link-local or loopback addresses.

```mermaid
flowchart TD
    Start["Init PHPMailer"] --> SSRF["validate_smtp_host()"]
    SSRF --> AuthCheck{"SMTP Auth Required?"}
    AuthCheck -- "Yes" --> SetAuth["Set Username/Password"]
    AuthCheck -- "No" --> DisableAuth["SMTPAuth = false"]
    
    SetAuth --> Encrypt{"Encryption Type"}
    DisableAuth --> Encrypt
    
    Encrypt -- "none" --> NoTLS["SMTPSecure = false\nSMTPAutoTLS = false"]
    Encrypt -- "tls/ssl" --> SetTLS["SMTPSecure = encryption"]
    
    NoTLS --> Send["$mail->send()"]
    SetTLS --> Send
    
    Send --> Success["Update DB: email_sent = 1"]
    Send --> Failure["Log Error: $mail->ErrorInfo"]
```

Sources: [endpoints/notifications/testemailnotifications.php:38-43](), [endpoints/notifications/testemailnotifications.php:55-75](), [endpoints/cronjobs/sendverificationemails.php:48-60](), [endpoints/cronjobs/sendnotifications.php:2-12]()

## Testing and Validation

### Test Endpoint
Users can verify their SMTP settings without saving them using `endpoints/notifications/testemailnotifications.php`. This endpoint:
1. Accepts JSON input containing SMTP details via `php://input`.
2. Validates the SMTP host and port range (1-65535).
3. Attempts to send a "Test Notification" to the logged-in user's email.
4. Returns a JSON response with the success status or the `PHPMailer` error message.

Sources: [endpoints/notifications/testemailnotifications.php:11-22](), [endpoints/notifications/testemailnotifications.php:35-50](), [endpoints/notifications/testemailnotifications.php:87-106]()

### Cancellation Notifications
Wallos also supports specific notifications for subscriptions that are reaching their end date. This is handled by `sendcancellationnotifications.php`, which follows a similar SMTP logic but filters for subscriptions marked for cancellation. It also supports multiple notification channels (Email, Discord, Telegram, etc.) simultaneously if enabled.

Sources: [endpoints/cronjobs/sendcancellationnotifications.php:35-50](), [endpoints/cronjobs/sendcancellationnotifications.php:134-142]()

## Multiple Recipient Logic
When sending subscription alerts, Wallos ensures no duplicate emails are sent if the primary email is also listed in the "Other Emails" field. This is achieved by exploding the semicolon-separated string and applying `array_unique`.

```php
$emailNotificationsEnabled = $row['enabled'];
$email['smtpAddress'] = $row["smtp_address"];
$email['smtpPort'] = $row["smtp_port"];
$email['encryption'] = $row["encryption"];
$email['smtpUsername'] = $row["smtp_username"];
$email['smtpPassword'] = $row["smtp_password"];
$email['fromEmail'] = $row["from_email"] ? $row["from_email"] : "wallos@wallosapp.com";
$email['otherEmails'] = $row["other_emails"];
```

Sources: [endpoints/cronjobs/sendnotifications.php:125-132](), [endpoints/cronjobs/sendcancellationnotifications.php:42-49]()

---

# Page: External Notification Services

# External Notification Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/admin/set_admin_settings.php](api/admin/set_admin_settings.php)
- [api/fixer/get_fixer.php](api/fixer/get_fixer.php)
- [api/notifications/get_notification_settings.php](api/notifications/get_notification_settings.php)
- [endpoints/admin/savesecuritysettings.php](endpoints/admin/savesecuritysettings.php)
- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [endpoints/notifications/savediscordnotifications.php](endpoints/notifications/savediscordnotifications.php)
- [endpoints/notifications/savegotifynotifications.php](endpoints/notifications/savegotifynotifications.php)
- [endpoints/notifications/savemattermostnotifications.php](endpoints/notifications/savemattermostnotifications.php)
- [endpoints/notifications/saventfynotifications.php](endpoints/notifications/saventfynotifications.php)
- [endpoints/notifications/saveserverchannotifications.php](endpoints/notifications/saveserverchannotifications.php)
- [endpoints/notifications/savewebhooknotifications.php](endpoints/notifications/savewebhooknotifications.php)
- [endpoints/notifications/testdiscordnotifications.php](endpoints/notifications/testdiscordnotifications.php)
- [endpoints/notifications/testgotifynotifications.php](endpoints/notifications/testgotifynotifications.php)
- [endpoints/notifications/testmattermostnotifications.php](endpoints/notifications/testmattermostnotifications.php)
- [endpoints/notifications/testntfynotifications.php](endpoints/notifications/testntfynotifications.php)
- [endpoints/notifications/testpushovernotifications.php](endpoints/notifications/testpushovernotifications.php)
- [endpoints/notifications/testpushplusnotifications.php](endpoints/notifications/testpushplusnotifications.php)
- [endpoints/notifications/testserverchannotifications.php](endpoints/notifications/testserverchannotifications.php)
- [endpoints/notifications/testtelegramnotifications.php](endpoints/notifications/testtelegramnotifications.php)
- [endpoints/notifications/testwebhooknotifications.php](endpoints/notifications/testwebhooknotifications.php)
- [includes/ssrf_helper.php](includes/ssrf_helper.php)
- [migrations/000041.php](migrations/000041.php)
- [migrations/000042.php](migrations/000042.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



This page documents the external notification services supported by Wallos, explaining how to configure and use them to receive alerts about upcoming subscription renewals. For information about email notifications, see section 6.1.

## Overview

Wallos supports multiple third-party notification services that can alert you when subscriptions are due for renewal. These notifications are managed by a centralized notification system that runs as a scheduled task and distributes alerts to your configured notification channels.

```mermaid
flowchart TD
    subgraph "endpoints/cronjobs/sendnotifications.php"
        NS["sendnotifications.php"] --> Days["fetch notification_settings.days"]
        NS --> Scan["Scan Subscriptions"]
        Scan --> Handler["Service Logic"]
        Handler --> Formatter["formatPrice() / getDaysText()"]
        Formatter --> Dispatcher["cURL / PHPMailer"]
    end

    Dispatcher --> D["Discord"]
    Dispatcher --> T["Telegram"]
    Dispatcher --> P["Pushover"]
    Dispatcher --> G["Gotify"]
    Dispatcher --> N["Ntfy"]
    Dispatcher --> PP["PushPlus"]
    Dispatcher --> SC["Serverchan"]
    Dispatcher --> W["Custom Webhook"]

    classDef system fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class NS,Days,Scan,Handler,Formatter,Dispatcher system;
```

Sources: [endpoints/cronjobs/sendnotifications.php:1-69](), [endpoints/cronjobs/sendnotifications.php:71-80]()

## Supported Notification Services

Wallos supports the following external notification services, each with its own database table for configuration:

| Service | Table Name | Key Configuration Fields |
|---------|------------|--------------------------|
| Discord | `discord_notifications` | `webhook_url`, `bot_username`, `bot_avatar_url` |
| Telegram | `telegram_notifications` | `bot_token`, `chat_id` |
| Pushover | `pushover_notifications` | `user_key`, `token` |
| Gotify | `gotify_notifications` | `url`, `token`, `ignore_ssl` |
| Ntfy | `ntfy_notifications` | `host`, `topic`, `headers`, `ignore_ssl` |
| Mattermost | `mattermost_notifications` | `webhook_url`, `bot_username`, `bot_icon_emoji` |
| PushPlus | `pushplus_notifications` | `token` |
| Serverchan | `serverchan_notifications` | `sendkey` |
| Custom Webhook | `webhook_notifications` | `url`, `headers`, `payload`, `cancelation_payload` |

Sources: [endpoints/cronjobs/sendnotifications.php:135-195](), [api/notifications/get_notification_settings.php:112-206]()

## Notification System Architecture

The notification system processes and dispatches notifications through various services using a linear execution flow within the cron job. It first identifies users and their specific service settings before iterating through subscriptions due for renewal.

```mermaid
sequenceDiagram
    participant Cron as "cron: sendnotifications.php"
    participant DB as "SQLite (wallos.db)"
    participant SSRF as "ssrf_helper.php"
    participant Ext as "External API (Discord/Ntfy/etc)"
    
    Cron->>DB: SELECT id, username FROM user
    loop For each user
        Cron->>DB: SELECT * FROM [service]_notifications WHERE user_id
        Cron->>DB: SELECT * FROM subscriptions WHERE next_payment...
        Note over Cron: Message formatting via getDaysText()
        
        alt Service Enabled
            Cron->>SSRF: validate_webhook_url_for_ssrf($url)
            Cron->>Ext: curl_exec($ch)
        end
    end
```

Sources: [endpoints/cronjobs/sendnotifications.php:26-29](), [endpoints/cronjobs/sendnotifications.php:33-42](), [endpoints/cronjobs/sendnotifications.php:104-195](), [endpoints/cronjobs/sendnotifications.php:732-748]()

## Security: SSRF Protection

To prevent Server-Side Request Forgery (SSRF), all notification services that allow user-defined URLs (Discord, Gotify, Ntfy, Mattermost, Webhooks) utilize a helper utility in `includes/ssrf_helper.php`.

The function `validate_webhook_url_for_ssrf` performs the following checks:
1. **DNS Resolution**: Resolves the hostname to an IP address [includes/ssrf_helper.php:87-95]().
2. **Private Range Check**: Identifies if the IP is in a private, reserved, or Carrier-Grade NAT (CGNAT) range [includes/ssrf_helper.php:101-101]().
3. **Admin Allowlist**: If the IP is private, it checks if the address is present in the `local_webhook_notifications_allowlist` managed in the `admin` table [includes/ssrf_helper.php:111-123]().
4. **cURL Hardening**: Returns the resolved IP and port to be used with `CURLOPT_RESOLVE`, preventing DNS rebinding attacks [includes/ssrf_helper.php:126-133]().

The allowlist can be managed via the Admin API [api/admin/set_admin_settings.php:182-182]() or defined via the `SSRF_ALLOWLIST` environment variable [includes/ssrf_helper.php:3-19]().

Sources: [includes/ssrf_helper.php:74-133](), [api/admin/set_admin_settings.php:139-162](), [endpoints/admin/savesecuritysettings.php:1-46]()

## Implementation Details

### Service-Specific Handlers

Each service has a corresponding "save" and "test" endpoint. These endpoints follow a standard pattern of validating mandatory fields before performing a cURL request.

- **Ntfy**: Uses `host` and `topic` to construct the endpoint URL [endpoints/notifications/testntfynotifications.php:30-30]().
- **Gotify**: Appends the application token as a query parameter [endpoints/notifications/testgotifynotifications.php:46-46]().
- **Mattermost**: Supports custom bot usernames and icon emojis in the JSON payload [endpoints/notifications/testmattermostnotifications.php:44-55]().

Sources: [endpoints/notifications/testntfynotifications.php:1-87](), [endpoints/notifications/testgotifynotifications.php:1-87](), [endpoints/notifications/testmattermostnotifications.php:1-89]()

### Custom Webhook Payload Template System

The custom webhook feature allows integration via a flexible template system. It supports variable replacement for both standard notifications and cancellation alerts.

**Available Variables:**
- `{{days_until}}`: Number of days until the payment is due.
- `{{subscription_name}}`: Name of the subscription.
- `{{subscription_price}}`: Numeric price.
- `{{subscription_currency}}`: Currency code (e.g., USD).
- `{{subscription_category}}`: Category name.
- `{{subscription_date}}`: Next payment date.
- `{{subscription_url}}`: Link to the subscription.

Sources: [endpoints/notifications/testwebhooknotifications.php:7-19](), [endpoints/cronjobs/sendnotifications.php:616-628]()

### Webhook Payload Processing Logic

The logic differs based on whether the payload is detected as JSON. If it is JSON, Wallos attempts to send a single request containing multiple subscriptions; otherwise, it iterates and sends a request per subscription.

```mermaid
flowchart TD
    [Start Webhook Dispatch] --> IsJSON{Is Payload JSON?}
    IsJSON -- Yes --> ReplaceIter[Replace Variables in JSON]
    IsJSON -- No --> LoopSubs[Loop through each due Subscription]
    LoopSubs --> ReplaceStr[Replace placeholders in String]
    ReplaceStr --> SendReq[Send one HTTP request per subscription]
    ReplaceIter --> SendSingle[Send one single HTTP request]
```

Sources: [endpoints/cronjobs/sendnotifications.php:640-737]()

### UI Integration

The frontend settings for these services are managed in `scripts/notifications.js`. 
- `openNotificationsSettings(type)`: Toggles visibility of specific service configuration blocks using the `is-open` CSS class [scripts/notifications.js:1-20]().
- `makeFetchCall(url, data, button)`: A generic wrapper for sending POST requests to notification endpoints with CSRF protection [scripts/notifications.js:22-45]().

Sources: [scripts/notifications.js:1-60](), [settings.php:148-176]()

## Testing and Troubleshooting

Users can trigger a test request for any service via the "Test" button in the UI. These buttons call the `test...Button()` functions in `scripts/notifications.js`, which send a POST request to the respective `test[service]notifications.php` endpoint.

Common failure points handled by the code:
- **Empty Fields**: Returns `fill_mandatory_fields` translation if required inputs are missing [endpoints/notifications/testntfynotifications.php:16-16]().
- **Invalid URL Scheme**: Only `http` and `https` are permitted to prevent exploitation of other protocols [endpoints/notifications/testntfynotifications.php:33-44]().
- **cURL Errors**: Returns `notification_failed` along with the specific cURL error message or HTTP status code [endpoints/notifications/testwebhooknotifications.php:92-97]().

Sources: [scripts/notifications.js:135-158](), [endpoints/notifications/testgotifynotifications.php:73-86](), [endpoints/notifications/testwebhooknotifications.php:24-34]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [includes/getsettings.php](includes/getsettings.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



The Settings System in Wallos provides a comprehensive configuration interface allowing users to personalize their subscription management experience. It handles various aspects from budget management and notification preferences to visual customization and currency settings.

For more specific information about User Profile Settings, see [User Profile Settings](#7.1), and for Categories & Payment Methods configuration, see [Categories & Payment Methods](#7.2).

## System Architecture

The Settings System consists of multiple interconnected components that allow users to customize their experience. These settings affect how the application behaves, looks, and communicates with users.

```mermaid
graph TD
    User([User]) --> SettingsPage["settings.php"]
    SettingsPage --> SQLiteDB[(SQLite Database)]
    SQLiteDB --> AppBehavior["Application Behavior"]
    
    subgraph "Settings Components"
        SettingsPage --> ProfileSettings["User Profile Settings"]
        SettingsPage --> NotificationSettings["Notification Settings"]
        SettingsPage --> CategorySettings["Category Management"]
        SettingsPage --> CurrencySettings["Currency Management"]
        SettingsPage --> PaymentSettings["Payment Methods"]
        SettingsPage --> ThemeSettings["Theme Settings"]
        SettingsPage --> DisplaySettings["Display Settings"]
        SettingsPage --> ExperimentalSettings["Experimental Features"]
    end
    
    ProfileSettings --> BudgetSetting["Monthly Budget"]
    ProfileSettings --> HouseholdSetting["Household Members"]
    
    NotificationSettings --> NotifyTiming["notification_settings Table"]
    NotificationSettings --> NotificationChannels["Notification Channel Tables"]
    
    NotificationChannels --> EmailNotifTable["email_notifications Table"]
    NotificationChannels --> DiscordNotifTable["discord_notifications Table"]
    NotificationChannels --> TelegramNotifTable["telegram_notifications Table"]
    NotificationChannels --> PushoverNotifTable["pushover_notifications Table"]
    NotificationChannels --> GotifyNotifTable["gotify_notifications Table"]
    NotificationChannels --> NtfyNotifTable["ntfy_notifications Table"]
    NotificationChannels --> WebhookNotifTable["webhook_notifications Table"]
    
    CategorySettings --> CategoriesTable["categories Table"]
    CurrencySettings --> CurrenciesTable["currencies Table"]
    CurrencySettings --> FixerTable["fixer Table"]
    
    PaymentSettings --> PaymentMethodsTable["payment_methods Table"]
    
    ThemeSettings --> SettingsTable["settings Table (themes)"]
    DisplaySettings --> SettingsTable["settings Table (display)"]
    ExperimentalSettings --> SettingsTable["settings Table (experimental)"]
    
    AppBehavior --> UIRendering["UI Rendering"]
    AppBehavior --> NotificationSystem["Notification System"]
    AppBehavior --> CurrencyConversion["Currency Conversion"]
    AppBehavior --> Statistics["Statistics & Reports"]
```

Sources: [settings.php:1-20](), [includes/getsettings.php:1-62]()

## Budget Configuration

Wallos supports two types of budgeting: a standard monthly budget and a flexible period-based budget. These settings are stored in the `user` table and processed by `endpoints/user/budget.php`.

### Monthly Budget
A simple fixed amount for the calendar month.
- **Code Entity**: `userData['budget']` [settings.php:88]()
- **Persistence**: `saveMonthlyBudget()` [scripts/settings.js:4-39]()

### Period Budget
Allows users to set budgets for different cycles (weekly, fortnightly, monthly) with a custom start date.
- **Anchor Date**: `budget_period_anchor_date` [settings.php:121]()
- **Period Type**: `budget_period_type` [settings.php:113]()
- **Persistence**: `savePeriodBudget()` [scripts/settings.js:41-104]()

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Budget UI"
    participant JS as "savePeriodBudget() function"
    participant API as "endpoints/user/budget.php"
    participant DB as "SQLite Database"
    
    User->>UI: Enter budget and anchor date
    User->>UI: Click Save button
    UI->>JS: Call savePeriodBudget()
    JS->>API: POST JSON {period_budget, type, anchor_date}
    API->>DB: Update user table
    DB->>API: Success
    API->>JS: Return JSON response
    JS->>UI: Show success toast
```

Sources: [settings.php:81-132](), [scripts/settings.js:4-104]()

## Household Management

Wallos allows defining multiple household members to track who is responsible for or using specific subscriptions. The primary user is the first member and cannot be deleted.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        JS_Add["addMemberButton()"]
        JS_Edit["editMember()"]
        JS_Remove["removeMember()"]
        PHP_EP["endpoints/household/household.php"]
        DB_HH["household table"]
    end

    subgraph "Natural Language Space"
        AddMember["Add Member"]
        UpdateMember["Edit Member Name/Email"]
        DeleteMember["Remove Member"]
    end

    AddMember --> JS_Add
    UpdateMember --> JS_Edit
    DeleteMember --> JS_Remove
    JS_Add & JS_Edit & JS_Remove --> PHP_EP
    PHP_EP --> DB_HH
```

Sources: [settings.php:134-180](), [scripts/settings.js:107-211]()

## Notification System Configuration

The notification system allows users to receive alerts about upcoming renewals. Configuration is split between global timing and individual channel settings.

### Notification Timing
Users configure how many days before a renewal to be notified and whether to receive a period summary.
- **Days**: `days` field in `notification_settings` [endpoints/cronjobs/sendnotifications.php:105]()
- **Period Summary**: `period_summary_at_period_start` [scripts/notifications.js:51]()

### Notification Channels
Wallos supports a wide array of integrations. Each channel has its own save and test logic in `scripts/notifications.js`:

| Channel | Script Function | Endpoint |
|---------|-----------------|----------|
| Email | `saveNotificationsEmailButton()` | `saveemailnotifications.php` |
| Webhook | `saveNotificationsWebhookButton()` | `savewebhooknotifications.php` |
| Telegram | `saveNotificationsTelegramButton()` | `savetelegramnotifications.php` |
| Discord | `saveNotificationsDiscordButton()` | `savediscordnotifications.php` |
| Gotify | `saveNotificationsGotifyButton()` | `savegotifynotifications.php` |

Sources: [scripts/notifications.js:47-210](), [endpoints/cronjobs/sendnotifications.php:90-116]()

## Category & Currency Management

### Category Management
Categories organize subscriptions. The system supports CRUD operations and drag-and-drop reordering using `Sortable.js`. For details, see [Categories & Payment Methods](#7.2).

### Currency Management
Wallos supports multiple currencies with automatic conversion.
1. **Currency Definitions**: Managed in the `currencies` table [settings.php:5]().
2. **Main Currency**: The primary currency used for calculations, defined in the user profile.

Sources: [settings.php:4-12](), [includes/getsettings.php:25]()

## Theme and Display Settings

### Theme Configuration
Users can customize the application's appearance through the `settings` and `custom_colors` tables.
- **Theme Mode**: Light (0), Dark (1), or Automatic (2) [includes/getsettings.php:10-12]().
- **Custom CSS**: Stored in `custom_css_style` and applied globally [includes/getsettings.php:45-52]().

### Display Settings
Toggled via UI and stored as boolean flags in the `settings` table:

| Setting | Code Variable | Effect |
|---------|---------------|--------|
| Calculate Monthly Price | `monthly_price` | Normalizes all costs to a monthly view |
| Convert Currency | `convert_currency` | Converts all costs to main currency |
| Show Original Price | `show_original_price` | Shows price in original currency alongside conversion |
| Mobile Navigation | `mobile_nav` | Toggles bottom navigation bar on mobile |
| Subscription Progress | `show_subscription_progress` | Shows billing cycle progress bar |

Sources: [includes/getsettings.php:23-32]()

---

# Page: User Profile Settings

# User Profile Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yaml](.github/workflows/build-release.yaml)
- [.gitignore](.gitignore)
- [api/subscriptions/get_period_budget.php](api/subscriptions/get_period_budget.php)
- [api/users/set_budget.php](api/users/set_budget.php)
- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [endpoints/currency/fixer_api_key.php](endpoints/currency/fixer_api_key.php)
- [endpoints/currency/update_exchange.php](endpoints/currency/update_exchange.php)
- [endpoints/settings/disabled_to_bottom.php](endpoints/settings/disabled_to_bottom.php)
- [endpoints/settings/mobile_navigation.php](endpoints/settings/mobile_navigation.php)
- [endpoints/settings/show_original_price.php](endpoints/settings/show_original_price.php)
- [endpoints/settings/subscription_progress.php](endpoints/settings/subscription_progress.php)
- [endpoints/user/budget.php](endpoints/user/budget.php)
- [endpoints/user/delete_avatar.php](endpoints/user/delete_avatar.php)
- [includes/budget_period_calculations.php](includes/budget_period_calculations.php)
- [includes/currency_formatter.php](includes/currency_formatter.php)
- [profile.php](profile.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/profile.js](scripts/profile.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



The User Profile Settings page in Wallos provides a comprehensive interface for users to customize their subscription management experience. This document details the various configuration options available to users, explains how to modify settings, and describes the impact of these settings on the system behavior.

For information about Categories and Payment Methods management, see [Categories & Payment Methods](#7.2). For notification channel configuration details, see [Notification System](#6).

## Overview

The User Profile Settings page contains multiple sections that allow users to configure personal preferences, including budget, household members, notifications, currencies, theme preferences, and display options. These settings are stored in the database and retrieved each time a user logs in.

```mermaid
flowchart TB
    subgraph "User Profile Settings"
        Budget["Monthly & Period Budget"]
        Household["Household Members"]
        Notif["Notification Settings"]
        Categories["Categories"]
        Currencies["Currencies"]
        FixerAPI["Currency Exchange API Key"]
        PaymentMethods["Payment Methods"]
        ThemeSettings["Theme Settings"]
        DisplaySettings["Display Settings"]
        Experimental["Experimental Settings"]
    end

    User(["User"]) --> Settings["settings.php"]
    Settings --> Budget
    Settings --> Household
    Settings --> Notif
    Settings --> Categories
    Settings --> Currencies
    Settings --> FixerAPI
    Settings --> PaymentMethods
    Settings --> ThemeSettings
    Settings --> DisplaySettings
    Settings --> Experimental

    Budget --> DB["SQLite DB (user table)"]
    Household --> DB
    Notif --> DB
    Categories --> DB
    Currencies --> DB
    FixerAPI --> DB
    PaymentMethods --> DB
    ThemeSettings --> DB
    DisplaySettings --> DB
    Experimental --> DB

    FixerAPI --> ExchangeRateAPI["External Exchange Rate API"]
```

Sources: [settings.php:1-133](), [settings.php:148-250](), [settings.php:849-908]()

## Budget Management

Wallos supports two types of budgeting: a standard monthly budget and a flexible period-based budget. These values are used in statistics to compare actual spending against targets.

### Monthly Budget
The standard monthly budget is a simple fixed amount for the calendar month. It is updated via `saveMonthlyBudget()` which calls the `endpoints/user/budget.php` endpoint [scripts/settings.js:4-39]().

### Period Budget
The period budget allows for non-calendar month tracking (e.g., weekly or fortnightly). It requires a budget amount, a period type, and an anchor date to define the start of the cycle [settings.php:100-132]().

```mermaid
sequenceDiagram
    participant User
    participant Interface as "settings.php"
    participant JS as "savePeriodBudget()"
    participant Endpoint as "endpoints/user/budget.php"
    participant DB as "user table"

    User->>Interface: Enter period budget, type, & anchor
    User->>Interface: Click Save
    Interface->>JS: Call savePeriodBudget()
    JS->>Endpoint: POST {period_budget, budget_period_type, budget_period_anchor_date}
    Endpoint->>DB: UPDATE user SET period_budget = ...
    DB-->>Endpoint: Success
    Endpoint-->>JS: JSON Response
    JS-->>Interface: showSuccessMessage()
```

Sources: [settings.php:100-132](), [scripts/settings.js:41-104](), [endpoints/user/budget.php:26-38]()

## Household Members

The Household Members section allows users to manage individuals who share subscriptions. The first member (index 0) is always the primary user and cannot be deleted [settings.php:154-172](), while additional members can be added, edited, or removed.

### Member Management
- **Add**: `addMemberButton()` creates a new entry in the `household` table via `endpoints/household/household.php` [scripts/settings.js:107-178]().
- **Edit**: `editMember()` updates the name and email of an existing member [scripts/settings.js:214-255]().
- **Remove**: `removeMember()` deletes the member record [scripts/settings.js:180-211]().

Sources: [settings.php:135-185](), [scripts/settings.js:107-255]()

## Notification Settings

The Notification Settings section allows users to configure when and how they receive subscription payment notifications.

### Notification Timing and Summary
Users can set the notification timing (days before payment) and toggle a period summary notification that triggers at the start of a budget period [scripts/settings.js:47-60](). This configuration is stored in the `notification_settings` table [endpoints/cronjobs/sendnotifications.php:104-116]().

### Notification Channels
Wallos supports multiple notification channels. Each can be individually enabled and tested:

| Channel | Key Configuration Fields | Source |
|---------|-------------------------|--------|
| **Email** | SMTP Address, Port, Encryption, Credentials, From Email | [endpoints/cronjobs/sendnotifications.php:119-133]() |
| **Discord** | Webhook URL, Bot Username, Avatar URL | [endpoints/cronjobs/sendnotifications.php:136-146]() |
| **Gotify** | Server URL, App Token, Ignore SSL | [endpoints/cronjobs/sendnotifications.php:149-161]() |
| **Telegram**| Bot Token, Chat ID | [endpoints/cronjobs/sendnotifications.php:164-173]() |
| **Webhook** | URL, Request Method, Custom Headers, Payload Templates | [scripts/notifications.js:112-158]() |

Sources: [scripts/notifications.js:47-190](), [endpoints/cronjobs/sendnotifications.php:90-186]()

## Currencies and Exchange Rates

The Currencies section allows users to manage the currencies used for subscription payments. The main currency is used for budget and statistics calculations.

### Exchange Rate API Configuration
To enable automatic currency conversion, users can configure an API key for Fixer.io or APILayer.
- **APILayer**: Uses `https://api.apilayer.com/fixer/latest` and supports monthly quota tracking via response headers [endpoints/currency/update_exchange.php:59-89]().
- **Fixer.io**: Uses `http://data.fixer.io/api/latest` [endpoints/currency/update_exchange.php:91-93]().

The cron job `update_exchange.php` fetches rates relative to EUR and then recalculates them relative to the user's `main_currency` [endpoints/currency/update_exchange.php:97-116]().

Sources: [endpoints/currency/update_exchange.php:29-128](), [settings.php:849-908]()

## Avatar Management

Users can manage their profile picture through the Profile section. This includes selecting from existing avatars or uploading a new one.

- **Selection**: Users can click `avatar-option` elements to change their current avatar [scripts/profile.js:59-65]().
- **Upload**: Handled via `save_user.php` using `FormData` [scripts/profile.js:3-17]().
- **Deletion**: Users can delete their uploaded avatars, provided they are not currently in use. The `delete_avatar.php` endpoint verifies ownership by checking the `uploaded_avatars` table and ensures the file is not the user's active avatar before unlinking [endpoints/user/delete_avatar.php:12-58]().

```mermaid
flowchart LR
    subgraph "Avatar Entities"
        UserTable["user table (avatar path)"]
        UploadTable["uploaded_avatars table"]
        Filesystem["/images/uploads/logos/avatars/"]
    end

    JS["deleteAvatar(path)"] --> Endpoint["delete_avatar.php"]
    Endpoint --> UploadTable
    Endpoint -- "Check In Use" --> UserTable
    Endpoint -- "unlink()" --> Filesystem
```

Sources: [profile.php:4-74](), [scripts/profile.js:45-115](), [endpoints/user/delete_avatar.php:1-63]()

## Display Settings

The Display Settings section allows users to customize the UI behavior.

- **Subscription Progress**: Toggles the display of billing cycle progress bars [endpoints/settings/subscription_progress.php:8-32]().
- **Mobile Navigation**: Toggles the bottom navigation bar on mobile devices [endpoints/settings/mobile_navigation.php]().
- **Show Original Price**: When currency conversion is active, this setting allows showing the price in the original currency alongside the converted price [endpoints/settings/show_original_price.php]().
- **Disabled to Bottom**: Moves inactive/disabled subscriptions to the bottom of the dashboard list [endpoints/settings/disabled_to_bottom.php]().

Sources: [settings.php:1145-1215](), [scripts/settings.js:779-851]()

---

# Page: Categories & Payment Methods

# Categories & Payment Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/payment_methods/get_payment_methods.php](api/payment_methods/get_payment_methods.php)
- [endpoints/admin/saveopenregistrations.php](endpoints/admin/saveopenregistrations.php)
- [endpoints/categories/category.php](endpoints/categories/category.php)
- [endpoints/currency/currency.php](endpoints/currency/currency.php)
- [endpoints/household/household.php](endpoints/household/household.php)
- [endpoints/payments/delete.php](endpoints/payments/delete.php)
- [endpoints/payments/sort.php](endpoints/payments/sort.php)
- [endpoints/subscription/delete.php](endpoints/subscription/delete.php)
- [includes/inputvalidation.php](includes/inputvalidation.php)
- [migrations/000011.php](migrations/000011.php)

</details>



This documentation explains how to manage subscription categories and payment methods in Wallos. These features allow you to categorize subscriptions (e.g., Entertainment, Utilities, Software) and track the payment methods used for each (e.g., Credit Card, PayPal, Bank Transfer), providing the organizational backbone for the subscription inventory.

## Overview

The categorization and payment method systems are managed via the settings interface and enforced through database relationships to ensure data integrity.

### System Architecture

```mermaid
graph TD
    subgraph "Organization Features"
        Categories["Categories System"]
        PaymentMethods["Payment Methods System"]
    end
    
    subgraph "Database Tables"
        CategoriesTable[("categories")]
        PaymentMethodsTable[("payment_methods")]
        SubscriptionsTable[("subscriptions")]
    end
    
    subgraph "User Interface"
        CategoryManager["settings.php Category Section"]
        PaymentManager["settings.php Payment Section"]
    end

    Categories --> CategoriesTable
    PaymentMethods --> PaymentMethodsTable
    
    CategoryManager --> Categories
    PaymentManager --> PaymentMethods
    
    SubscriptionsTable -- "category_id" --> CategoriesTable
    SubscriptionsTable -- "payment_method_id" --> PaymentMethodsTable
```

Sources: [endpoints/categories/category.php:102-106](), [api/payment_methods/get_payment_methods.php:121-125]()

## 1. Categories

Categories help organize subscriptions by grouping them into meaningful sections for reporting and filtering.

### 1.1 Database Structure

Categories are stored in the `categories` table. Each record is scoped to a specific `user_id` to allow per-user customization.

| Column | Description |
|--------|-------------|
| `id` | Unique identifier (Primary Key) |
| `name` | Category name |
| `user_id` | Associated user ID |
| `order` | Integer used for custom display sorting |

Sources: [endpoints/categories/category.php:41-45](), [endpoints/categories/category.php:151-155]()

### 1.2 Managing Categories

The management logic is split between `scripts/settings.js` for the frontend and `endpoints/categories/category.php` for the backend.

```mermaid
flowchart LR
    subgraph "Category Actions"
        AddCat["handleAddCategory"]
        EditCat["handleEditCategory"]
        DeleteCat["handleDeleteCategory"]
        SortCat["handleSortCategories"]
    end
    
    subgraph "Frontend Requests"
        AddFunc["POST action=add"]
        EditFunc["POST action=edit"]
        DeleteFunc["POST action=delete"]
        SortFunc["POST action=sort"]
    end
    
    AddFunc --> AddCat
    EditFunc --> EditCat
    DeleteFunc --> DeleteCat
    SortFunc --> SortCat
    
    AddCat -.-> API["endpoints/categories/category.php"]
    EditCat -.-> API
    DeleteCat -.-> API
    SortCat -.-> API
```

Sources: [endpoints/categories/category.php:8-21]()

#### CRUD Operations

*   **Add**: The `handleAddCategory` function finds the current `MAX("order")` for the user and inserts a new category named "Category" with an incremented order value [endpoints/categories/category.php:26-46]().
*   **Edit**: The `handleEditCategory` function updates the name of a category. Inputs are sanitized via the `validate()` function to prevent XSS [endpoints/categories/category.php:64-74](), [includes/inputvalidation.php:3-9]().
*   **Delete**: The `handleDeleteCategory` function first checks if any subscriptions are currently linked to the category ID. If the count is greater than 0, deletion is blocked [endpoints/categories/category.php:98-115]().
*   **Sort**: Drag-and-drop reordering is powered by `Sortable.js`. The backend `handleSortCategories` function receives an array of IDs and updates the `order` column sequentially [endpoints/categories/category.php:145-158]().

## 2. Payment Methods

Payment methods represent the financial sources used for subscriptions.

### 2.1 Database Structure

| Column | Description |
|--------|-------------|
| `id` | Unique identifier |
| `name` | Payment method name |
| `icon` | Path to the stored icon image |
| `enabled` | Boolean (0/1) status |
| `user_id` | Associated user ID |
| `order` | Display order position |

Sources: [api/payment_methods/get_payment_methods.php:17-68](), [endpoints/payments/sort.php:10-14](), [migrations/000011.php:8-9]()

### 2.2 Sorting and Deletion

*   **Sorting**: Reordering is handled by `endpoints/payments/sort.php`. It iterates through the provided `paymentMethodIds` and updates the `order` field starting from 1 [endpoints/payments/sort.php:6-17]().
*   **Deletion**: The `endpoints/payments/delete.php` script removes a payment method record based on the provided ID and the authenticated `userId` [endpoints/payments/delete.php:9-15]().
*   **API Access**: Payment methods can be retrieved via the API, which also calculates an `in_use` flag by checking for associated subscriptions [api/payment_methods/get_payment_methods.php:118-132]().

## 3. Currencies

While managed in the same settings area, currencies have additional constraints regarding the "Main Currency" of the user.

*   **Add/Edit**: Currencies include `name`, `symbol`, `code`, and `rate` [endpoints/currency/currency.php:24-61]().
*   **Deletion Safety**: A currency cannot be deleted if it is currently in use by a subscription [endpoints/currency/currency.php:96-110]().
*   **Main Currency Protection**: Users cannot delete the currency that is set as their `main_currency` in the `user` table [endpoints/currency/currency.php:88-119]().

Sources: [endpoints/currency/currency.php:8-17]()

## 4. Household Management

Household members are managed using a similar pattern to categories, allowing subscriptions to be assigned to specific individuals.

*   **Operations**: Supports adding, editing (name/email), and deleting members [endpoints/household/household.php:8-17]().
*   **Validation**: Deletion is blocked if a member is set as the `payer_user_id` for any existing subscription [endpoints/household/household.php:89-102]().
*   **Data Handling**: Member names and emails are sanitized using the `validate()` helper before being stored in the `household` table [endpoints/household/household.php:52-55](), [includes/inputvalidation.php:3-9]().

Sources: [endpoints/household/household.php:23-61]()

## 5. Integration Logic

The system prevents "orphaned" subscriptions by checking usage before allowing deletion of organization entities.

```mermaid
sequenceDiagram
    participant User
    participant PHP as "endpoints/categories/category.php"
    participant DB as "SQLite (subscriptions table)"

    User->>PHP: POST action=delete (categoryId)
    PHP->>DB: SELECT COUNT(*) FROM subscriptions WHERE category_id = :id
    DB-->>PHP: Result (e.g., 5)
    Note over PHP: Count > 0 check
    PHP-->>User: JSON success:false, message:category_in_use
```

Sources: [endpoints/categories/category.php:102-115](), [endpoints/household/household.php:89-102](), [endpoints/currency/currency.php:96-110]()

## Summary of Key Files

| File Path | Role |
|-----------|------|
| `endpoints/categories/category.php` | Backend CRUD and sorting for subscription categories. |
| `endpoints/payments/sort.php` | Updates the display order for payment methods. |
| `endpoints/payments/delete.php` | Deletes a payment method for the current user. |
| `endpoints/household/household.php` | Backend CRUD for household members. |
| `endpoints/currency/currency.php` | Backend CRUD for user-defined currencies. |
| `includes/inputvalidation.php` | Global helper for trimming and sanitizing string inputs. |

Sources: [endpoints/categories/category.php:1-24](), [endpoints/payments/sort.php:1-23](), [endpoints/household/household.php:1-21](), [includes/inputvalidation.php:1-9]()

---

# Page: Administration

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [scripts/admin.js](scripts/admin.js)

</details>



This document provides a high-level overview of the administration features in Wallos. The administration interface allows system administrators to manage user accounts, control registration settings, configure system-wide settings, perform maintenance tasks, and manage backups.

## Overview of Administration Features

The administration interface in Wallos is only accessible to users with administrator privileges. By default, the first user created (ID 1) is the administrator [admin.php:6-9](). If a non-admin user attempts to access `admin.php`, they are redirected to the dashboard [admin.php:6-9]().

```mermaid
graph TD
    A["Admin Interface (admin.php)"] --> B["User Management"]
    A --> C["Registration & Login Control"]
    A --> D["SMTP Configuration"]
    A --> E["System Maintenance"]
    A --> F["Backup & Restore"]
    
    B --> B1["List/Delete Users"]
    B --> B2["OIDC/OAuth Settings"]
    
    C --> C1["Toggle Registrations"]
    C --> C2["Max Users Limit"]
    C --> C3["Login Disabled Mode"]
    
    D --> D1["SMTP Server (PHPMailer)"]
    D --> D2["Test Notifications"]
    
    E --> E1["Manual Cron Execution"]
    E --> E2["Orphaned Logo Cleanup"]
```

Sources: [admin.php:1-40](), [scripts/admin.js:1-24]()

## Registration and Login Management

Administrators can control how users join and access the system. These settings are stored in the `admin` table [admin.php:12-14]().

- **Enable/Disable Registrations**: Controls the `registrations_open` flag which determines if the registration page is accessible [admin.php:46-52]().
- **Maximum Number of Users**: Sets a hard limit on the number of accounts allowed in the `user` table [admin.php:53-56]().
- **Login Disabled Mode**: A security feature that can disable the login page entirely if only one user exists and registrations are closed. This is used when Wallos is placed behind an external authentication provider like Authelia or Cloudflare Access [admin.php:100-114]().
- **Email Verification**: Requires users to verify their email before accessing the system; this is only available if SMTP is configured [admin.php:67-73]().

For detailed configuration of registration flows and OIDC, see [User Management](#8.1).

Sources: [admin.php:44-120](), [scripts/admin.js:190-225]()

## User Administration

The `admin.php` page provides a centralized list of all users in the `user` table [admin.php:29-37]().

- **User Listing**: Displays `username` and `email` for every account, identifying the primary admin with a shield icon [admin.php:130-149]().
- **Account Deletion**: Administrators can remove users, which triggers a cascading delete of the user's data. This action requires confirmation [admin.php:151-158]().
- **Administrator Protection**: The primary administrator (ID 1) cannot be deleted through the UI [admin.php:159-166]().

For details on 2FA, password resets, and user permissions, see [User Management](#8.1).

Sources: [admin.php:126-170](), [scripts/admin.js:246-272]()

## System Maintenance and Backups

The administration panel serves as the primary hub for keeping Wallos healthy and up-to-date.

- **Manual Cron Execution**: Allows immediate execution of background tasks such as updating exchange rates or checking for updates [admin.php:336-377]().
- **Database Backups**: Generates a ZIP archive containing the `wallos.db` file via `endpoints/db/backup.php` [scripts/admin.js:95-135]().
- **Database Restoration**: Allows uploading a backup file via `endpoints/db/restore.php`. Upon success, it automatically triggers `endpoints/db/migrate.php` to ensure the schema is current before forcing a logout [scripts/admin.js:142-188]().

For details on backup schedules, logo cleanup, and the migration system, see [System Maintenance](#8.2).

### Administrative Data Flow

This diagram illustrates how the Admin UI interacts with the backend endpoints to manage the system state.

```mermaid
sequenceDiagram
    participant Admin as "Admin (Browser)"
    participant Script as "scripts/admin.js"
    participant EP as "endpoints/admin/saveopenregistrations.php"
    participant DB as "SQLite (admin table)"

    Admin->>Script: Click Save (Account Registrations)
    Script->>EP: POST (open_registrations, max_users, etc)
    EP->>DB: UPDATE admin SET registrations_open = ?, max_users = ?
    DB-->>EP: Rows Updated
    EP-->>Script: JSON {success: true, message: ...}
    Script->>Admin: showSuccessMessage()
```

Sources: [admin.php:115-118](), [scripts/admin.js:190-225](), [admin.php:12-14]()

### System Entity Mapping

Mapping between UI concepts and the underlying code structures.

```mermaid
classDiagram
    class AdminUI {
        +saveAccountRegistrationsButton()
        +saveSmtpSettingsButton()
        +backupDB()
        +restoreDB()
    }
    class AdminSettings {
        +registrations_open
        +max_users
        +login_disabled
        +smtp_address
    }
    class OAuthSettings {
        +oidc_oauth_enabled
        +client_id
        +issuer
    }
    AdminUI ..> AdminSettings : Updates via saveopenregistrations.php
    AdminUI ..> OAuthSettings : Updates via saveoidcsettings.php
```

Sources: [admin.php:12-23](), [scripts/admin.js:1-100](), [includes/oidc_settings.php:3-21]()

## SMTP and Notification Settings

Wallos uses PHPMailer for sending system emails. Administrators must configure these settings to enable features like password recovery and subscription alerts.

- **SMTP Configuration**: Includes server address, port, encryption (TLS/SSL), and credentials [admin.php:185-230]().
- **Testing**: A "Test SMTP Settings" button allows administrators to verify the configuration by sending a sample email via `endpoints/notifications/testemailnotifications.php` [scripts/admin.js:26-47]().

Sources: [admin.php:185-241](), [scripts/admin.js:49-93]()

## Child Pages

- [User Management](#8.1) — Detailed guide on OIDC/OAuth, 2FA setup, and registration security.
- [System Maintenance](#8.2) — Detailed guide on cron jobs, database migrations, and file cleanup.

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/admin/get_oidc_settings.php](api/admin/get_oidc_settings.php)
- [api/admin/set_disable_password_login.php](api/admin/set_disable_password_login.php)
- [api/subscriptions/get_subscriptions.php](api/subscriptions/get_subscriptions.php)
- [api/users/get_user.php](api/users/get_user.php)
- [cronjobs](cronjobs)
- [endpoints/admin/adduser.php](endpoints/admin/adduser.php)
- [endpoints/admin/deleteuser.php](endpoints/admin/deleteuser.php)
- [endpoints/admin/enableoidc.php](endpoints/admin/enableoidc.php)
- [endpoints/admin/saveoidcsettings.php](endpoints/admin/saveoidcsettings.php)
- [endpoints/cronjobs/cleanupresettokens.php](endpoints/cronjobs/cleanupresettokens.php)
- [endpoints/cronjobs/createdatabase.php](endpoints/cronjobs/createdatabase.php)
- [endpoints/cronjobs/validate.php](endpoints/cronjobs/validate.php)
- [endpoints/settings/deleteaccount.php](endpoints/settings/deleteaccount.php)
- [endpoints/user/disable_totp.php](endpoints/user/disable_totp.php)
- [endpoints/user/enable_totp.php](endpoints/user/enable_totp.php)
- [includes/checksession.php](includes/checksession.php)
- [includes/oidc/handle_oidc_callback.php](includes/oidc/handle_oidc_callback.php)
- [includes/oidc/oidc_login.php](includes/oidc/oidc_login.php)
- [libs/csrf.php](libs/csrf.php)
- [logout.php](logout.php)
- [passwordreset.php](passwordreset.php)
- [registration.php](registration.php)
- [scripts/common.js](scripts/common.js)
- [scripts/registration.js](scripts/registration.js)
- [scripts/theme.js](scripts/theme.js)
- [totp.php](totp.php)

</details>



## Overview

Wallos provides a robust multi-user system featuring data isolation, administrative controls, and modern authentication methods including OIDC and Two-Factor Authentication (TOTP). The system manages user lifecycles from registration and email verification to account deletion and data maintenance.

```mermaid
flowchart TD
    subgraph "Authentication & Identity"
        Login["login.php"]
        OIDC["oidc_login.php"]
        TOTP_Flow["totp.php"]
        Reg["registration.php"]
    end
    
    subgraph "Management Logic"
        AdminUI["admin.php"]
        AddUser["endpoints/admin/adduser.php"]
        DelUser["endpoints/admin/deleteuser.php"]
        SaveReg["endpoints/admin/saveopenregistrations.php"]
    end
    
    subgraph "Data Persistence"
        UserDB[("user table")]
        AuthDB[("oauth_settings table")]
        TOTPDB[("totp table")]
    end
    
    Reg --> UserDB
    AdminUI --> AddUser & DelUser & SaveReg
    AddUser --> UserDB
    Login --> OIDC
    OIDC --> AuthDB
    Login --> TOTP_Flow
    TOTP_Flow --> TOTPDB
```

Sources: [registration.php:29-59](), [totp.php:51-56](), [endpoints/admin/adduser.php:1-4]()

## User Authentication

### Login and Password Management
The standard login flow utilizes `password_hash` and `password_verify` for security. Administrators can disable standard password logins globally via the `password_login_disabled` setting in the OIDC configuration [endpoints/admin/saveoidcsettings.php:23]().

**Password Reset Flow:**
1. User requests a reset via `passwordreset.php` by providing an email [passwordreset.php:53-56]().
2. A unique 32-byte token is generated using `bin2hex(random_bytes(32))` [passwordreset.php:67]().
3. The token is stored in the `password_resets` table with a 1-hour expiration [passwordreset.php:83-88]().
4. A background cron job `cleanupresettokens.php` removes expired tokens daily [cronjobs:10]().

### OIDC / OAuth Configuration
Wallos supports OpenID Connect (OIDC) for Single Sign-On. Configuration is managed in the Admin panel and stored in the `oauth_settings` table [endpoints/admin/saveoidcsettings.php:91-95]().

Key parameters include:
- **User Identifier Field**: Typically `sub` or `email`, used to map the OIDC user to a Wallos account [endpoints/admin/saveoidcsettings.php:19]().
- **Auto-create User**: If enabled, users authenticated via OIDC who do not exist in Wallos are automatically created [endpoints/admin/saveoidcsettings.php:22]().
- **Redirect & Logout URLs**: Handles the handshake between Wallos and the Identity Provider [endpoints/admin/saveoidcsettings.php:17-18]().
- **SSRF Protection**: Endpoint URLs for Token and User Info are validated to ensure they do not target link-local or loopback addresses [endpoints/admin/saveoidcsettings.php:53-65]().

Sources: [passwordreset.php:63-74](), [endpoints/admin/saveoidcsettings.php:8-45](), [cronjobs:10]()

## Two-Factor Authentication (TOTP)

Wallos implements TOTP using the `OTPHP` library. Users can enable 2FA in their profile settings.

### Setup and Verification
- **Secret Generation**: A secret is stored in the `totp` table for the user [totp.php:51-55]().
- **Verification**: The `totp.php` script verifies the 6-digit code with a clock drift allowance [totp.php:73-75]().
- **Backup Codes**: Upon setup, static backup codes are generated and stored as a JSON array in the `totp` table [totp.php:56](). Using a backup code removes it from the array to prevent reuse [totp.php:79-87]().

```mermaid
sequenceDiagram
    participant U as User
    participant L as login.php
    participant T as totp.php
    participant DB as SQLite (wallos.db)

    U->>L: Submit Credentials
    L->>DB: Check if TOTP enabled
    DB-->>L: Enabled
    L->>T: Redirect with totp_user_id session
    U->>T: Enter 6-digit code
    T->>DB: Fetch totp_secret
    T->>T: Verify code using OTPHP
    alt Code Valid
        T->>U: Logged In
    else Code Invalid
        T->>DB: Check backup_codes JSON
        alt Backup Code Match
            T->>DB: Remove used code
            T->>U: Logged In
        end
    end
```

Sources: [totp.php:48-100](), [totp.php:113-128]()

## Administrative Controls

### Registration Settings
The administrator controls the entry points to the system:
- **Registrations Open**: Toggles whether new users can register via `registration.php` [registration.php:47-50]().
- **Max Users**: Sets a hard limit on the `user` table count. If reached, registrations are blocked [registration.php:52-58]().
- **Email Verification**: Managed via cron jobs; `sendverificationemails.php` processes the queue every 2 minutes [cronjobs:6]().

### User Lifecycle Management
- **Creation**: Admins can manually add users via `endpoints/admin/adduser.php`. This process automatically initializes a full set of default categories and payment methods for the new user [endpoints/admin/adduser.php:143-230]().
- **Deletion**: Handled by administrative endpoints. When a user is deleted, associated data in `login_tokens` is removed via `ON DELETE CASCADE` [endpoints/cronjobs/createdatabase.php:70]().
- **Login Disabled Mode**: Admins can force OIDC-only authentication by setting `password_login_disabled` [endpoints/admin/saveoidcsettings.php:23]().

Sources: [registration.php:42-59](), [endpoints/admin/adduser.php:110-130](), [cronjobs:6-7]()

## Data Structure and Flow

The system uses a relational SQLite structure to ensure data isolation. Most user-specific data is linked via `user_id`.

### Database Schema (User-Centric)
| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `user` | `id`, `username`, `email`, `password`, `main_currency` | Core user identity [endpoints/cronjobs/createdatabase.php:10-18]() |
| `login_tokens` | `user_id`, `token`, `timestamp` | "Remember Me" sessions [endpoints/cronjobs/createdatabase.php:66-71]() |
| `password_resets`| `user_id`, `token`, `email`, `created_at` | Password recovery [passwordreset.php:69-73]() |
| `totp` | `user_id`, `totp_secret`, `backup_codes` | 2FA configuration [totp.php:51-56]() |
| `oauth_settings` | `client_id`, `client_secret`, `token_url` | OIDC configuration [endpoints/admin/saveoidcsettings.php:92-95]() |

```mermaid
erDiagram
    USER ||--o{ SUBSCRIPTIONS : "owns"
    USER ||--o{ LOGIN_TOKENS : "has sessions"
    USER ||--o{ TOTP : "secures"
    USER ||--o{ PASSWORD_RESETS : "requests"
    USER {
        int id PK
        string username
        string email
        string password
    }
    SUBSCRIPTIONS {
        int id PK
        int user_id FK
        string name
    }
    TOTP {
        int user_id FK
        string totp_secret
        string backup_codes
    }
```

Sources: [endpoints/cronjobs/createdatabase.php:10-71](), [totp.php:51-56](), [passwordreset.php:69-73]()

## Maintenance and Security

### Setup Token
During the very first installation (when `userCount == 0`), Wallos generates a `setup_token.db` file [registration.php:35-40](). This token is required for sensitive operations like database restoration via `scripts/registration.js` [scripts/registration.js:154-158]().

### Session Management
Wallos uses PHP sessions with `httponly` and `Samesite=Lax` cookies for security [includes/checksession.php:7-12]().
- **Remember Me**: Uses a `wallos_login` cookie containing `username|token|main_currency` [totp.php:121-126]().
- **Logout**: The `logout.php` script destroys the session, clears the `wallos_login` cookie, and deletes the token from the `login_tokens` table [logout.php:26-37]().
- **OIDC Logout**: If the user logged in via OIDC, they are redirected to the Provider's logout URL with a redirect URI back to Wallos [logout.php:39-42]().

Sources: [registration.php:35-40](), [logout.php:4-37](), [includes/checksession.php:4-13](), [scripts/registration.js:154-173]()

---

# Page: System Maintenance

# System Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/admin/get_admin_settings.php](api/admin/get_admin_settings.php)
- [api/admin/set_admin_settings.php](api/admin/set_admin_settings.php)
- [api/categories/get_categories.php](api/categories/get_categories.php)
- [endpoints/admin/deleteunusedlogos.php](endpoints/admin/deleteunusedlogos.php)
- [endpoints/admin/savesecuritysettings.php](endpoints/admin/savesecuritysettings.php)
- [endpoints/admin/savesmtpsettings.php](endpoints/admin/savesmtpsettings.php)
- [endpoints/db/import.php](endpoints/db/import.php)
- [endpoints/db/migrate.php](endpoints/db/migrate.php)
- [endpoints/db/restore.php](endpoints/db/restore.php)
- [includes/ssrf_helper.php](includes/ssrf_helper.php)
- [migrations/000002.php](migrations/000002.php)
- [migrations/000038.php](migrations/000038.php)
- [nginx.conf](nginx.conf)
- [nginx.default.conf](nginx.default.conf)

</details>



This document provides detailed information about system maintenance tasks in Wallos, including database backup and restore, the migration system, automated background tasks (cron jobs), update management, and file system cleanup.

## Overview of Maintenance Tasks

Wallos includes several maintenance tasks that administrators manage via the admin interface to ensure system integrity and data accuracy.

```mermaid
flowchart TD
    Maintenance["System Maintenance"] --> BackupRestore["Backup & Restore"]
    Maintenance --> CronJobs["Cron Job Management"]
    Maintenance --> Updates["Update Tracking"]
    Maintenance --> Cleanup["File System Cleanup"]
    Maintenance --> Security["SSRF & Security Settings"]
    
    subgraph "Code Entities"
        BackupRestore --> backup_php["endpoints/db/backup.php"]
        BackupRestore --> restore_php["endpoints/db/restore.php"]
        BackupRestore --> import_php["endpoints/db/import.php"]
        CronJobs --> cron_dir["endpoints/cronjobs/"]
        Updates --> check_updates["endpoints/cronjobs/checkforupdates.php"]
        Cleanup --> delete_logos["endpoints/admin/deleteunusedlogos.php"]
        Security --> ssrf_helper["includes/ssrf_helper.php"]
    end
```

Sources: [endpoints/db/migrate.php:19-24](), [endpoints/db/import.php:4-11](), [includes/ssrf_helper.php:1-19]()

## Database Backup and Restore

Wallos provides a built-in mechanism to bundle the SQLite database and custom logos into a single archive.

### Backup Process
The backup process is initiated from the Admin panel and handled by `endpoints/db/backup.php`. It creates a ZIP file containing:
1. The primary database file: `db/wallos.db`.
2. The user-uploaded logos directory: `images/uploads/logos/`.

The resulting file is saved in the `.tmp/` directory before being served to the user for download.

### Restore Process (Admin and Setup Token)
There are two ways to restore a database in Wallos:

1.  **Admin Restore**: Handled by `endpoints/db/restore.php`. It requires an active admin session verified by `includes/validate_endpoint_admin.php`. It validates the ZIP content for path traversal (Zip Slip) before extraction [endpoints/db/restore.php:31-41](). After replacing `wallos.db` and logos, it clears the `.tmp` folder [endpoints/db/restore.php:88]().
2.  **Setup Token Restore**: Used during initial installation via `endpoints/db/import.php`. It verifies that the `user` table is empty [endpoints/db/import.php:4-11]() and that a provided `setup_token` matches the one stored in `db/setup_token.db` [endpoints/db/import.php:13-21]().

```mermaid
sequenceDiagram
    participant Admin as "Admin/User"
    participant Import as "endpoints/db/import.php"
    participant Restore as "endpoints/db/restore.php"
    participant FS as "File System (.tmp/restore/)"
    participant DB as "db/wallos.db"

    Admin->>Restore: Upload ZIP (Authenticated)
    Note over Restore: Path Traversal Check
    Restore->>FS: Extract to .tmp/restore/
    Restore->>DB: Replace wallos.db
    Restore->>FS: Replace images/uploads/logos/
    Restore->>Admin: Success Response

    Note over Admin, Import: Initial Setup Path
    Admin->>Import: Upload ZIP + setup_token
    Import->>Import: Check user count == 0
    Import->>Import: Verify setup_token.db
    Import->>DB: Replace wallos.db
    Import->>Import: Trigger run_migrations.php
```

Sources: [endpoints/db/restore.php:1-101](), [endpoints/db/import.php:4-121](), [endpoints/db/import.php:115]()

## Migration System

Wallos uses an incremental migration system to manage schema changes. Migrations are stored as numbered PHP files in the `migrations/` directory.

The function `run_migrations.php` (included by `endpoints/db/migrate.php` and `endpoints/db/import.php`) iterates through these files. For example, migration `000038.php` adds OIDC columns to the `admin` and `user` tables and creates the `oauth_settings` table [migrations/000038.php:6-39]().

Sources: [endpoints/db/migrate.php:26](), [migrations/000038.php:1-40](), [migrations/000002.php:1-12]()

## Automated Background Tasks (Cron Jobs)

Wallos relies on several PHP scripts designed to be executed via system cron. These scripts utilize `includes/connect_endpoint_crontabs.php` to handle database connectivity outside of a standard web session.

| Script | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `updatenextpayment.php` | Calculates the next billing date for active subscriptions. | Iterates subscriptions and adds intervals until the date is in the future. |
| `storetotalyearlycost.php` | Records a snapshot of annual commitment. | Converts all costs to `main_currency` and stores in `total_yearly_cost`. |
| `checkforupdates.php` | Checks GitHub for new releases. | Compares local version with the latest remote tag. |
| `migrate.php` | Runs pending migrations. | Can be called via CLI to update the schema [endpoints/db/migrate.php:19](). |

Sources: [endpoints/db/migrate.php:11-24]()

## System Configuration & Security

The `admin` table stores global settings managed via `api/admin/set_admin_settings.php`.

### SSRF Protection
Wallos implements Server-Side Request Forgery (SSRF) protection for webhooks, SMTP, and OIDC endpoints via `includes/ssrf_helper.php`.
*   **Allowlist**: Admins can define a `local_webhook_notifications_allowlist` [api/admin/set_admin_settings.php:19]().
*   **Validation**: The `validate_webhook_url_for_ssrf` function checks if a target IP is private (RFC 1918) or CGNAT (RFC 6598) and blocks access unless the host is explicitly allowed [includes/ssrf_helper.php:101-123]().
*   **Environment Management**: The allowlist can be managed via the `SSRF_ALLOWLIST` environment variable, which overrides database settings [includes/ssrf_helper.php:29-47]().

### SMTP Configuration
SMTP settings are validated before being saved to ensure they do not target forbidden internal addresses [endpoints/admin/savesmtpsettings.php:25-30]().

Sources: [includes/ssrf_helper.php:54-64](), [api/admin/set_admin_settings.php:143-162](), [endpoints/admin/savesecuritysettings.php:1-45]()

## File System Maintenance

### Orphaned Logo Cleanup
Custom logos are stored in `images/uploads/logos/`. The system provides a cleanup mechanism (via `endpoints/admin/deleteunusedlogos.php`) to remove files that are no longer referenced in the `subscriptions` or `payment_methods` tables.

### Nginx Configuration
The `nginx.conf` and `nginx.default.conf` files include security rules to prevent direct access to sensitive files:
*   Denies access to `.db` files [nginx.conf:41-44]().
*   Prevents execution of PHP files within the logos directory [nginx.conf:46-49]().
*   Blocks access to the `includes/` directory [nginx.conf:56-59]().

Sources: [nginx.conf:41-60]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [includes/getdbkeys.php](includes/getdbkeys.php)
- [includes/getsettings.php](includes/getsettings.php)

</details>



This document details the backend infrastructure of Wallos, a self-hosted subscription management application. It covers the database structure, PHP application architecture, API endpoints, request processing, and background jobs that power the application.

For database schema specifics, see [Database Schema](#9.1). For API endpoint details, see [API Endpoints](#9.2). For information about automated tasks, see [Cron Jobs](#9.3).

## 1. Overview of Backend Architecture

Wallos uses a straightforward PHP-based backend with a SQLite database for data persistence. The application follows a request-response model with a PHP-driven application layer that handles data processing, internationalization, user authentication, and subscription management.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client_Side ["Client Side"]
        Browser["Web Browser"]
    end

    subgraph Server_Side ["Server Side"]
        WebServer["Web Server (Apache/Nginx)"]
        PHP_App["PHP Application (index.php)"]
        SQLite_DB[("SQLite Database (wallos.db)")]
        I18N_System["Internationalization (getlang.php)"]
        Cron_Tasks["Cron Jobs (endpoints/cronjobs/)"]
    end

    Browser <--> WebServer
    WebServer --> PHP_App
    PHP_App <--> SQLite_DB
    PHP_App --> I18N_System
    Cron_Tasks --> PHP_App
    Cron_Tasks --> SQLite_DB

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [includes/getsettings.php:3-56](), [includes/getdbkeys.php:1-59]()

## 2. Database Architecture

Wallos uses SQLite as its database engine, with the database file typically stored at `/db/wallos.db`. The schema includes tables for users, subscriptions, currencies, payment methods, and other application entities.

### 2.1 Key Database Tables and Relationships

```mermaid
erDiagram
    "user" ||--o{ "subscriptions" : "manages"
    "user" ||--o{ "household" : "defines"
    "user" ||--o{ "categories" : "customizes"
    "user" ||--o{ "currencies" : "tracks"
    "user" ||--o{ "payment_methods" : "configures"
    "user" ||--o{ "settings" : "has"
    "subscriptions" }o--|| "currencies" : "uses"
    "subscriptions" }o--|| "payment_methods" : "uses"
    "subscriptions" }o--|| "household" : "payer"
    "subscriptions" }o--|| "categories" : "belongs_to"
    
    "user" {
        int id PK
        text username
        text email
        text password
        text api_key
    }
    
    "subscriptions" {
        int id PK
        text name
        text logo
        real price
        int currency_id FK
        date next_payment
        int cycle FK
        int frequency
        int payment_method_id FK
        int payer_user_id FK
        int category_id FK
    }

    "settings" {
        int user_id FK
        int dark_theme
        text color_theme
        int monthly_price
        int convert_currency
    }

    "admin" {
        int login_disabled
        text latest_version
        int update_notification
    }
```

Sources: [includes/getsettings.php:3-62](), [includes/getdbkeys.php:4-52]()

For details, see [Database Schema](#9.1).

## 3. PHP Application Structure

The Wallos backend is built with PHP 8.3 and structured around functional directories.

### 3.1 Directory Structure

```mermaid
graph TD
    root["Root Directory"] --> entry["index.php / registration.php"]
    root --> includes["includes/ (Core Logic)"]
    root --> endpoints["endpoints/ (API & Logic)"]
    root --> db_dir["db/ (SQLite Storage)"]
    
    includes --> i18n_inc["i18n/ (Translations)"]
    includes --> oidc_inc["oidc/ (OIDC Auth)"]
    
    endpoints --> admin_ep["admin/ (User/System Mgmt)"]
    endpoints --> cron_ep["cronjobs/ (Scheduled Tasks)"]
    endpoints --> currency_ep["currency/ (Exchange Rates)"]
```

Sources: [includes/getsettings.php:1-64](), [includes/getdbkeys.php:1-59]()

## 4. Request Processing Flow

Wallos handles requests through direct page loads and AJAX calls to endpoints. 

### 4.1 Configuration and State
The application state for a request is often initialized by fetching user-specific and system-wide settings.
*   `includes/getsettings.php`: Loads user preferences like `dark_theme`, `color_theme`, and global `admin` settings like `login_disabled`.
*   `includes/getdbkeys.php`: Populates arrays for `currencies`, `members` (household), `payment_methods`, and `categories` to be used in the UI.

Sources: [includes/getsettings.php:3-12](), [includes/getdbkeys.php:3-44]()

## 5. API Endpoints

The API is functional and organized by domain. It supports subscription CRUD, user management, and system settings. The application includes a "v2.0" API with expanded write endpoints.

| Endpoint Category | Purpose |
| :--- | :--- |
| **Admin** | User management and system maintenance |
| **Currency** | Exchange rate management and Fixer API integration |
| **Cron** | Automated system tasks and maintenance |
| **API v2.0** | Public-facing REST API for external integrations |

Sources: [CHANGELOG.md:100-100](), [includes/getsettings.php:54-62]()

For details, see [API Endpoints](#9.2).

## 6. Internationalization System

Wallos supports multiple languages via a PHP-based translation array and client-side JavaScript objects.
*   **Server-side**: Uses `$i18n` array loaded based on user selection or browser headers.
*   **Client-side**: Uses JS objects in `scripts/i18n/` to support dynamic UI updates and toast notifications.

Sources: [CHANGELOG.md:22-22](), [CHANGELOG.md:58-58]()

## 7. Background Processing

Automated tasks (Cron Jobs) maintain data integrity, such as updating exchange rates or calculating next payment dates.

### 7.1 Key Background Tasks
*   **Currency Updates**: Fetches latest rates to allow for `convert_currency` features.
*   **Subscription Maintenance**: Updates `next_payment` dates after a payment period passes.
*   **Notifications**: Triggers emails or webhooks for upcoming subscription renewals.

Sources: [includes/getsettings.php:25-25](), [CHANGELOG.md:111-113]()

For details, see [Cron Jobs](#9.3).

## 8. Core Calculations

The backend performs several critical calculations for the dashboard and statistics:
*   **Monthly Price Normalization**: Converts various billing cycles into a standard monthly view if `monthly_price` is enabled in settings.
*   **Currency Conversion**: Converts subscription prices to the user's `main_currency` using stored exchange rates.

Sources: [includes/getsettings.php:23-25](), [includes/getdbkeys.php:3-11]()

## 9. Data Flow Diagram: Settings Initialization

This diagram bridges the "User Settings" concept to the specific code entities that load and map them during a backend request.

```mermaid
sequenceDiagram
    participant DB as "Code: wallos.db"
    participant GS as "Code: includes/getsettings.php"
    participant UI as "Code: Frontend (CSS/JS)"
    
    GS->>DB: SELECT * FROM settings WHERE user_id = :userId
    DB-->>GS: dark_theme, color_theme, monthly_price
    Note over GS: Map dark_theme (0,1,2) to 'light', 'dark', 'automatic'
    GS->>DB: SELECT * FROM custom_colors WHERE user_id = :userId
    GS->>DB: SELECT * FROM admin
    GS-->>UI: $settings array (theme, color_theme, disableLogin)
    Note over UI: Apply CSS variables based on color_theme
```

Sources: [includes/getsettings.php:3-23](), [includes/getsettings.php:35-62]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [endpoints/admin/savesmtpsettings.php](endpoints/admin/savesmtpsettings.php)
- [endpoints/cronjobs/storetotalyearlycost.php](endpoints/cronjobs/storetotalyearlycost.php)
- [endpoints/db/import.php](endpoints/db/import.php)
- [endpoints/db/migrate.php](endpoints/db/migrate.php)
- [endpoints/db/restore.php](endpoints/db/restore.php)
- [endpoints/payments/sort.php](endpoints/payments/sort.php)
- [health.php](health.php)
- [migrations/000001.php](migrations/000001.php)
- [migrations/000002.php](migrations/000002.php)
- [migrations/000011.php](migrations/000011.php)
- [migrations/000035.php](migrations/000035.php)
- [migrations/000038.php](migrations/000038.php)
- [nginx.conf](nginx.conf)
- [nginx.default.conf](nginx.default.conf)
- [startup.sh](startup.sh)

</details>



This page documents the SQLite database schema used by Wallos for storing subscription data, user information, and related system settings. The database schema is the foundation of how Wallos organizes and maintains subscription information, currencies, payment cycles, and user settings.

## Overview

Wallos uses a SQLite database to store all data. The database file is located at `/db/wallos.db` and contains multiple tables that store different aspects of the system's data. The schema is designed to efficiently manage subscription information while providing support for features like multiple currencies, various payment cycles, notification settings, and user management.

The database is initialized via `endpoints/cronjobs/createdatabase.php` [endpoints/cronjobs/createdatabase.php:3-10]() and maintained through a sequential migration system located in the `migrations/` directory [includes/run_migrations.php:1-10]().

Sources: [endpoints/cronjobs/createdatabase.php:3-10](), [nginx.conf:41-44]()

## Database Schema Diagram

```mermaid
erDiagram
    "user" {
        int id PK
        text username
        text email
        text password
        int main_currency FK
        text avatar
        text language
        int budget
        text oidc_sub
    }
    
    "subscriptions" {
        int id PK
        text name
        text logo
        real price
        int currency_id FK
        date next_payment
        int cycle FK
        int frequency FK
        text notes
        int payment_method_id FK
        int payer_user_id FK
        int category_id FK
        boolean notify
        boolean inactive
    }
    
    "categories" {
        int id PK
        text name
        int "order"
        int user_id FK
    }
    
    "currencies" {
        int id PK
        text name
        text symbol
        text code
        text rate
        int user_id FK
    }
    
    "payment_methods" {
        int id PK
        text name
        text icon
        int "order"
        int user_id FK
        boolean enabled
    }
    
    "admin" {
        int registrations_open
        int max_users
        int oidc_oauth_enabled
        text smtp_address
        int smtp_port
        text encryption
        text smtp_username
        text smtp_password
        text from_email
    }

    "oauth_settings" {
        int id PK
        text name
        text client_id
        text client_secret
        text authorization_url
        text token_url
        text user_info_url
        text redirect_url
        text logout_url
        text user_identifier_field
        text scopes
        text auth_style
        int auto_create_user
        datetime created_at
        datetime updated_at
    }

    "total_yearly_cost" {
        int user_id FK
        date date
        float cost
        int currency FK
    }

    "serverchan_notifications" {
        boolean enabled
        text sendkey
        int user_id FK
    }
    
    "user" ||--o{ "subscriptions" : "manages"
    "user" ||--o{ "categories" : "owns"
    "user" ||--o{ "currencies" : "uses"
    "user" ||--o{ "payment_methods" : "configures"
    "user" ||--o{ "total_yearly_cost" : "tracks"
    "user" ||--o{ "serverchan_notifications" : "configures"
    "currencies" ||--o{ "subscriptions" : "denominated_in"
    "categories" ||--o{ "subscriptions" : "groups"
    "payment_methods" ||--o{ "subscriptions" : "paid_via"
```

Sources: [endpoints/cronjobs/createdatabase.php:10-104](), [migrations/000038.php:6-39](), [endpoints/cronjobs/storetotalyearlycost.php:72-78](), [endpoints/admin/savesmtpsettings.php:40-48]()

## Core Tables

### User Table
Stores credentials and global preferences for each user.
- **oidc_sub**: Added in migration 000038 to support OpenID Connect [migrations/000038.php:12-16]().
- **main_currency**: Links to the user's primary display currency [endpoints/cronjobs/createdatabase.php:17-17]().

### Subscriptions Table
The central table for tracking recurring costs.
- **inactive**: Boolean flag to toggle subscription tracking without deletion.
- **cycle/frequency**: Defines the billing period. For example, `cycle` 3 represents Monthly [endpoints/cronjobs/storetotalyearlycost.php:24-26]().

### Admin Table
Global system settings. This table includes SMTP configuration for system-wide notifications, such as `smtp_address`, `smtp_port`, and `encryption` [endpoints/admin/savesmtpsettings.php:40-47](). Migration 000038 added `oidc_oauth_enabled` [migrations/000038.php:6-10]().

### OAuth Settings Table
Introduced in migration 000038, the `oauth_settings` table stores configuration for external identity providers, including client IDs, secrets, and endpoint URLs [migrations/000038.php:23-39]().

## Migration System

Wallos uses a versioned migration system to evolve the schema. Migrations are stored as PHP files in the `migrations/` directory and executed via `includes/run_migrations.php` [includes/run_migrations.php:1-5](). The system ensures the database is up-to-date whenever the application starts, specifically called within `startup.sh` [startup.sh:67-67]().

### Key Migrations
| Migration | Purpose |
| :--- | :--- |
| **000002** | Adds `enabled` column to `payment_methods` to allow soft-disabling [migrations/000002.php:5-11](). |
| **000038** | Introduces `oauth_settings` table and OIDC support columns [migrations/000038.php:2-5](). |
| **000042** | Adds `serverchan_notifications` table for external notification support. |

Sources: [endpoints/db/migrate.php:26-26](), [includes/run_migrations.php:1-10](), [startup.sh:67-67]()

## Code Entity Mapping

The following diagram maps high-level concepts to the specific code entities that manage the database interactions.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Setup["Initial Setup"]
        Update["Schema Updates"]
        Backup["Data Safety"]
    end

    subgraph "Code Entity Space"
        CreateDB["endpoints/cronjobs/createdatabase.php"]
        MigratePHP["endpoints/db/migrate.php"]
        RunMigrations["includes/run_migrations.php"]
        RestorePHP["endpoints/db/restore.php"]
        ImportPHP["endpoints/db/import.php"]
    end

    Setup --> CreateDB
    Update --> MigratePHP
    MigratePHP --> RunMigrations
    Backup --> RestorePHP
    Backup --> ImportPHP

    style CreateDB stroke-dasharray: 5 5
    style RunMigrations stroke-dasharray: 5 5
```

Sources: [endpoints/cronjobs/createdatabase.php:1-10](), [endpoints/db/migrate.php:26-26](), [endpoints/db/restore.php:1-4](), [endpoints/db/import.php:1-15]()

## Database Lifecycle Flow

The database state is managed through various lifecycle events, from container startup to maintenance.

```mermaid
sequenceDiagram
    participant S as startup.sh
    participant C as createdatabase.php
    participant M as migrate.php
    participant R as run_migrations.php
    participant DB as wallos.db

    S->>C: Execute via PHP CLI
    C->>DB: Create tables if NOT EXISTS
    S->>M: Execute via PHP CLI
    M->>R: Include run_migrations.php
    R->>DB: Check PRAGMA user_version
    loop Migration Files
        R->>DB: Apply 000001.php...000053.php
    end
    S->>DB: chmod/chown /db directory
```

Sources: [startup.sh:64-71](), [endpoints/db/migrate.php:26-26](), [includes/run_migrations.php:1-10]()

## Maintenance and Security
- **Access Control**: The `nginx.conf` explicitly denies access to `.db` files to prevent database leakage [nginx.conf:41-44]().
- **Restoration**: The `endpoints/db/import.php` script allows restoring a database from a ZIP backup but requires a `setup_token` if no users exist [endpoints/db/import.php:13-21](). It performs a full database replacement by unlinking the existing `wallos.db` and renaming the extracted file [endpoints/db/import.php:59-67]().
- **Integrity**: During restoration, `ZipArchive` entries are validated to prevent path traversal (Zip Slip) [endpoints/db/restore.php:31-41]().
- **Cleanup**: The `emptyRestoreFolder()` function in `restore.php` and `import.php` manages temporary files during database replacement [endpoints/db/restore.php:5-16](), [endpoints/db/import.php:23-33]().

Sources: [nginx.conf:41-44](), [endpoints/db/import.php:13-21](), [endpoints/db/import.php:59-67](), [endpoints/db/restore.php:5-16](), [endpoints/db/restore.php:31-41]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/admin/get_admin_settings.php](api/admin/get_admin_settings.php)
- [api/categories/get_categories.php](api/categories/get_categories.php)
- [api/currencies/get_currencies.php](api/currencies/get_currencies.php)
- [api/fixer/get_fixer.php](api/fixer/get_fixer.php)
- [api/household/get_household.php](api/household/get_household.php)
- [api/notifications/get_notification_settings.php](api/notifications/get_notification_settings.php)
- [api/payment_methods/get_payment_methods.php](api/payment_methods/get_payment_methods.php)
- [api/settings/get_settings.php](api/settings/get_settings.php)
- [api/subscriptions/get_ical_feed.php](api/subscriptions/get_ical_feed.php)
- [api/subscriptions/get_monthly_cost.php](api/subscriptions/get_monthly_cost.php)
- [api/subscriptions/get_period_budget.php](api/subscriptions/get_period_budget.php)
- [api/subscriptions/get_subscriptions.php](api/subscriptions/get_subscriptions.php)
- [api/users/get_user.php](api/users/get_user.php)
- [api/users/set_budget.php](api/users/set_budget.php)
- [endpoints/subscription/exportcalendar.php](endpoints/subscription/exportcalendar.php)
- [endpoints/subscription/getcalendar.php](endpoints/subscription/getcalendar.php)
- [includes/budget_period_calculations.php](includes/budget_period_calculations.php)
- [scripts/calendar.js](scripts/calendar.js)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Wallos REST API endpoints located under the `api/` directory. These endpoints enable programmatic access to subscription data, cost calculations, user profiles, and system settings using API key authentication. They are designed for integration with external tools, mobile applications, or custom dashboards.

For internal application logic and session-based endpoints, refer to the [Backend Architecture](#9) section.

## Authentication

Authentication for all public API endpoints is handled via a user-specific API key. The key can be passed as a request parameter named `api_key` or `apiKey`.

### Authentication Logic
When a request is received, the system queries the `user` table to validate the provided key. If no user is found, the API returns a `success: false` response with an "Invalid API key" title.

Sources: [api/subscriptions/get_subscriptions.php:101-141](), [api/users/get_user.php:40-67]()

## API Architecture

### Data Flow Diagram
The following diagram illustrates how a public API request is processed, from authentication to database interaction.

```mermaid
flowchart TD
    Client["Client/External App"] --> |"HTTP GET/POST + api_key"| API["API Endpoint (api/*)"]
    API --> Connect["connect_endpoint.php"]
    Connect --> DB[("SQLite DB")]
    
    subgraph "Processing Logic"
        API --> Auth["Validate API Key"]
        Auth --> |"Success"| Fetch["Fetch Data from Tables"]
        Fetch --> Conv["Currency Conversion (Optional)"]
        Conv --> Format["Format JSON/iCal Response"]
    end
    
    Format --> Client
    
    Auth -.-> |"Fails"| Err["Return 401/Error JSON"]
    Err --> Client
```

Sources: [api/subscriptions/get_subscriptions.php:95-141](), [api/subscriptions/get_ical_feed.php:11-60]()

### Code-to-Entity Mapping
This diagram maps the logical API operations to specific PHP files and database tables within the Wallos codebase.

```mermaid
flowchart LR
    subgraph "API Files"
        SUBS["api/subscriptions/get_subscriptions.php"]
        COST["api/subscriptions/get_monthly_cost.php"]
        ICAL["api/subscriptions/get_ical_feed.php"]
        USER["api/users/get_user.php"]
    end

    subgraph "Database Tables"
        T_USER[("user")]
        T_SUBS[("subscriptions")]
        T_CURR[("currencies")]
        T_HOUSE[("household")]
    end

    SUBS --> T_USER
    SUBS --> T_SUBS
    COST --> T_CURR
    ICAL --> T_SUBS
    USER --> T_USER
    
    T_SUBS -.-> |"payer_user_id"| T_HOUSE
    T_SUBS -.-> |"currency_id"| T_CURR
```

Sources: [api/subscriptions/get_subscriptions.php:127-142](), [api/subscriptions/get_monthly_cost.php:51-92](), [api/subscriptions/get_ical_feed.php:47-115](), [api/users/get_user.php:53-57]()

## Subscription Endpoints

### Get Subscriptions
**Endpoint:** `api/subscriptions/get_subscriptions.php`
**Method:** `GET` | `POST`

Returns a list of subscriptions for the authenticated user, with optional filtering and currency conversion.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `member` | string | null | Comma-separated IDs of household members. |
| `category` | integer | null | ID of the category to filter. |
| `payment_method` | integer | null | ID of the payment method to filter. |
| `state` | integer | null | 0 for active, 1 for inactive. |
| `sort` | string | `next_payment` | Sorting field (e.g., `name`, `price`, `alphanumeric`). |
| `convert_currency` | boolean | `false` | Convert all prices to the user's main currency. |

Sources: [api/subscriptions/get_subscriptions.php:3-12]()

### Get Monthly Cost
**Endpoint:** `api/subscriptions/get_monthly_cost.php`
**Method:** `GET` | `POST`

Calculates the total cost for a specific month and year, accounting for payment cycles (Days, Weeks, Months, Years) and frequencies.

**Logic:** The endpoint iterates through all active subscriptions and calculates how many times a payment occurs within the requested month using the `next_payment` date and the `cycle` increment string.

Sources: [api/subscriptions/get_monthly_cost.php:3-27](), [api/subscriptions/get_monthly_cost.php:116-158]()

### Get iCalendar Feed
**Endpoint:** `api/subscriptions/get_ical_feed.php`
**Method:** `GET` | `POST`

Generates a downloadable `.ics` file containing all active subscriptions.

**Implementation Details:**
- **UID Generation:** Created using the format `wallos-subscription-{id}@wallos`. [api/subscriptions/get_ical_feed.php:176-176]()
- **Alarms:** Includes a `VALARM` block with a trigger based on the subscription's `notify_days_before` setting or the global default. [api/subscriptions/get_ical_feed.php:173-173]()
- **Content Type:** Returns `text/calendar; charset=utf-8`. [api/subscriptions/get_ical_feed.php:159-159]()

Sources: [api/subscriptions/get_ical_feed.php:1-178]()

## User and Settings Endpoints

### Get User Profile
**Endpoint:** `api/users/get_user.php`
Returns details about the authenticated user, including budget, language, and main currency. Sensitive fields like `password` and `api_key` are masked with asterisks in the response.

Sources: [api/users/get_user.php:1-31](), [api/users/get_user.php:69-72]()

### Get Notification Settings
**Endpoint:** `api/notifications/get_notification_settings.php`
Aggregates settings from various notification tables (`email_notifications`, `discord_notifications`, `gotify_notifications`, etc.) for the user. All tokens and passwords are masked.

Sources: [api/notifications/get_notification_settings.php:13-36](), [api/notifications/get_notification_settings.php:89-189]()

### Admin Settings
**Endpoint:** `api/admin/get_admin_settings.php`
Accessible only by the admin user (ID 1). Returns global system settings such as registration status and SMTP configuration.

Sources: [api/admin/get_admin_settings.php:74-81]()

## Metadata Endpoints

These endpoints return arrays of auxiliary entities. Each entity includes an `in_use` boolean flag indicating if it is currently linked to any subscription.

| Endpoint | Data Returned | Source |
|----------|---------------|--------|
| `api/categories/get_categories.php` | List of categories and their display order. | [api/categories/get_categories.php:1-125]() |
| `api/currencies/get_currencies.php` | List of currencies and their current exchange rates. | [api/currencies/get_currencies.php:1-136]() |
| `api/payment_methods/get_payment_methods.php` | List of payment methods with icons and status. | [api/payment_methods/get_payment_methods.php:1-154]() |
| `api/household/get_household.php` | List of household members. | [api/household/get_household.php:1-118]() |

## Utility Endpoints

### Health Endpoint
**Endpoint:** `api/health/health.php`
Used for monitoring. It returns a simple JSON success response if the API and database connection are functional.

## Currency Conversion Implementation

The API provides a `getPriceConverted` helper function used across several endpoints to handle multi-currency environments.

```mermaid
flowchart LR
    Start["getPriceConverted(price, currency_id)"] --> Query["Fetch Rate from 'currencies' Table"]
    Query --> Rate{"Rate Found?"}
    Rate --> |"Yes"| Calc["Price / Rate"]
    Rate --> |"No"| Orig["Return Original Price"]
    Calc --> Return["Return Main Currency Value"]
    Orig --> Return
```

Sources: [api/subscriptions/get_subscriptions.php:111-124](), [api/subscriptions/get_ical_feed.php:30-44]()

## Response Format

All JSON endpoints follow a standard response structure:

```json
{
  "success": true,
  "title": "Endpoint Name",
  "data_key": [],
  "notes": []
}
```

- **success**: Boolean indicating if the request was processed without errors.
- **title**: A descriptive name for the returned data.
- **notes**: An array of strings containing warnings (e.g., "Exchange rates have not been updated").

Sources: [api/subscriptions/get_subscriptions.php:14-19](), [api/subscriptions/get_monthly_cost.php:100-103]()

---

# Page: Cron Jobs

# Cron Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cronjobs](cronjobs)
- [endpoints/ai/fetch_models.php](endpoints/ai/fetch_models.php)
- [endpoints/ai/generate_recommendations.php](endpoints/ai/generate_recommendations.php)
- [endpoints/ai/save_settings.php](endpoints/ai/save_settings.php)
- [endpoints/cronjobs/cleanupresettokens.php](endpoints/cronjobs/cleanupresettokens.php)
- [endpoints/cronjobs/sendcancellationnotifications.php](endpoints/cronjobs/sendcancellationnotifications.php)
- [endpoints/cronjobs/sendnotifications.php](endpoints/cronjobs/sendnotifications.php)
- [endpoints/cronjobs/sendresetpasswordemails.php](endpoints/cronjobs/sendresetpasswordemails.php)
- [endpoints/cronjobs/sendverificationemails.php](endpoints/cronjobs/sendverificationemails.php)
- [endpoints/cronjobs/settimezone.php](endpoints/cronjobs/settimezone.php)
- [endpoints/cronjobs/storetotalyearlycost.php](endpoints/cronjobs/storetotalyearlycost.php)
- [endpoints/cronjobs/updateexchange.php](endpoints/cronjobs/updateexchange.php)
- [endpoints/cronjobs/updatenextpayment.php](endpoints/cronjobs/updatenextpayment.php)
- [endpoints/logos/search.php](endpoints/logos/search.php)
- [endpoints/payments/search.php](endpoints/payments/search.php)
- [includes/ai_client.php](includes/ai_client.php)
- [includes/connect_endpoint_crontabs.php](includes/connect_endpoint_crontabs.php)
- [migrations/000035.php](migrations/000035.php)
- [passwordreset.php](passwordreset.php)
- [scripts/notifications.js](scripts/notifications.js)
- [scripts/settings.js](scripts/settings.js)
- [settings.php](settings.php)

</details>



This page documents the automated background tasks (cron jobs) in Wallos, their purpose, implementation, and configuration. These tasks handle critical system functions like sending notifications, updating exchange rates, and processing emails without requiring user intervention.

## Overview

Wallos depends on scheduled cron jobs to maintain several core functions. These background processes run at regular intervals to handle time-sensitive operations that keep the system functioning properly. In Docker environments, these are managed via `crond` and configured in a dedicated `cronjobs` file [cronjobs:1-12]().

```mermaid
graph TD
    subgraph "Cron Jobs System (Code Entity Space)"
        CronScheduler["crond (System)"]
        UPNP["updatenextpayment.php"]
        UNOT["sendnotifications.php"]
        UCAN["sendcancellationnotifications.php"]
        UEXC["updateexchange.php"]
        SVER["sendverificationemails.php"]
        SRES["sendresetpasswordemails.php"]
        GREC["generaterecommendations.php"]
        SYER["storetotalyearlycost.php"]
        CLUP["cleanupresettokens.php"]
    end
    
    subgraph "Database (wallos.db)"
        DB[("SQLite Database")]
        Subs["subscriptions table"]
        Notifs["notification_settings"]
        Currs["currencies table"]
        Users["user table"]
        Tokens["password_resets table"]
    end
    
    subgraph "External Services"
        EmailSMTP["PHPMailer / SMTP"]
        Webhooks["Discord/Telegram/Gotify/Ntfy"]
        Fixer["Fixer.io / APILayer"]
        AI["OpenAI / Gemini / Ollama"]
    end
    
    CronScheduler --> UPNP
    CronScheduler --> UNOT
    CronScheduler --> UEXC
    CronScheduler --> SVER
    CronScheduler --> GREC
    
    UPNP --> Subs
    UNOT --> Notifs
    UNOT --> Webhooks
    UEXC --> Currs
    UEXC --> Fixer
    SVER --> EmailSMTP
    GREC --> AI
    CLUP --> Tokens
```

Sources: [endpoints/cronjobs/sendnotifications.php:1-10](), [endpoints/cronjobs/updateexchange.php:1-5](), [cronjobs:1-12](), [endpoints/cronjobs/updatenextpayment.php:1-10]()

## Key Cron Jobs

Wallos implements several cron jobs, each responsible for a specific system function. The default schedules are defined in the repository's cron configuration [cronjobs:1-12]().

| Script | Purpose | Default Schedule |
|--------|---------|---------------------|
| `updatenextpayment.php` | Calculates and updates the next billing date for active subscriptions | Daily (01:00) |
| `updateexchange.php` | Fetches latest rates from Fixer/APILayer and updates currency table | Daily (02:00) |
| `sendcancellationnotifications.php` | Alerts users about subscriptions that need to be cancelled | Daily (08:00) |
| `sendnotifications.php` | Sends reminders for upcoming payments | Daily (09:00) |
| `sendverificationemails.php` | Sends pending account verification emails | Every 2 mins |
| `sendresetpasswordemails.php` | Sends pending password reset links | Every 2 mins |
| `checkforupdates.php` | Checks GitHub for new Wallos versions | Every 6 hours |
| `storetotalyearlycost.php` | Archives current yearly cost for historical tracking | Weekly (Mon 01:30) |
| `generaterecommendations.php` | Triggers AI analysis for subscription optimization | Weekly/Monthly |
| `cleanupresettokens.php` | Removes expired password reset tokens from the database | Daily (03:00) |

Sources: [cronjobs:1-12](), [endpoints/cronjobs/updatenextpayment.php:1-73](), [endpoints/cronjobs/updateexchange.php:14-110]()

## Notification System

### Payment Notification Process

The `sendnotifications.php` script iterates through all users and their subscriptions to determine if a notification is due based on the user's `notification_settings` [endpoints/cronjobs/sendnotifications.php:103-116]().

```mermaid
sequenceDiagram
    participant Cron as "sendnotifications.php"
    participant DB as "wallos.db"
    participant PHPM as "PHPMailer"
    participant API as "External APIs"
    
    Cron->>DB: "SELECT id, username FROM user"
    loop For each user
        Cron->>DB: "Get notification_settings (days before)"
        Cron->>DB: "Check enabled channels (email, discord, etc.)"
        Cron->>DB: "SELECT subscriptions WHERE notify=1"
        loop For each subscription
            Cron->>Cron: "Calculate diff between now and next_payment"
            Note over Cron: "If diff == user preference"
            Cron->>API: "Send to Discord/Telegram/Gotify/etc."
            Cron->>PHPM: "Send via SMTP"
        end
    end
```

Sources: [endpoints/cronjobs/sendnotifications.php:27-186](), [endpoints/cronjobs/sendnotifications.php:56-82]()

### Content Processing
The system uses `CurrencyFormatter` to ensure prices are correctly localized in notifications [endpoints/cronjobs/sendnotifications.php:14](). It handles formatting via `formatPrice` which replaces currency codes with symbols [endpoints/cronjobs/sendnotifications.php:44-54]().

## Currency and Payment Updates

### Next Payment Calculation
The `updatenextpayment.php` script is responsible for advancing the `next_payment` date for subscriptions that have passed their billing date [endpoints/cronjobs/updatenextpayment.php:23-30](). It supports Daily, Weekly, Monthly, and Yearly cycles [endpoints/cronjobs/updatenextpayment.php:36-44](). It iterates through intervals until the `nextPaymentDate` is in the future [endpoints/cronjobs/updatenextpayment.php:49-51]().

### Exchange Rate Synchronization
The `updateexchange.php` script updates the `rate` column in the `currencies` table [endpoints/cronjobs/updateexchange.php:76-80](). It calculates rates relative to the user's `main_currency` by first fetching rates against a EUR base from the provider (Fixer or APILayer) [endpoints/cronjobs/updateexchange.php:51-68]().

Sources: [endpoints/cronjobs/updateexchange.php:14-101](), [endpoints/cronjobs/updatenextpayment.php:48-59]()

## AI Recommendations

The `generaterecommendations.php` script (triggered by cron or manually) processes user subscription data to provide cost-saving insights.

1.  **Data Collection**: Gathers active subscriptions, categories, and household members [endpoints/ai/generate_recommendations.php:45-90]().
2.  **AI Analysis**: Sends a detailed prompt to the configured AI provider (OpenAI, Gemini, OpenRouter, or Ollama) [endpoints/ai/generate_recommendations.php:119-158]().
3.  **Storage**: Extracts JSON recommendations and updates the `ai_recommendations` table [endpoints/ai/generate_recommendations.php:165-201]().

Sources: [endpoints/ai/generate_recommendations.php:1-165](), [endpoints/ai/save_settings.php:9-15]()

## Implementation Details

### Environment Compatibility
All cron scripts check the Server API (`php_sapi_name()`). If running via CLI, they output plain text timestamps; if via web, they include HTML line breaks for readability [endpoints/cronjobs/sendnotifications.php:19-24]().

### Security and Validation
- **SSRF Protection**: Webhook and AI host integrations use `validate_webhook_url_for_ssrf` to prevent internal network scanning [endpoints/ai/fetch_models.php:61](), [endpoints/ai/save_settings.php:52]().
- **Token Cleanup**: `cleanupresettokens.php` removes expired password reset tokens from the `password_resets` table [passwordreset.php:120-122](), [cronjobs:10]().

### Password Reset Flow
The `sendresetpasswordemails.php` script handles the background delivery of reset links generated in `passwordreset.php` [passwordreset.php:67-73](). Tokens are valid for one hour [passwordreset.php:101-105]().

Sources: [passwordreset.php:53-133](), [endpoints/ai/fetch_models.php:21-32]()

## Troubleshooting

### Logs
In Docker, cron outputs are often redirected to log files for persistence.
- `updatenextpayment.log`
- `updateexchange.log`
- `sendnotifications.log`

### Common Configuration Issues
1.  **Timezone**: The `settimezone.php` script is included by most cron jobs to ensure schedules align with the user's configured environment [endpoints/cronjobs/sendnotifications.php:17](), [endpoints/cronjobs/updateexchange.php:5]().
2.  **API Keys**: `updateexchange.php` will skip updates if no Fixer.io or APILayer key is provided in the `fixer` table [endpoints/cronjobs/updateexchange.php:102-109]().
3.  **SMTP**: Password reset and verification emails require valid SMTP settings in the `admin` table [passwordreset.php:41-46]().

Sources: [endpoints/cronjobs/settimezone.php:1-10](), [endpoints/cronjobs/updateexchange.php:22-33](), [passwordreset.php:40-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [admin.php](admin.php)
- [docker-compose.yaml](docker-compose.yaml)
- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [includes/header.php](includes/header.php)
- [includes/i18n/ar.php](includes/i18n/ar.php)
- [includes/i18n/de.php](includes/i18n/de.php)
- [includes/i18n/en.php](includes/i18n/en.php)
- [includes/i18n/languages.php](includes/i18n/languages.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [includes/oidc_settings.php](includes/oidc_settings.php)
- [index.php](index.php)
- [login.php](login.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [scripts/i18n/ar.js](scripts/i18n/ar.js)
- [scripts/i18n/hu.js](scripts/i18n/hu.js)
- [scripts/i18n/ro.js](scripts/i18n/ro.js)
- [service-worker.js](service-worker.js)
- [stats.php](stats.php)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the Wallos codebase. It serves as a reference for engineers to understand the implementation details and data flow of the subscription management system.

## Core Concepts

### Subscription Lifecycle
Wallos tracks recurring expenses through a defined lifecycle. Subscriptions can be active, inactive, or one-time purchases.

*   **Billing Cycle**: The frequency of payment (Daily, Weekly, Monthly, Yearly, or One-time). Logic for display is handled in `getBillingCycle` [includes/list_subscriptions.php:5-19]().
*   **Next Payment**: A calculated date field in the `subscriptions` table representing the next expected charge. It is automatically incremented by cron jobs after a payment date passes [README.md:108-108]().
*   **Inactive**: A boolean state (`inactive = 1`) where a subscription is kept in the database but excluded from active cost calculations and notifications [index.php:76-76](), [endpoints/subscriptions/get.php:86-89]().
*   **Lifetime/One-time**: Subscriptions with a `cycle` value of `5`. These do not have recurring "next payment" dates and are typically sorted to the bottom of lists [includes/list_subscriptions.php:16-17](), [includes/list_subscriptions.php:175-176]().
*   **Auto Renewal**: A boolean (`auto_renew`) determining if a subscription's `next_payment` should be automatically advanced by the system or if it requires manual user intervention [index.php:85-85](), [endpoints/subscriptions/get.php:195-195]().

### Financial Logic
*   **Main Currency**: The primary currency chosen by the user for the dashboard and statistics. All other subscription costs are converted to this currency using exchange rates [stats.php:7-15]().
*   **Fixer API**: An external service used to fetch real-time exchange rates. Integration logic is found in the currency update cron job [README.md:51-51](), [README.md:109-109]().
*   **Monthly Budget**: A user-defined limit used to calculate "Budget Used" percentages and "Over Budget" warnings in the dashboard and statistics views [index.php:137-144]().

## Codebase Terminology

### AI Recommendations
Wallos integrates with LLMs (OpenAI ChatGPT, Google Gemini, or local Ollama) to analyze spending habits and suggest optimizations.
*   **Implementation**: Logic resides in `generaterecommendations.php` [README.md:116-117]().
*   **Frontend**: Displayed on the dashboard and managed via `scripts/dashboard.js` [scripts/dashboard.js:11-48]().
*   **Storage**: Recommendations are stored in the `ai_recommendations` table [index.php:97-103]().

### PWA (Progressive Web App)
Wallos is designed to be installable on mobile devices with offline capabilities and a native-app feel.
*   **Service Worker**: Manages caching strategies using three distinct caches: `STATIC_CACHE` (assets), `PAGES_CACHE` (PHP views), and `LOGOS_CACHE` (subscription icons) [service-worker.js:1-3]().
*   **Manifest**: Defines the app's appearance, icons, and theme colors [service-worker.js:6-6]().

### I18n (Internationalization)
The system uses a dual-layer translation approach to support multiple languages.
*   **Server-side**: PHP-based translations using the `$i18n` array [includes/i18n/languages.php:1-34](). It includes a fallback mechanism to English [index.php:51-60]().
*   **Client-side**: JavaScript-based translations located in `scripts/i18n/` to handle dynamic UI updates, toasts, and confirmation dialogs [service-worker.js:41-68]().

## Technical Architecture Diagrams

### Data Flow: Subscription Cost Aggregation
This diagram shows how raw subscription data from the SQLite database is transformed into the statistics seen on the dashboard and stats pages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Subscription"
        "Exchange Rate"
        "Monthly Cost"
    end

    subgraph "Code Entity Space"
        DB_SUB["Table: subscriptions"]
        DB_CUR["Table: currencies"]
        CALC_S["stats_calculations.php"]
        CALC_L["getPriceConverted() in includes/list_subscriptions.php"]
        FORM["CurrencyFormatter::format()"]
        UI["stats.php"]
    end

    DB_SUB -->|price| CALC_S
    DB_CUR -->|rate| CALC_L
    CALC_L -->|converted_price| CALC_S
    CALC_S -->|total_monthly_cost| FORM
    FORM -->|formatted_string| UI
```
**Sources**: [includes/stats_calculations.php:1-17](), [includes/list_subscriptions.php:85-99](), [stats.php:7-15]().

### Process Flow: Authentication & Administration
This diagram maps the user management and authentication requirements to the code entities that handle them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Admin User"
        "User Registration"
        "OIDC Login"
    end

    subgraph "Code Entity Space"
        ADMIN["admin.php"]
        REG["registration.php"]
        OIDC["includes/oidc_settings.php"]
        DB_USER["Table: user"]
        DB_ADMIN["Table: admin"]
    end

    ADMIN -->|Checks isAdmin| DB_USER
    ADMIN -->|Reads Settings| DB_ADMIN
    ADMIN -->|Configures| OIDC
    REG -->|Creates| DB_USER
    OIDC -->|Authenticates| DB_USER
```
**Sources**: [admin.php:1-19](), [admin.php:29-37](), [includes/oidc_settings.php:1-10]().

## Database Schema & Migrations

Wallos uses SQLite for data persistence. The schema is evolved through a sequential migration system.

| Table | Purpose | Relevant File |
| :--- | :--- | :--- |
| `user` | Stores credentials, budget, main currency, and user preferences. | [index.php:69-72]() |
| `subscriptions` | Core data for recurring expenses (price, cycle, logo, etc.). | [endpoints/subscriptions/get.php:39-40]() |
| `currencies` | Stores ISO codes, symbols, and exchange rates. | [includes/list_subscriptions.php:85-90]() |
| `admin` | Global system settings (registrations, SMTP, server URL). | [admin.php:12-14]() |
| `ai_recommendations` | Stores generated suggestions for cost savings. | [index.php:97-98]() |

### Migration System
Migrations are PHP scripts that ensure the database schema matches the application version. They are executed automatically during registration or manually via the CLI.
*   **Migration Script**: `migrate.php` handles the execution of schema updates [README.md:126-129]().
*   **Version Tracking**: The system tracks migrations from `000001` to current (e.g., `000053`) [CHANGELOG.md:1-100]().

**Sources**: [README.md:100-105](), [admin.php:11-14](), [index.php:69-72]().