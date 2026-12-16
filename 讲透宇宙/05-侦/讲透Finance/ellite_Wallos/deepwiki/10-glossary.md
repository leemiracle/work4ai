<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 10 Glossary · fetched 2026-11-12 -->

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