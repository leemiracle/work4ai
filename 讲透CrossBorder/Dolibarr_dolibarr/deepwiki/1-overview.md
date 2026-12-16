<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [dev/build/makepack-howto.md](dev/build/makepack-howto.md)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/parsemd.lib.php](htdocs/core/lib/parsemd.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/includes/parsedown/LICENSE.txt](htdocs/includes/parsedown/LICENSE.txt)
- [htdocs/includes/parsedown/Parsedown.php](htdocs/includes/parsedown/Parsedown.php)
- [htdocs/includes/parsedown/README.md](htdocs/includes/parsedown/README.md)
- [htdocs/includes/parsedown/composer.json](htdocs/includes/parsedown/composer.json)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/master.inc.php](htdocs/master.inc.php)
- [htdocs/modulebuilder/README.md](htdocs/modulebuilder/README.md)
- [htdocs/modulebuilder/template/ChangeLog.md](htdocs/modulebuilder/template/ChangeLog.md)
- [htdocs/modulebuilder/template/README.md](htdocs/modulebuilder/template/README.md)
- [htdocs/stripe/lib/stripe.lib.php](htdocs/stripe/lib/stripe.lib.php)
- [htdocs/theme/eldy/badges.inc.php](htdocs/theme/eldy/badges.inc.php)
- [htdocs/theme/eldy/btn.inc.php](htdocs/theme/eldy/btn.inc.php)
- [htdocs/theme/eldy/dropdown.inc.php](htdocs/theme/eldy/dropdown.inc.php)
- [htdocs/theme/eldy/global.inc.php](htdocs/theme/eldy/global.inc.php)
- [htdocs/theme/eldy/main_menu_fa_icons.inc.php](htdocs/theme/eldy/main_menu_fa_icons.inc.php)
- [htdocs/theme/eldy/progress.inc.php](htdocs/theme/eldy/progress.inc.php)
- [htdocs/theme/eldy/style.css.php](htdocs/theme/eldy/style.css.php)
- [htdocs/theme/eldy/theme_vars.inc.php](htdocs/theme/eldy/theme_vars.inc.php)
- [htdocs/theme/eldy/timeline.inc.php](htdocs/theme/eldy/timeline.inc.php)
- [htdocs/theme/md/badges.inc.php](htdocs/theme/md/badges.inc.php)
- [htdocs/theme/md/btn.inc.php](htdocs/theme/md/btn.inc.php)
- [htdocs/theme/md/dropdown.inc.php](htdocs/theme/md/dropdown.inc.php)
- [htdocs/theme/md/main_menu_fa_icons.inc.php](htdocs/theme/md/main_menu_fa_icons.inc.php)
- [htdocs/theme/md/style.css.php](htdocs/theme/md/style.css.php)
- [htdocs/theme/md/theme_vars.inc.php](htdocs/theme/md/theme_vars.inc.php)
- [test/phpunit/.gitignore](test/phpunit/.gitignore)
- [test/phpunit/SecurityTest.php](test/phpunit/SecurityTest.php)

</details>



Dolibarr is a PHP-based ERP/CRM system built on a modular architecture. This page provides a technical overview of the system's core infrastructure, bootstrap process, and architectural patterns. All GUI page requests begin by including [htdocs/main.inc.php:1-150](), which orchestrates the loading of [htdocs/filefunc.inc.php:1-200]() and [htdocs/master.inc.php:1-150]() to initialize the runtime environment.

The codebase is organized under the `htdocs/` directory. This overview focuses on how the major subsystems—configuration, database, translation, and business objects—interact to provide a unified enterprise platform.

Sources:
- [htdocs/main.inc.php:38-150]()
- [htdocs/filefunc.inc.php:29-190]()
- [htdocs/master.inc.php:1-150]()

## System Architecture Layers

**Layered Architecture Diagram**

