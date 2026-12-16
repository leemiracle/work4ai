<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 9 Backend Architecture · fetched 2026-11-12 -->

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

