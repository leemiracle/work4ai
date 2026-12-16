<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 8 Administration · fetched 2026-11-12 -->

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