```mermaid
graph TB
    subgraph "Core Foundation Layer"
        FileFuncInc["filefunc.inc.php<br/>Bootstrap & Conf<br/>DOL_DOCUMENT_ROOT"]
        MasterInc["master.inc.php<br/>Global Objects<br/>$conf, $db, $langs"]
        FunctionsLib["functions.lib.php<br/>GETPOST()<br/>getDolGlobalString()"]
        DoliDB["DoliDB Class<br/>Database Driver<br/>query(), fetch()"]
    end
    
    subgraph "Business Domain Layer"
        CommonObject["CommonObject<br/>Base Entity Class<br/>CRUD & Triggers"]
        Societe["Societe Class<br/>Third Parties<br/>societe.class.php"]
        Product["Product Class<br/>Products/Services<br/>product.class.php"]
        User["User Class<br/>Auth & Rights<br/>user.class.php"]
    end
    
    subgraph "Presentation Layer"
        HtmlForm["Form Class<br/>html.form.class.php<br/>UI Components"]
        ThemeSystem["Theme Engine<br/>style.css.php<br/>global.inc.php"]
        Templates["*.tpl.php<br/>UI Fragments<br/>objectline_create"]
    end
    
    subgraph "Extension System"
        HookManager["HookManager<br/>executeHooks()"]
        Triggers["Triggers<br/>call_trigger()"]
        ModuleDescriptor["modXxx.class.php<br/>Module Metadata"]
    end
    
    FileFuncInc --> MasterInc
    MasterInc --> FunctionsLib
    MasterInc --> DoliDB
    
    FunctionsLib --> CommonObject
    DoliDB --> CommonObject
    
    CommonObject --> Societe
    CommonObject --> Product
    CommonObject --> User
    
    CommonObject --> HtmlForm
    HtmlForm --> Templates
    ThemeSystem --> Templates
    
    FunctionsLib --> HookManager
    CommonObject --> Triggers
    ModuleDescriptor --> HookManager
```

The architecture follows a layered design where each layer depends on the foundation provided by the core files:

| Layer | Purpose | Key Files / Classes |
|-------|---------|---------------------|
| **Core Foundation** | Bootstrap, global variables, and utility functions. | [htdocs/filefunc.inc.php](), [htdocs/master.inc.php](), [htdocs/core/lib/functions.lib.php]() |
| **Business Domain** | Entity models following the Active Record pattern. | `CommonObject`, `Societe`, `Product`, `User` |
| **Presentation** | HTML component generation and CSS theming. | `Form` [htdocs/core/class/html.form.class.php:57](), [htdocs/theme/eldy/style.css.php]() |
| **Extension** | Intercepting execution flow via hooks and triggers. | `HookManager` [htdocs/master.inc.php:321](), `DolibarrModules` |

Sources:
- [htdocs/main.inc.php:75-150]()
- [htdocs/core/lib/functions.lib.php:48-51]()
- [htdocs/core/class/html.form.class.php:57-110]()

## Bootstrap and Request Lifecycle

The bootstrap sequence ensures that every page has access to the database, the current user's permissions, and the system configuration.

**Bootstrap Sequence Diagram**

```mermaid
sequenceDiagram
    participant Page as "Page (e.g. card.php)"
    participant Main as "main.inc.php"
    participant FileFunc as "filefunc.inc.php"
    participant Master as "master.inc.php"
    participant DB as "DoliDB ($db)"
    
    Page->>Main: require "main.inc.php"
    Main->>FileFunc: require "filefunc.inc.php"
    FileFunc->>FileFunc: Load conf/conf.php
    FileFunc->>FileFunc: Set DOL_DOCUMENT_ROOT
    FileFunc-->>Main: Configuration loaded
    
    Main->>Master: require "master.inc.php"
    Master->>DB: New DoliDB()
    Master->>Master: New Conf() -> $conf
    Master->>Master: New Translate() -> $langs
    Master->>Master: New User() -> $user
    Master->>DB: SELECT from llx_const
    DB-->>Master: Global constants
    Master-->>Main: Global objects ready ($db, $conf, $user, $langs)
    
    Main->>Main: restrictedArea() check
    Main-->>Page: Environment Initialized
```

### Global Objects
Dolibarr initializes six primary global objects during bootstrap:

| Global Variable | Class | Purpose | Initialized In |
|----------------|-------|---------|----------------|
| `$conf` | `Conf` | System configuration and module states. | [htdocs/master.inc.php:132]() |
| `$db` | `DoliDB` | Database handler (mysqli or pgsql). | [htdocs/master.inc.php:171]() |
| `$langs` | `Translate` | Translation and localization engine. | [htdocs/master.inc.php:280]() |
| `$user` | `User` | Current user info and permission rights. | [htdocs/master.inc.php:306]() |
| `$mysoc` | `Societe` | Information about the host company/entity. | [htdocs/master.inc.php:345]() |
| `$hookmanager` | `HookManager` | Manages execution of module hooks. | [htdocs/master.inc.php:321]() |

For details, see [Request Lifecycle](#1.2).

Sources:
- [htdocs/main.inc.php:75-150]()
- [htdocs/master.inc.php:130-350]()
- [htdocs/core/class/conf.class.php:34-150]()

## Directory Structure

The Dolibarr project follows a specific layout where business logic is grouped by functional module (e.g., `societe`, `product`, `compta`).

*   **`htdocs/`**: The web root containing all PHP files.
*   **`htdocs/core/`**: Framework core, including base classes (`class/`) and shared libraries (`lib/`).
*   **`htdocs/main.inc.php`**: The entry point for all GUI pages [htdocs/main.inc.php:38]().
*   **`htdocs/theme/`**: CSS and image assets for the UI [htdocs/theme/eldy/style.css.php:27]().

For details, see [Directory Structure](#1.1).

Sources:
- [htdocs/main.inc.php:38-41]()
- [htdocs/filefunc.inc.php:121-125]()
- [htdocs/theme/eldy/style.css.php:27-30]()

## Core Infrastructure Components

### Configuration System
The configuration is a multi-tier system. It starts with the `conf/conf.php` file for database credentials [htdocs/filefunc.inc.php:121](), followed by global settings stored in the `llx_const` table, which are loaded into the `$conf->global` object [htdocs/core/class/conf.class.php:49]().

### Security and Authentication
Security is handled at the start of the request lifecycle. This includes:
*   **CSRF Protection**: Tokens are checked early in [htdocs/main.inc.php]().
*   **WAF**: A Web Application Firewall is included via [htdocs/waf.inc.php:57]().
*   **Permissions**: The `restrictedArea()` function checks if a user has the rights to access a specific module or record [htdocs/core/lib/security.lib.php:28]().

### UI and Theming
The UI is generated using the `Form` class [htdocs/core/class/html.form.class.php:57](). Theming is dynamic; files like `style.css.php` [htdocs/theme/eldy/style.css.php:1]() use PHP to inject database-defined colors into CSS variables [htdocs/theme/eldy/global.inc.php:168-180]().

Sources:
- [htdocs/core/class/conf.class.php:34-50]()
- [htdocs/main.inc.php:57-60]()
- [htdocs/theme/eldy/global.inc.php:168-184]()
- [htdocs/core/lib/security.lib.php:25-31]()

## Navigation and Child Pages

This overview is the entry point for technical documentation. Detailed information is available in the following sections:

*   **[Directory Structure](#1.1)**: Breakdown of file locations and module organization.
*   **[Request Lifecycle](#1.2)**: Step-by-step execution flow from request to response.
*   **Core Infrastructure**: Details on [Common Functions and Libraries](#2.1), [Security and Authentication](#2.2), and [Configuration System](#2.3).
*   **Business Logic**: Deep dives into [CommonObject Architecture](#3.1), [Third Parties](#3.2), and [Commercial Workflow](#4).
*   **Integration**: Documentation for the [REST API](#11.1) and [Module System](#8).

---

