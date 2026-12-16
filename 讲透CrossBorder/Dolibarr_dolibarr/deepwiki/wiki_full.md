# Page: Overview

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

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/accountancy/index.php](htdocs/accountancy/index.php)
- [htdocs/adherents/admin/member.php](htdocs/adherents/admin/member.php)
- [htdocs/adherents/admin/member_emails.php](htdocs/adherents/admin/member_emails.php)
- [htdocs/adherents/admin/member_extrafields.php](htdocs/adherents/admin/member_extrafields.php)
- [htdocs/adherents/admin/member_type_extrafields.php](htdocs/adherents/admin/member_type_extrafields.php)
- [htdocs/admin/modulehelp.php](htdocs/admin/modulehelp.php)
- [htdocs/admin/modules.php](htdocs/admin/modules.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/asset/admin/asset_extrafields.php](htdocs/asset/admin/asset_extrafields.php)
- [htdocs/asset/admin/assetmodel_extrafields.php](htdocs/asset/admin/assetmodel_extrafields.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/admin.lib.php](htdocs/core/lib/admin.lib.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/core/modules/DolibarrModules.class.php](htdocs/core/modules/DolibarrModules.class.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/index.php](htdocs/index.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/master.inc.php](htdocs/master.inc.php)
- [htdocs/stripe/lib/stripe.lib.php](htdocs/stripe/lib/stripe.lib.php)
- [htdocs/theme/eldy/badges.inc.php](htdocs/theme/eldy/badges.inc.php)
- [htdocs/theme/eldy/btn.inc.php](htdocs/theme/eldy/btn.inc.php)
- [htdocs/theme/eldy/dropdown.inc.php](htdocs/theme/eldy/dropdown.inc.php)
- [htdocs/theme/eldy/global.inc.php](htdocs/theme/eldy/global.inc.php)
- [htdocs/theme/eldy/info-box.inc.php](htdocs/theme/eldy/info-box.inc.php)
- [htdocs/theme/eldy/main_menu_fa_icons.inc.php](htdocs/theme/eldy/main_menu_fa_icons.inc.php)
- [htdocs/theme/eldy/progress.inc.php](htdocs/theme/eldy/progress.inc.php)
- [htdocs/theme/eldy/style.css.php](htdocs/theme/eldy/style.css.php)
- [htdocs/theme/eldy/theme_vars.inc.php](htdocs/theme/eldy/theme_vars.inc.php)
- [htdocs/theme/eldy/timeline.inc.php](htdocs/theme/eldy/timeline.inc.php)
- [htdocs/theme/md/badges.inc.php](htdocs/theme/md/badges.inc.php)
- [htdocs/theme/md/btn.inc.php](htdocs/theme/md/btn.inc.php)
- [htdocs/theme/md/dropdown.inc.php](htdocs/theme/md/dropdown.inc.php)
- [htdocs/theme/md/info-box.inc.php](htdocs/theme/md/info-box.inc.php)
- [htdocs/theme/md/main_menu_fa_icons.inc.php](htdocs/theme/md/main_menu_fa_icons.inc.php)
- [htdocs/theme/md/style.css.php](htdocs/theme/md/style.css.php)
- [htdocs/theme/md/theme_vars.inc.php](htdocs/theme/md/theme_vars.inc.php)
- [test/phpunit/.gitignore](test/phpunit/.gitignore)
- [test/phpunit/SecurityTest.php](test/phpunit/SecurityTest.php)

</details>



This document describes the organization of the Dolibarr codebase within the `htdocs/` directory, including the location of core framework files, modules, configuration, themes, and key entry points. For information about the request lifecycle and how these files are loaded, see [Request Lifecycle](#1.2).

---

## Top-Level Organization

The Dolibarr application is rooted in the `htdocs/` directory, which contains both the core framework and all business modules. The structure follows a flat module layout where each business domain (products, invoices, users, etc.) has its own top-level directory.

### Primary Directories

| Directory | Purpose |
|-----------|---------|
| `htdocs/core/` | Core framework classes, libraries, templates, and JavaScript |
| `htdocs/conf/` | Configuration files (contains `conf.php` after installation) |
| `htdocs/admin/` | System administration pages and module configuration |
| `htdocs/theme/` | UI themes (eldy, md, etc.) with CSS and images |
| `htdocs/includes/` | Third-party libraries (jQuery, ckeditor, etc.) |
| `htdocs/install/` | Installation wizard |
| Module directories | Business domain directories (see Module Organization below) |

**Directory Tree: Core Structure**

```mermaid
graph TD
    HTDOCS["htdocs/"]
    
    HTDOCS --> CONF["conf/<br/>Configuration"]
    HTDOCS --> CORE["core/<br/>Framework"]
    HTDOCS --> ADMIN["admin/<br/>Admin Pages"]
    HTDOCS --> THEME["theme/<br/>UI Themes"]
    HTDOCS --> INCLUDES["includes/<br/>3rd Party Libs"]
    HTDOCS --> INSTALL["install/<br/>Installer"]
    HTDOCS --> MODULES["[Module Dirs]<br/>Business Modules"]
    
    CORE --> CORE_CLASS["class/<br/>Core Classes"]
    CORE --> CORE_LIB["lib/<br/>Function Libraries"]
    CORE --> CORE_TPL["tpl/<br/>Templates"]
    CORE --> CORE_JS["js/<br/>JavaScript"]
    CORE --> CORE_AJAX["ajax/<br/>AJAX Handlers"]
    
    CORE_CLASS --> COMMONOBJECT["CommonObject<br/>Base Business Class"]
    CORE_CLASS --> CONF_CLASS["Conf<br/>Config Container"]
    CORE_CLASS --> FORM["Form<br/>Form Generation"]
    CORE_CLASS --> DOLIDB["DoliDB Classes<br/>Database Abstraction"]
    
    CORE_LIB --> FUNCTIONS["functions.lib.php<br/>1000+ Utilities"]
    CORE_LIB --> SECURITY["security.lib.php<br/>Security Functions"]
    
    MODULES --> PRODUCT["product/<br/>Products & Services"]
    MODULES --> SOCIETE["societe/<br/>Third Parties"]
    MODULES --> COMPTA["compta/<br/>Accounting"]
    MODULES --> USER["user/<br/>Users"]
```

**Sources:** 
- [htdocs/filefunc.inc.php:74-139]()
- [htdocs/main.inc.php:36-40]()
- [htdocs/core/class/conf.class.php:34-35]()

---

## Core Framework Directory (`htdocs/core/`)

The `core/` directory contains all framework-level code that is not specific to any business module. This is the foundation upon which all modules are built.

### Core Subdirectories

| Subdirectory | Contents | Key Classes/Files |
|--------------|----------|-----------|
| `core/class/` | Framework classes | `Conf`, `Form`, `CommonObject`, `DoliDB` |
| `core/lib/` | Function libraries | `functions.lib.php`, `security.lib.php`, `admin.lib.php` |
| `core/tpl/` | Reusable templates | `objectline_*.tpl.php`, `extrafields_*.tpl.php` |
| `core/js/` | JavaScript libraries | `lib_head.js.php`, `lib_foot.js.php` |
| `core/modules/` | Module descriptors | `DolibarrModules` base class |

**Sources:**
- [htdocs/core/class/html.form.class.php:57-58]()
- [htdocs/core/lib/functions.lib.php:48-51]()
- [htdocs/core/lib/security.lib.php:26-31]()
- [htdocs/core/modules/DolibarrModules.class.php:1-20]()

---

## Bootstrap and Initialization Files

Three key files in the `htdocs/` root orchestrate the initialization sequence. Every Dolibarr page includes one of these files to establish the runtime environment.

**Bootstrap File Hierarchy**

```mermaid
graph TB
    PAGE["Any Page<br/>(card.php, list.php)"]
    
    PAGE --> MAIN["main.inc.php<br/>GUI Bootstrap"]
    PAGE -.CLI/Scripts.-> MASTER["master.inc.php<br/>Core Init Only"]
    
    MAIN --> FILEFUNC["filefunc.inc.php<br/>Conf + Functions"]
    MASTER --> FILEFUNC
    
    FILEFUNC --> VERSION["version.inc.php<br/>DOL_VERSION"]
    FILEFUNC --> CONFPHP["conf/conf.php<br/>DB Credentials"]
    FILEFUNC --> FUNCTIONS["core/lib/functions.lib.php<br/>GETPOST, dol_syslog"]
    
    MAIN --> MASTERINC["include master.inc.php"]
    
    MASTERINC --> GLOBALS["Global Objects<br/>$conf, $db, $langs, $user"]
    MASTERINC --> LOADCONST["Load llx_const<br/>into $conf->global"]
    
    MAIN --> MENULOAD["MenuManager<br/>loadMenu()"]
```

### File Responsibilities

**`filefunc.inc.php`** - Configuration and function loading
- Includes `version.inc.php` to define `DOL_VERSION` [htdocs/filefunc.inc.php:36-36]().
- Includes `conf/conf.php` to load database credentials and paths [htdocs/filefunc.inc.php:133-133]().
- Defines core session management functions like `dol_session_start()` [htdocs/filefunc.inc.php:65-68]().

**`master.inc.php`** - Core runtime initialization
- Instantiates the `Conf` class into the global `$conf` object [htdocs/master.inc.php:150-150]().
- Creates the database handler `$db` [htdocs/master.inc.php:150-150]().
- Loads system constants from the database into `$conf->global` [htdocs/master.inc.php:150-150]().

**`main.inc.php`** - GUI page bootstrap (includes `master.inc.php`)
- Manages PHP session initialization with security parameters [htdocs/main.inc.php:128-144]().
- Includes `master.inc.php` to establish core runtime [htdocs/main.inc.php:150-150]().
- Initializes the `MenuManager` to build navigation [htdocs/main.inc.php:156-159]().

**Sources:**
- [htdocs/filefunc.inc.php:30-33]()
- [htdocs/main.inc.php:36-40]()
- [htdocs/master.inc.php:1-58]()

---

## Module Organization Pattern

Business functionality is organized into self-contained module directories. Each module follows a consistent internal structure and is governed by a descriptor class extending `DolibarrModules`.

**Module System Entities**

```mermaid
graph LR
    subgraph "Code Entity Space"
        MOD_DESC["DolibarrModules"]
        FUNC_LIB["functions.lib.php"]
        ADMIN_MOD["admin/modules.php"]
    end

    subgraph "Natural Language Space"
        ACTIVATE["Module Activation"]
        UPGRADE["Database Migration"]
        PERM["Permissions Management"]
    end

    ADMIN_MOD -- "manages" --> ACTIVATE
    MOD_DESC -- "defines" --> PERM
    FUNC_LIB -- "provides" --> UPGRADE
```

### Standard Module Layout

| Component | Location | Purpose |
|-----------|----------|---------|
| Main class | `class/` | Extends `CommonObject`, implements CRUD logic |
| Module Descriptor | `core/modules/` | Class `modXxx` extending `DolibarrModules` [htdocs/admin/modules.php:58-58]() |
| Configuration | `admin/` | Module-specific settings pages |
| SQL Scripts | `sql/` | Table definitions and data migrations |

**Sources:**
- [htdocs/admin/modules.php:53-60]()
- [htdocs/core/modules/DolibarrModules.class.php:1-20]()

---

## Theme Directory Structure (`htdocs/theme/`)

Themes provide the visual presentation layer. Each theme is a directory containing CSS generation logic and asset definitions.

**Theme Logic Flow**

```mermaid
graph TD
    STYLE_PHP["style.css.php<br/>Entry Point"]
    VARS_INC["theme_vars.inc.php<br/>Palette Variables"]
    GLOBAL_INC["global.inc.php<br/>CSS Rules"]
    
    STYLE_PHP --> VARS_INC
    STYLE_PHP --> MAIN_INC["main.inc.php<br/>Load $conf"]
    STYLE_PHP --> GLOBAL_INC
    
    GLOBAL_INC --> CSS_VARS["CSS :root Variables<br/>--colorbackhmenu1"]
```

### Theme Components

| File | Purpose |
|------|---------|
| `style.css.php` | Main entry point that sets `Content-Type: text/css` [htdocs/theme/eldy/style.css.php:157-157](). |
| `theme_vars.inc.php` | Defines the base color palette and layout variables [htdocs/theme/eldy/style.css.php:58-58](). |
| `global.inc.php` | Contains the actual CSS rules using PHP variables for dynamic colors [htdocs/theme/eldy/global.inc.php:22-24](). |

**Sources:**
- [htdocs/theme/eldy/style.css.php:27-30]()
- [htdocs/theme/eldy/global.inc.php:168-181]()
- [htdocs/theme/md/style.css.php:29-31]()

---

## Security Infrastructure

Security functions are centralized to ensure consistency across the application, particularly for data encryption and session handling.

| Function | File | Purpose |
|----------|------|---------|
| `dol_encode()` | `security.lib.php` | Base64 encoding with a delta key [htdocs/core/lib/security.lib.php:42-42](). |
| `dolEncrypt()` | `security.lib.php` | Reversible symmetric encryption for sensitive DB data [htdocs/core/lib/security.lib.php:129-129](). |
| `run_sql()` | `admin.lib.php` | Executes SQL files for migrations/installs [htdocs/core/lib/admin.lib.php:173-173](). |

**Sources:**
- [htdocs/core/lib/security.lib.php:26-31]()
- [htdocs/core/lib/admin.lib.php:151-173]()

---

## Path and Version Constants

The system relies on specific constants defined during the bootstrap process to locate files and check compatibility.

| Constant | Source | Purpose |
|----------|--------|---------|
| `DOL_VERSION` | `version.inc.php` | Current application version [htdocs/filefunc.inc.php:36-36](). |
| `DOL_DOCUMENT_ROOT` | `conf.php` | Absolute path to the `htdocs` directory. |
| `DOL_DATA_ROOT` | `conf.php` | Absolute path to the `documents` directory for uploads. |

**Sources:**
- [htdocs/filefunc.inc.php:36-36]()
- [htdocs/filefunc.inc.php:137-141]()

---

# Page: Request Lifecycle

# Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/master.inc.php](htdocs/master.inc.php)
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



This document describes the complete lifecycle of an HTTP request in Dolibarr, from the moment it enters the web server until the response is sent back to the browser. It covers the two-stage bootstrap process, initialization of global objects, security checks, parameter extraction, access control, and session management.

For information about the directory structure and file organization, see [Directory Structure](#1.1). For details about core utility functions and libraries, see [Common Functions and Libraries](#2.1). For security and authentication mechanisms, see [Security and Authentication](#2.2).

---

## Two-Stage Bootstrap Process

Dolibarr uses a two-stage bootstrap process to initialize the application environment. Every GUI page includes `main.inc.php`, which orchestrates this bootstrap sequence.

### Stage 1: filefunc.inc.php

The first stage loads the configuration file and establishes the basic environment:

**File Loading and Constants**
- Loads `conf/conf.php` containing database credentials and paths [htdocs/filefunc.inc.php:133-133]().
- Defines `DOL_DOCUMENT_ROOT` as the absolute path to htdocs directory [htdocs/filefunc.inc.php:255-279]().
- Defines `DOL_DATA_ROOT` as the path to documents/data storage [htdocs/filefunc.inc.php:281-291]().
- Defines `DOL_MAIN_URL_ROOT` as the base URL path [htdocs/filefunc.inc.php:300-364]().
- Sets `DOL_URL_ROOT` for backward compatibility [htdocs/filefunc.inc.php:367-384]().

**Early Security Measures**
- CSRF token validation against `$dolibarr_nocsrfcheck` whitelist [htdocs/filefunc.inc.php:419-488]().
- IP restriction enforcement via `$dolibarr_main_restrict_ip` [htdocs/filefunc.inc.php:492-533]().
- PHP stream wrapper disabling (`php://`, `data://`, `zlib://`, etc.) [htdocs/filefunc.inc.php:539-567]().
- OS command restriction setup via `$dolibarr_main_restrict_os_commands` [htdocs/filefunc.inc.php:570-582]().
- Method restriction via `$dolibarr_main_restrict_eval_methods` [htdocs/filefunc.inc.php:585-596]().

**Function Library Loading**
- Loads `core/lib/functions.lib.php` with 1000+ utility functions [htdocs/filefunc.inc.php:609-609]().
- Loads `core/lib/security.lib.php` for security functions [htdocs/filefunc.inc.php:610-610]().

### Stage 2: master.inc.php

The second stage creates the runtime environment and loads application state:

**Global Object Instantiation**
- `$conf = new Conf()` - Configuration object [htdocs/master.inc.php:91-91]().
- `$db = getDoliDBInstance()` - Database connection [htdocs/master.inc.php:103-108]().
- `$langs = new Translate()` - Translation engine [htdocs/master.inc.php:144-171]().
- `$user = new User($db)` - Current user (empty initially) [htdocs/master.inc.php:235-239]().
- `$hookmanager = new HookManager($db)` - Hook system [htdocs/master.inc.php:274-279]().
- `$mysoc = new Societe($db)` - Company information [htdocs/master.inc.php:341-354]().

**Database Configuration Loading**
- Queries `llx_const` table for global settings [htdocs/master.inc.php:181-210]().
- Populates `$conf->global->SETTING_NAME` properties [htdocs/master.inc.php:197-199]().
- Loads module activation status into `$conf->modules` array [htdocs/master.inc.php:212-227]().
- Loads module parts (hooks, triggers, CSS, JS) into `$conf->modules_parts` [htdocs/master.inc.php:212-227]().

**Sources:** [htdocs/filefunc.inc.php:1-610](), [htdocs/master.inc.php:1-354]()

---

## Request Flow Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant WebServer as "Web Server"
    participant PagePHP as "page.php"
    participant MainInc as "main.inc.php"
    participant FileFunc as "filefunc.inc.php"
    participant ConfPHP as "conf/conf.php"
    participant Master as "master.inc.php"
    participant DB as "DoliDB"
    participant Security as "Security Layer"
    participant Session as "Session Handler"
    
    Browser->>WebServer: HTTP Request
    WebServer->>PagePHP: Route to /module/page.php
    
    Note over PagePHP: require_once "main.inc.php"
    PagePHP->>MainInc: Include main.inc.php
    
    Note over MainInc: WAF checks
    MainInc->>MainInc: require "waf.inc.php"
    
    Note over MainInc: Bootstrap Stage 1
    MainInc->>FileFunc: require_once "filefunc.inc.php"
    FileFunc->>ConfPHP: include conf.php
    ConfPHP-->>FileFunc: Return config vars
    
    FileFunc->>FileFunc: Define DOL_DOCUMENT_ROOT
    FileFunc->>FileFunc: Define DOL_DATA_ROOT
    FileFunc->>FileFunc: Define DOL_MAIN_URL_ROOT
    
    FileFunc->>Security: CSRF token validation
    Security->>Security: Check against nocsrfcheck
    Security-->>FileFunc: Token valid or exempt
    
    FileFunc->>Security: IP restriction check
    Security->>Security: Match against allowed IPs
    Security-->>FileFunc: IP allowed
    
    FileFunc->>FileFunc: Disable PHP streams
    
    FileFunc->>FileFunc: Load functions.lib.php
    FileFunc->>FileFunc: Load security.lib.php
    FileFunc-->>MainInc: Constants defined
    
    Note over MainInc: Session initialization
    MainInc->>Session: session_set_cookie_params()
    MainInc->>Session: session_name("DOLSESSID_prefix")
    MainInc->>Session: dol_session_start()
    Session-->>MainInc: Session opened
    
    Note over MainInc: Bootstrap Stage 2
    MainInc->>Master: require_once "master.inc.php"
    Master->>Master: "$conf = new Conf()"
    Master->>Master: "$db = getDoliDBInstance()"
    Master->>DB: Connect to database
    DB-->>Master: Connection established
    
    Master->>DB: "SELECT name, value FROM llx_const"
    DB-->>Master: Return constants
    Master->>Master: Populate "$conf->global"
    
    Master->>Master: "$langs = new Translate()"
    Master->>Master: "$user = new User($db)"
    Master->>Master: "$hookmanager = new HookManager($db)"
    Master->>Master: "$mysoc = new Societe($db)"
    Master-->>MainInc: Globals initialized
    
    Note over MainInc: Authentication check
    MainInc->>MainInc: Check session variables
    MainInc->>MainInc: Validate user token
    MainInc->>MainInc: Load user rights
    
    MainInc-->>PagePHP: Environment ready
    
    Note over PagePHP: Access control
    PagePHP->>Security: "restrictedArea()"
    Security->>Security: Check module enabled
    Security->>Security: Check user permissions
    Security-->>PagePHP: Access granted
    
    Note over PagePHP: Parameter extraction
    PagePHP->>PagePHP: "$id = GETPOSTINT('id')"
    PagePHP->>PagePHP: "$action = GETPOST('action','aZ09')"
    
    Note over PagePHP: Business logic
    PagePHP->>PagePHP: "$object = new Entity($db)"
    PagePHP->>DB: "$object->fetch($id)"
    DB-->>PagePHP: Data loaded
    
    PagePHP->>PagePHP: Process action
    PagePHP->>PagePHP: Generate UI
    
    PagePHP-->>Browser: HTML Response
```

**Sources:** [htdocs/main.inc.php:57-150](), [htdocs/filefunc.inc.php:36-610](), [htdocs/master.inc.php:91-354]()

---

## Security Checkpoint Sequence

Dolibarr implements multiple layers of security checks during the request lifecycle:

| Checkpoint | Location | Purpose | Failure Action |
|------------|----------|---------|----------------|
| **WAF Rules** | [htdocs/main.inc.php:57-57]() | Block common attack patterns via `waf.inc.php` | HTTP 403 |
| **CSRF Token** | [htdocs/filefunc.inc.php:419-488]() | Validate POST requests have valid token | HTTP 403 |
| **IP Restriction** | [htdocs/filefunc.inc.php:492-533]() | Restrict access to allowed IP addresses | HTTP 403 |
| **Stream Wrappers** | [htdocs/filefunc.inc.php:539-567]() | Disable dangerous PHP protocols | Error if used |
| **Authentication** | [htdocs/main.inc.php:162-189]() | Verify user is logged in | Redirect to login |
| **Module Check** | [htdocs/core/lib/functions.lib.php:419-443]() | Verify module is enabled | Access denied |
| **Permission Check** | [htdocs/core/lib/security2.lib.php:66-497]() | Verify user has required rights | Access denied |

### CSRF Protection Flow

```mermaid
flowchart TD
    Start["HTTP POST Request"]
    
    Start --> CheckMethod{"Method == POST<br/>or action param?"}
    CheckMethod -->|No| AllowRequest["Allow Request"]
    CheckMethod -->|Yes| CheckExempt{"Page in<br/>dolibarr_nocsrfcheck<br/>whitelist?"}
    
    CheckExempt -->|Yes| AllowRequest
    CheckExempt -->|No| CheckToken{"token param ==<br/>$_SESSION['newtoken']?"}
    
    CheckToken -->|Yes| AllowRequest
    CheckToken -->|No| Block403["HTTP 403<br/>CSRF Attack Detected"]
    
    AllowRequest --> GenerateNew["Generate new token<br/>'newToken()'"]
    GenerateNew --> Continue["Continue Bootstrap"]
    
    Block403 --> LogError["dol_syslog('CSRF attack')"]
    LogError --> Exit["exit"]
```

The CSRF token is checked at [htdocs/filefunc.inc.php:419-488](). A new token is generated for each request at [htdocs/core/lib/functions.lib.php:6888-6902]() via `newToken()`.

**Sources:** [htdocs/filefunc.inc.php:419-533](), [htdocs/main.inc.php:162-189](), [htdocs/core/lib/security2.lib.php:66-497](), [htdocs/core/lib/functions.lib.php:6888-6902]()

---

## Global Objects Initialization

After bootstrap, six global objects are available to all application code:

### Object Reference Table

| Variable | Class | Purpose | Initialization |
|----------|-------|---------|----------------|
| `$conf` | `Conf` | Configuration and constants | [htdocs/master.inc.php:91-91]() |
| `$db` | `DoliDB` | Database connection | [htdocs/master.inc.php:103-108]() |
| `$langs` | `Translate` | Translation engine | [htdocs/master.inc.php:144-171]() |
| `$user` | `User` | Current authenticated user | [htdocs/master.inc.php:235-239]() |
| `$hookmanager` | `HookManager` | Extension point system | [htdocs/master.inc.php:274-279]() |
| `$mysoc` | `Societe` | Company/organization info | [htdocs/master.inc.php:341-354]() |

### $conf Object Structure

```mermaid
classDiagram
    class Conf {
        +stdClass file
        +stdClass db
        +stdClass global
        +stdClass browser
        +stdClass mycompany
        +string currency
        +string theme
        +string css
        +array modules
        +array modules_parts
        +int entity
        +array entities
        +array cache
    }
    
    Conf --> stdClass : file
    Conf --> stdClass : db
    Conf --> stdClass : global
```

Constants from `llx_const` table are loaded at [htdocs/master.inc.php:181-210]() and accessible as `$conf->global->CONSTANT_NAME`.

**Sources:** [htdocs/master.inc.php:91-354](), [htdocs/core/class/conf.class.php:34-154]()

---

## Parameter Extraction with GETPOST

The `GETPOST()` function is the standard way to retrieve user input from `$_GET` and `$_POST` superglobals with automatic sanitization.

### GETPOST Function Signature

```php
GETPOST($paramname, $check='alphanohtml', $method=0, $filter=null, $options=null, $noreplace=0)
```

Defined at [htdocs/core/lib/functions.lib.php:987-1403]().

### Parameter Validation Types

| Check Type | Allowed Characters | Use Case | Example |
|------------|-------------------|----------|---------|
| `'int'` | Digits only | IDs, quantities | `GETPOSTINT('id')` [htdocs/core/lib/functions.lib.php:801-812]() |
| `'alpha'` | A-Z, a-z, plus accents | Names | `GETPOST('name','alpha')` |
| `'aZ09'` | A-Z, a-z, 0-9 | Actions, codes | `GETPOST('action','aZ09')` |
| `'alphanohtml'` | Alpha + no HTML | Text fields | `GETPOST('label','alphanohtml')` |
| `'email'` | Email format | Email addresses | `GETPOST('email','email')` |

### Input Sanitization Flow

```mermaid
flowchart TD
    Start["GETPOST(paramname, check, method)"]
    
    Start --> GetValue{"method==0?"}
    GetValue -->|Yes| GetFirst["val = $_GET ?: $_POST"]
    GetValue -->|No| CheckMethod{"method==1?"}
    CheckMethod -->|Yes| GetOnly["val = $_GET"]
    CheckMethod -->|No| PostFirst["val = $_POST ?: $_GET"]
    
    GetFirst --> ValidateType["Apply sanitization based on 'check'"]
    GetOnly --> ValidateType
    PostFirst --> ValidateType
    
    ValidateType --> Return["Return sanitized value"]
```

**Sources:** [htdocs/core/lib/functions.lib.php:801-1403]()

---

## Access Control with restrictedArea

The `restrictedArea()` function enforces module activation and permission checks before allowing access to a page.

### Access Control Flow

```mermaid
flowchart TD
    Start["restrictedArea(user, features, object)"]
    
    Start --> CheckNorequire{"NOREQUIREUSER<br/>defined?"}
    CheckNorequire -->|Yes| AllowAccess["Return 1"]
    CheckNorequire -->|No| CheckLogin{"user->login<br/>exists?"}
    
    CheckLogin -->|No| Deny403["accessforbidden()"]
    CheckLogin -->|Yes| CheckModule{"isModEnabled(features)?"}
    
    CheckModule -->|No| Deny403
    CheckModule -->|Yes| CheckAdmin{"Admin page?"}
    
    CheckAdmin -->|Yes| CheckIsAdmin{"user->admin == 1?"}
    CheckIsAdmin -->|No| Deny403
    CheckIsAdmin -->|Yes| AllowAccess
    
    CheckAdmin -->|No| CheckPermission{"user->hasRight(features)?"}
    CheckPermission -->|No| Deny403
    CheckPermission -->|Yes| AllowAccess
```

Defined at [htdocs/core/lib/security2.lib.php:66-497]().

**Sources:** [htdocs/core/lib/security2.lib.php:66-497](), [htdocs/core/lib/functions.lib.php:419-443]()

---

## Session Management

Dolibarr uses PHP sessions to maintain user state across requests.

### Session Initialization

At [htdocs/main.inc.php:128-146]():

1. **Cookie Parameters**: Set secure session cookie with `httponly` and `SameSite=Lax`.
2. **Session Name**: Unique per instance - `DOLSESSID_{prefix}` where prefix includes instance ID [htdocs/main.inc.php:119-120]().
3. **Session Start**: Opens/resumes session with `dol_session_start()` [htdocs/filefunc.inc.php:65-68]().

### Session Variables

| Variable | Purpose |
|----------|---------|
| `$_SESSION['dol_login']` | Username of logged user |
| `$_SESSION['newtoken']` | CSRF protection token |
| `$_SESSION['dol_entity']` | Current entity ID |

### Session Cleanup

1. `register_shutdown_function('dol_shutdown')` [htdocs/main.inc.php:193-193]().
2. `dol_shutdown()` closes database connection [htdocs/core/lib/functions.lib.php:780-790]().

**Sources:** [htdocs/main.inc.php:119-146](), [htdocs/filefunc.inc.php:65-68](), [htdocs/core/lib/functions.lib.php:780-790]()

---

## Page Execution Patterns

After bootstrap and security checks, pages follow standard patterns:

### Standard Card Page Pattern

```mermaid
flowchart TD
    Start["Page starts"]
    
    Start --> Include["require 'main.inc.php'"]
    Include --> LoadLangs["$langs->loadLangs()"]
    
    LoadLangs --> GetParams["$id = GETPOSTINT('id')<br/>$action = GETPOST('action')"]
    
    GetParams --> RestrictArea["restrictedArea(user, 'module', id)"]
    RestrictArea --> CreateObject["$object = new Entity($db)"]
    
    CreateObject --> FetchObject["$object->fetch(id)"]
    FetchObject --> ProcessAction{"action?"}
    
    ProcessAction -->|"'add'"| DoAdd["$object->create(user)"]
    ProcessAction -->|"'update'"| DoUpdate["$object->update(user)"]
    ProcessAction -->|none| HTMLHeader["llxHeader()"]
    
    HTMLHeader --> RenderForm["Render HTML form"]
    RenderForm --> HTMLFooter["llxFooter()"]
```

**Sources:** [htdocs/comm/propal/card.php:1-100](), [htdocs/main.inc.php:1-956]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/master.inc.php](htdocs/master.inc.php)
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



The Core Infrastructure represents the foundational systems that power the Dolibarr ERP/CRM. It provides the essential services—initialization, database abstraction, security, configuration, and utility libraries—that business modules rely upon.

## System Initialization and Request Lifecycle

Every request to a Dolibarr GUI page begins by including `main.inc.php`, which orchestrates the bootstrap process. This process sets up the environment, establishes database connections, and initializes the global objects used throughout the application.

```mermaid
sequenceDiagram
    participant Browser
    participant Page as "Page (e.g. index.php)"
    participant main as "main.inc.php"
    participant filefunc as "filefunc.inc.php"
    participant master as "master.inc.php"
    participant conf_file as "conf.php"
    
    Browser->>Page: Request
    Page->>main: require("main.inc.php")
    main->>filefunc: require("filefunc.inc.php")
    filefunc->>conf_file: include_once(conf.php)
    filefunc-->>main: Constants & Basic Libs
    main->>master: require_once("master.inc.php")
    master-->>main: Init $db, $conf, $langs, $user
    main-->>Page: Environment Ready
    Page-->>Browser: HTML Response
```

**Key Initialization Files**:
- **`filefunc.inc.php`**: The first entry point for configuration. It locates and includes the `conf.php` file and defines core constants like `DOL_DOCUMENT_ROOT` [htdocs/filefunc.inc.php:121-153]().
- **`main.inc.php`**: Handles session starts, CSRF checks, and environment tuning [htdocs/main.inc.php:46-144]().
- **`master.inc.php`**: Instantiates the global singleton-like objects: `$conf`, `$db`, `$langs`, `$user`, and `$hookmanager` [htdocs/main.inc.php:150-154]().

Sources: [htdocs/main.inc.php:1-160](), [htdocs/filefunc.inc.php:1-133]()

## Core Global Objects

Dolibarr utilizes a set of global objects to maintain state and provide system-wide services. These are initialized during the bootstrap and are accessible in almost every scope.

| Object | Class | Role |
| :--- | :--- | :--- |
| `$conf` | `Conf` | Holds all configuration (file-based and database-based `llx_const`) [htdocs/core/class/conf.class.php:34-50](). |
| `$db` | `DoliDB` | The database abstraction layer (MySQL/PostgreSQL) [htdocs/core/class/conf.class.php:44-44](). |
| `$langs` | `Translate` | Handles internationalization and string translation [htdocs/main.inc.php:150-154](). |
| `$user` | `User` | Represents the currently authenticated user and their permissions [htdocs/core/class/conf.class.php:315-315](). |
| `$mysoc` | `Societe` | Holds information about the "Owner" company/entity [htdocs/main.inc.php:149-149](). |

For details on how these are configured, see [Configuration System](#2.3).

Sources: [htdocs/core/class/conf.class.php:34-154](), [htdocs/main.inc.php:149-154]()

## Core Subsystems

The infrastructure is divided into several specialized subsystems. Detailed documentation for each is available in the child pages.

### Common Functions and Libraries (2.1)
The `functions.lib.php` file is the most important library in the codebase, containing over 1000 helper functions. Key utilities include `GETPOST()` for secure input handling and `getDolGlobalString()` for configuration retrieval.
*For details, see [Common Functions and Libraries](#2.1).*

### Security and Authentication (2.2)
Dolibarr implements a multi-layered security model. This includes CSRF protection via tokens, SQL injection prevention through the `$db` layer, and reversible encryption for sensitive data via `dolEncrypt()` and `dolDecrypt()` [htdocs/core/lib/security.lib.php:129-210]().
*For details, see [Security and Authentication](#2.2).*

### Configuration System (2.3)
The system merges hardcoded settings from `conf.php` with dynamic settings stored in the `llx_const` database table. The `Conf` class manages this hierarchy, providing a unified interface via the `$conf` object [htdocs/core/class/conf.class.php:34-50]().
*For details, see [Configuration System](#2.3).*

### Menu and Navigation (2.4)
Navigation is generated dynamically based on active modules and user permissions. The system supports multiple menu managers (e.g., `Eldy`, `Auguria`) and uses a tab-based system for object views.
*For details, see [Menu and Navigation](#2.4).*

### File Management (2.5)
Centralized file handling ensures that uploads are stored securely in `DOL_DATA_ROOT`. This subsystem manages permissions, document generation, and the ECM (Electronic Content Management) module.
*For details, see [File Management](#2.5).*

## UI and Theming Infrastructure

The UI is driven by the `Form` class for HTML components and a dynamic CSS system for theming.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Theme["UI Theme"]
        CSS["Style Sheet"]
        Icons["Icons"]
    end

    subgraph "Code Entity Space"
        Eldy["htdocs/theme/eldy/style.css.php"]
        MD["htdocs/theme/md/style.css.php"]
        GlobalCSS["htdocs/theme/eldy/global.inc.php"]
        FormClass["Form (htdocs/core/class/html.form.class.php)"]
    end

    Theme --> Eldy
    Theme --> MD
    CSS --> GlobalCSS
    FormClass --> CSS
```

- **`Form` Class**: Provides standardized methods like `selectarray()`, `selectDate()`, and `editfieldkey()` to ensure UI consistency [htdocs/core/class/html.form.class.php:57-166]().
- **Dynamic CSS**: Themes like `Eldy` and `MD` use PHP scripts (e.g., `style.css.php`) to inject configuration-defined colors and fonts into the generated CSS [htdocs/theme/eldy/style.css.php:1-157]().

Sources: [htdocs/core/class/html.form.class.php:57-166](), [htdocs/theme/eldy/global.inc.php:1-184](), [htdocs/theme/md/style.css.php:1-182]()

## Testing and Quality Assurance
Core infrastructure is validated through a comprehensive PHPUnit suite. Files like `SecurityTest.php` verify the integrity of the WAF (Web Application Firewall) and input filtering mechanisms [test/phpunit/SecurityTest.php:109-184]().

Sources: [test/phpunit/SecurityTest.php:1-184]()

---

# Page: Common Functions and Libraries

# Common Functions and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/build/phpstan/phpstan-baseline.neon](dev/build/phpstan/phpstan-baseline.neon)
- [htdocs/admin/dav.php](htdocs/admin/dav.php)
- [htdocs/admin/system/modules.php](htdocs/admin/system/modules.php)
- [htdocs/admin/triggers.php](htdocs/admin/triggers.php)
- [htdocs/api/admin/index.php](htdocs/api/admin/index.php)
- [htdocs/api/class/api_access.class.php](htdocs/api/class/api_access.class.php)
- [htdocs/api/class/api_documents.class.php](htdocs/api/class/api_documents.class.php)
- [htdocs/api/class/api_login.class.php](htdocs/api/class/api_login.class.php)
- [htdocs/api/class/api_status.class.php](htdocs/api/class/api_status.class.php)
- [htdocs/api/index.php](htdocs/api/index.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/compta/paiement/class/cpaiement.class.php](htdocs/compta/paiement/class/cpaiement.class.php)
- [htdocs/compta/sociales/class/cchargesociales.class.php](htdocs/compta/sociales/class/cchargesociales.class.php)
- [htdocs/core/class/commondict.class.php](htdocs/core/class/commondict.class.php)
- [htdocs/core/class/cregion.class.php](htdocs/core/class/cregion.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/class/interfaces.class.php](htdocs/core/class/interfaces.class.php)
- [htdocs/core/class/link.class.php](htdocs/core/class/link.class.php)
- [htdocs/core/lib/date.lib.php](htdocs/core/lib/date.lib.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/functions2.lib.php](htdocs/core/lib/functions2.lib.php)
- [htdocs/core/lib/geturl.lib.php](htdocs/core/lib/geturl.lib.php)
- [htdocs/core/lib/price.lib.php](htdocs/core/lib/price.lib.php)
- [htdocs/core/lib/ws.lib.php](htdocs/core/lib/ws.lib.php)
- [htdocs/core/modules/modDav.class.php](htdocs/core/modules/modDav.class.php)
- [htdocs/core/tpl/onlinepaymentlinks.tpl.php](htdocs/core/tpl/onlinepaymentlinks.tpl.php)
- [htdocs/dav/dav.class.php](htdocs/dav/dav.class.php)
- [htdocs/dav/dav.lib.php](htdocs/dav/dav.lib.php)
- [htdocs/dav/fileserver.php](htdocs/dav/fileserver.php)
- [htdocs/debugbar/class/autoloader.php](htdocs/debugbar/class/autoloader.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/product/admin/price_rules.php](htdocs/product/admin/price_rules.php)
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
- [htdocs/webservices/admin/index.php](htdocs/webservices/admin/index.php)
- [test/phpunit/.gitignore](test/phpunit/.gitignore)
- [test/phpunit/AccountingAccountTest.php](test/phpunit/AccountingAccountTest.php)
- [test/phpunit/ActionCommTest.php](test/phpunit/ActionCommTest.php)
- [test/phpunit/AdherentTest.php](test/phpunit/AdherentTest.php)
- [test/phpunit/AdminLibTest.php](test/phpunit/AdminLibTest.php)
- [test/phpunit/AllTests.php](test/phpunit/AllTests.php)
- [test/phpunit/BankAccountTest.php](test/phpunit/BankAccountTest.php)
- [test/phpunit/BuildDocTest.php](test/phpunit/BuildDocTest.php)
- [test/phpunit/CodingPhpTest.php](test/phpunit/CodingPhpTest.php)
- [test/phpunit/CommandeFournisseurTest.php](test/phpunit/CommandeFournisseurTest.php)
- [test/phpunit/CommandeTest.php](test/phpunit/CommandeTest.php)
- [test/phpunit/CommonClassTest.class.php](test/phpunit/CommonClassTest.class.php)
- [test/phpunit/CompanyLibTest.php](test/phpunit/CompanyLibTest.php)
- [test/phpunit/ContratTest.php](test/phpunit/ContratTest.php)
- [test/phpunit/CoreTest.php](test/phpunit/CoreTest.php)
- [test/phpunit/DateLibTest.php](test/phpunit/DateLibTest.php)
- [test/phpunit/EntrepotTest.php](test/phpunit/EntrepotTest.php)
- [test/phpunit/ExpeditionTest.php](test/phpunit/ExpeditionTest.php)
- [test/phpunit/ExpenseReportTest.php](test/phpunit/ExpenseReportTest.php)
- [test/phpunit/FactureFournisseurTest.php](test/phpunit/FactureFournisseurTest.php)
- [test/phpunit/FactureRecTest.php](test/phpunit/FactureRecTest.php)
- [test/phpunit/FactureTest.php](test/phpunit/FactureTest.php)
- [test/phpunit/FichinterTest.php](test/phpunit/FichinterTest.php)
- [test/phpunit/FilesLibTest.php](test/phpunit/FilesLibTest.php)
- [test/phpunit/GetUrlLibTest.php](test/phpunit/GetUrlLibTest.php)
- [test/phpunit/ImagesLibTest.php](test/phpunit/ImagesLibTest.php)
- [test/phpunit/LangTest.php](test/phpunit/LangTest.php)
- [test/phpunit/MarginsLibTest.php](test/phpunit/MarginsLibTest.php)
- [test/phpunit/ModulesTest.php](test/phpunit/ModulesTest.php)
- [test/phpunit/MouvementStockTest.php](test/phpunit/MouvementStockTest.php)
- [test/phpunit/NumberingModulesTest.php](test/phpunit/NumberingModulesTest.php)
- [test/phpunit/PaypalTest.php](test/phpunit/PaypalTest.php)
- [test/phpunit/PdfDocTest.php](test/phpunit/PdfDocTest.php)
- [test/phpunit/PricesTest.php](test/phpunit/PricesTest.php)
- [test/phpunit/ProductTest.php](test/phpunit/ProductTest.php)
- [test/phpunit/PropalTest.php](test/phpunit/PropalTest.php)
- [test/phpunit/ReceptionTest.php](test/phpunit/ReceptionTest.php)
- [test/phpunit/RestAPIContactTest.php](test/phpunit/RestAPIContactTest.php)
- [test/phpunit/RestAPIDocumentTest.php](test/phpunit/RestAPIDocumentTest.php)
- [test/phpunit/RestAPIUserTest.php](test/phpunit/RestAPIUserTest.php)
- [test/phpunit/SecurityTest.php](test/phpunit/SecurityTest.php)
- [test/phpunit/SocieteTest.php](test/phpunit/SocieteTest.php)
- [test/phpunit/StripeTest.php](test/phpunit/StripeTest.php)
- [test/phpunit/SupplierProposalTest.php](test/phpunit/SupplierProposalTest.php)
- [test/phpunit/TicketTest.php](test/phpunit/TicketTest.php)
- [test/phpunit/UserGroupTest.php](test/phpunit/UserGroupTest.php)
- [test/phpunit/UserTest.php](test/phpunit/UserTest.php)
- [test/phpunit/UtilsTest.php](test/phpunit/UtilsTest.php)

</details>



This page documents `functions.lib.php` and related core utility libraries that provide foundational functionality across Dolibarr. The `functions.lib.php` file contains over 1000+ helper functions that are globally available after system initialization, making them the most frequently used utilities in the codebase.

For information about security functions specifically, see page [2.2]().

## Core Library Organization

**Title: Core Library Architecture and Dependencies**

```mermaid
graph TB
    subgraph "Initialization"
        main["main.inc.php"]
        filefunc["filefunc.inc.php"]
        master["master.inc.php"]
    end
    
    subgraph "Core Utilities Layer"
        functions["functions.lib.php
        1000+ helper functions:
        GETPOST, getDolGlobalString,
        isModEnabled, getEntity, etc."]
        functions2["functions2.lib.php
        Rarely used helpers:
        dolGetModulesDirs, dol_print_object_info"]
        date["date.lib.php
        Timezone and date math"]
        security["security.lib.php"]
    end
    
    subgraph "UI Generation Layer"
        Form["Form class
        html.form.class.php
        editfieldkey/editfieldval"]
        Themes["Theme CSS
        style.css.php
        global.inc.php"]
        JSHead["lib_head.js.php"]
    end
    
    subgraph "Business Object Layer"
        CommonObject["CommonObject class
        commonobject.class.php
        $fields array"]
        BusinessEntities["Facture, Commande,
        Product, Societe, etc."]
    end
    
    main --> filefunc
    filefunc --> master
    master --> functions
    master --> functions2
    master --> date
    master --> security
    
    functions --> Form
    Form --> Themes
    
    CommonObject --> functions
    BusinessEntities --> CommonObject
    Form --> CommonObject
```

The core utilities are loaded during bootstrap and made globally available to all pages. The key components are:

| Component | File | Role | Key Symbols |
|-----------|------|------|-------------|
| **Global Functions** | `functions.lib.php` | 1000+ utility functions for input handling, configuration, modules, paths | `GETPOST()`, `getDolGlobalString()`, `isModEnabled()`, `getEntity()` |
| **Extended Functions**| `functions2.lib.php`| Less frequent utilities, module directory scanning | `dolGetModulesDirs()`, `dol_print_object_info()` |
| **Form Generation** | `html.form.class.php` | HTML component generation, inline editing | `Form::editfieldkey()`, `Form::editfieldval()`, `Form::selectDate()` |
| **Date Utilities** | `date.lib.php` | Timezone handling and date arithmetic | `dol_time_plus_duree()`, `getServerTimeZoneInt()` |
| **Base Object** | `commonobject.class.php` | Base class for all business entities, `$fields` metadata | `CommonObject::fetch()`, `CommonObject::create()`, `CommonObject::$fields` |

Sources:
- [htdocs/core/lib/functions.lib.php:47-51]()
- [htdocs/core/lib/functions2.lib.php:27-31]()
- [htdocs/core/class/html.form.class.php:51-58]()
- [htdocs/main.inc.php:74-82]()
- [htdocs/core/lib/date.lib.php:25-28]()

## Global Functions Library

The main functions library is stored in `functions.lib.php`. It is loaded by `main.inc.php` during system initialization, making the functions globally available.

### PHP Compatibility Functions

To ensure compatibility across different PHP versions (especially PHP 8.2+ where some functions are deprecated), Dolibarr implements fallback functions:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `utf8_encode()` | Convert ISO-8859-1 to UTF-8 | Uses `mb_convert_encoding` [htdocs/core/lib/functions.lib.php:56-68]() |
| `utf8_decode()` | Convert UTF-8 to ISO-8859-1 | Uses `mb_convert_encoding` [htdocs/core/lib/functions.lib.php:70-82]() |
| `str_starts_with()`| Polyfill for PHP < 8.0 | Uses `strncmp` [htdocs/core/lib/functions.lib.php:83-96]() |
| `str_contains()` | Polyfill for PHP < 8.0 | Uses `mb_strpos` [htdocs/core/lib/functions.lib.php:111-124]() |

### Configuration Access Functions

Dolibarr provides a set of helper functions to safely access global configuration (`$conf->global`) and user preferences (`$user->conf`):

| Function | Source | Purpose |
|----------|--------|---------|
| `getDolGlobalString()` | [htdocs/core/lib/functions.lib.php:228]() | Get a global parameter as string |
| `getDolGlobalInt()` | [htdocs/core/lib/functions.lib.php:255]() | Get a global parameter as integer |
| `getDolGlobalBool()` | [htdocs/core/lib/functions.lib.php:313]() | Get a global parameter as boolean |
| `isModEnabled()` | [htdocs/core/lib/functions.lib.php:419]() | Check if a module is active (handles legacy mappings) |

**Module Name Resolution**: The `isModEnabled()` function uses a `MODULE_MAPPING` constant to handle legacy French names (e.g., `facture` maps to `invoice`).
Sources:
- [htdocs/core/lib/functions.lib.php:387-410]()

### Form Data Handling Functions

**Title: GETPOST Input Processing Flow**

```mermaid
flowchart TB
    Request[("HTTP Request
    $_POST/$_GET")] --> GETPOSTISSET
    
    GETPOSTISSET["GETPOSTISSET(paramname)
    Check parameter exists"] -->|True| GETPOST
    
    GETPOST["GETPOST(paramname, check, method)"] --> CheckType["Apply check filter:
    'int', 'alpha', 'aZ09',
    'array:int', 'email'"]
    
    CheckType --> Sanitize["Sanitization Logic
    (Remove dangerous patterns)"]
    
    Sanitize --> Value["Sanitized Value"]
    
    GETPOSTINT["GETPOSTINT(paramname)"] --> GETPOST
    GETPOSTDATE["GETPOSTDATE(prefix)"] --> DolMktime["dol_mktime()"]
```

The `GETPOST()` function is the primary entry point for all external input. It enforces sanitization based on the `check` parameter.

| Function | Purpose | File:Line |
|----------|---------|-----------|
| `GETPOST()` | Retrieve and sanitize parameter from GET/POST | [htdocs/core/lib/functions.lib.php:972]() |
| `GETPOSTISSET()` | Check if parameter exists (handles session persistence) | [htdocs/core/lib/functions.lib.php:801]() |
| `GETPOSTINT()` | Shortcut for integer retrieval | [htdocs/core/lib/functions.lib.php:880]() |
| `GETPOSTDATE()` | Combine date selector fields into timestamp | [htdocs/core/lib/functions.lib.php:919]() |

Sources:
- [htdocs/core/lib/functions.lib.php:801-1103]()

## Date and Time Library (`date.lib.php`)

Dolibarr handles dates using UTC timestamps internally and converts them for display based on server or user timezones.

| Function | Purpose | File:Line |
|----------|---------|-----------|
| `getServerTimeZoneInt()` | Return server timezone offset in hours | [htdocs/core/lib/date.lib.php:86]() |
| `dol_time_plus_duree()` | Add delay (d, m, y, h) to a UTC timestamp | [htdocs/core/lib/date.lib.php:125]() |
| `convertTimeToSeconds()`| Convert H:M:S to total seconds | [htdocs/core/lib/date.lib.php:210]() |

The `dol_time_plus_duree()` function includes a `$ruleforendofmonth` parameter to handle PHP's behavior when adding months results in a non-existent date (e.g., adding 1 month to Jan 31).
Sources:
- [htdocs/core/lib/date.lib.php:125-206]()

## HTML Form Class (`Form`)

The `Form` class is the central utility for generating UI components.

### Inline Editing
The `editfieldkey()` and `editfieldval()` pattern allows fields to toggle between display and edit modes without a full page reload or complex custom logic.

| Method | Purpose | File:Line |
|--------|---------|-----------|
| `editfieldkey()` | Output label for an editable field | [htdocs/core/class/html.form.class.php:165]() |
| `editfieldval()` | Output the value or the input field based on state | [htdocs/core/class/html.form.class.php:274]() |

### Common Selectors
| Method | Purpose | File:Line |
|--------|---------|-----------|
| `selectarray()` | Generate a `<select>` from a PHP array | [htdocs/core/class/html.form.class.php:1248]() |
| `selectDate()` | Generate date/time dropdown selectors | [htdocs/core/class/html.form.class.php:2220]() |

Sources:
- [htdocs/core/class/html.form.class.php:165-459]()

## CSS and Theme Handling

Dolibarr uses a dynamic CSS system where PHP scripts (`style.css.php`) include theme variables and generate the final stylesheet.

**Title: Theme Style Generation Flow**

```mermaid
flowchart LR
    Browser["Browser Request
    styles.css.php"] --> PHP["PHP Execution
    (style.css.php)"]
    
    PHP --> Main["Include main.inc.php
    (Load $conf, $user)"]
    
    Main --> Vars["Include theme_vars.inc.php
    (Default colors)"]
    
    Vars --> Global["Include global.inc.php
    (Define CSS Variables)"]
    
    Global --> Output["HTTP Header: text/css
    CSS Content with :root vars"]
```

Key theme files:
- `htdocs/theme/eldy/global.inc.php`: Defines the standard CSS variables like `--colorbackhmenu1` using PHP variables [htdocs/theme/eldy/global.inc.php:168-185]().
- `htdocs/theme/md/style.css.php`: Entry point for the Material Design theme [htdocs/theme/md/style.css.php:29-55]().

Sources:
- [htdocs/theme/eldy/global.inc.php:1-185]()
- [htdocs/theme/eldy/style.css.php:101-185]()
- [htdocs/theme/md/style.css.php:103-185]()

## Library Loading Sequence

The loading sequence is managed by `main.inc.php`, which ensures that all core libraries are available before page execution.

1. **waf.inc.php**: Web Application Firewall for basic input filtering [htdocs/main.inc.php:57]().
2. **filefunc.inc.php**: Defines environment constants (`DOL_DOCUMENT_ROOT`) [htdocs/main.inc.php:75]().
3. **master.inc.php**: Initializes the 6 global objects (`$conf`, `$db`, `$langs`, `$user`, `$mysoc`, `$hookmanager`) [htdocs/main.inc.php:150]().
4. **functions.lib.php**: Automatically included during the master process.

Sources:
- [htdocs/main.inc.php:1-150]()

---

# Page: Security and Authentication

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/admin/ecm.php](htdocs/admin/ecm.php)
- [htdocs/admin/events.php](htdocs/admin/events.php)
- [htdocs/admin/expensereport_ik.php](htdocs/admin/expensereport_ik.php)
- [htdocs/admin/expensereport_rules.php](htdocs/admin/expensereport_rules.php)
- [htdocs/admin/ldap.php](htdocs/admin/ldap.php)
- [htdocs/admin/ldap_contacts.php](htdocs/admin/ldap_contacts.php)
- [htdocs/admin/ldap_groups.php](htdocs/admin/ldap_groups.php)
- [htdocs/admin/ldap_members.php](htdocs/admin/ldap_members.php)
- [htdocs/admin/ldap_members_types.php](htdocs/admin/ldap_members_types.php)
- [htdocs/admin/ldap_users.php](htdocs/admin/ldap_users.php)
- [htdocs/admin/oauth.php](htdocs/admin/oauth.php)
- [htdocs/admin/oauthlogintokens.php](htdocs/admin/oauthlogintokens.php)
- [htdocs/admin/openid_connect.php](htdocs/admin/openid_connect.php)
- [htdocs/admin/perms.php](htdocs/admin/perms.php)
- [htdocs/admin/proxy.php](htdocs/admin/proxy.php)
- [htdocs/admin/security.php](htdocs/admin/security.php)
- [htdocs/admin/security_captcha.php](htdocs/admin/security_captcha.php)
- [htdocs/admin/security_file.php](htdocs/admin/security_file.php)
- [htdocs/admin/security_other.php](htdocs/admin/security_other.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/ajax/objectonoff.php](htdocs/core/ajax/objectonoff.php)
- [htdocs/core/ajax/security.php](htdocs/core/ajax/security.php)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/ldap.class.php](htdocs/core/class/ldap.class.php)
- [htdocs/core/lib/oauth.lib.php](htdocs/core/lib/oauth.lib.php)
- [htdocs/core/lib/openid_connect.lib.php](htdocs/core/lib/openid_connect.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/core/lib/security2.lib.php](htdocs/core/lib/security2.lib.php)
- [htdocs/core/login/functions_dolibarr.php](htdocs/core/login/functions_dolibarr.php)
- [htdocs/core/login/functions_empty.php](htdocs/core/login/functions_empty.php)
- [htdocs/core/login/functions_googleoauth.php](htdocs/core/login/functions_googleoauth.php)
- [htdocs/core/login/functions_http.php](htdocs/core/login/functions_http.php)
- [htdocs/core/login/functions_ldap.php](htdocs/core/login/functions_ldap.php)
- [htdocs/core/login/functions_openid.php](htdocs/core/login/functions_openid.php)
- [htdocs/core/login/functions_openid_connect.php](htdocs/core/login/functions_openid_connect.php)
- [htdocs/core/modules/oauth/generic_oauthcallback.php](htdocs/core/modules/oauth/generic_oauthcallback.php)
- [htdocs/core/modules/oauth/github_oauthcallback.php](htdocs/core/modules/oauth/github_oauthcallback.php)
- [htdocs/core/modules/oauth/google_oauthcallback.php](htdocs/core/modules/oauth/google_oauthcallback.php)
- [htdocs/core/modules/oauth/microsoft2_oauthcallback.php](htdocs/core/modules/oauth/microsoft2_oauthcallback.php)
- [htdocs/core/modules/oauth/microsoft3_oauthcallback.php](htdocs/core/modules/oauth/microsoft3_oauthcallback.php)
- [htdocs/core/modules/oauth/microsoft_oauthcallback.php](htdocs/core/modules/oauth/microsoft_oauthcallback.php)
- [htdocs/core/modules/oauth/stripelive_oauthcallback.php](htdocs/core/modules/oauth/stripelive_oauthcallback.php)
- [htdocs/core/modules/oauth/stripetest_oauthcallback.php](htdocs/core/modules/oauth/stripetest_oauthcallback.php)
- [htdocs/core/modules/openid_connect/callback.php](htdocs/core/modules/openid_connect/callback.php)
- [htdocs/core/modules/security/captcha/modCaptchaStandard.class.php](htdocs/core/modules/security/captcha/modCaptchaStandard.class.php)
- [htdocs/core/modules/security/captcha/modules_captcha.php](htdocs/core/modules/security/captcha/modules_captcha.php)
- [htdocs/core/modules/security/generate/modGeneratePassNone.class.php](htdocs/core/modules/security/generate/modGeneratePassNone.class.php)
- [htdocs/core/modules/security/generate/modGeneratePassPerso.class.php](htdocs/core/modules/security/generate/modGeneratePassPerso.class.php)
- [htdocs/core/modules/security/generate/modGeneratePassStandard.class.php](htdocs/core/modules/security/generate/modGeneratePassStandard.class.php)
- [htdocs/core/modules/security/generate/modules_genpassword.php](htdocs/core/modules/security/generate/modules_genpassword.php)
- [htdocs/core/tpl/login.tpl.php](htdocs/core/tpl/login.tpl.php)
- [htdocs/core/tpl/passwordforgotten.tpl.php](htdocs/core/tpl/passwordforgotten.tpl.php)
- [htdocs/core/tpl/passwordreset.tpl.php](htdocs/core/tpl/passwordreset.tpl.php)
- [htdocs/core/triggers/README](htdocs/core/triggers/README)
- [htdocs/don/admin/website.php](htdocs/don/admin/website.php)
- [htdocs/expensereport/ajax/ajaxik.php](htdocs/expensereport/ajax/ajaxik.php)
- [htdocs/expensereport/class/expensereport_ik.class.php](htdocs/expensereport/class/expensereport_ik.class.php)
- [htdocs/expensereport/class/expensereport_rule.class.php](htdocs/expensereport/class/expensereport_rule.class.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/includes/OAuth/Common/Http/Client/AbstractClient.php](htdocs/includes/OAuth/Common/Http/Client/AbstractClient.php)
- [htdocs/includes/OAuth/Common/Http/Client/CurlClient.php](htdocs/includes/OAuth/Common/Http/Client/CurlClient.php)
- [htdocs/includes/OAuth/Common/Http/Client/StreamClient.php](htdocs/includes/OAuth/Common/Http/Client/StreamClient.php)
- [htdocs/includes/OAuth/OAuth2/Service/AbstractService.php](htdocs/includes/OAuth/OAuth2/Service/AbstractService.php)
- [htdocs/includes/OAuth/OAuth2/Service/Generic.php](htdocs/includes/OAuth/OAuth2/Service/Generic.php)
- [htdocs/includes/OAuth/OAuth2/Service/Microsoft.php](htdocs/includes/OAuth/OAuth2/Service/Microsoft.php)
- [htdocs/includes/OAuth/OAuth2/Service/Microsoft3.php](htdocs/includes/OAuth/OAuth2/Service/Microsoft3.php)
- [htdocs/install/mysql/tables/llx_facturedet_rec.key.sql](htdocs/install/mysql/tables/llx_facturedet_rec.key.sql)
- [htdocs/langs/en_US/donations.lang](htdocs/langs/en_US/donations.lang)
- [htdocs/langs/en_US/ldap.lang](htdocs/langs/en_US/ldap.lang)
- [htdocs/langs/en_US/oauth.lang](htdocs/langs/en_US/oauth.lang)
- [htdocs/langs/fr_FR/oauth.lang](htdocs/langs/fr_FR/oauth.lang)
- [htdocs/master.inc.php](htdocs/master.inc.php)
- [htdocs/public/donations/new.php](htdocs/public/donations/new.php)
- [htdocs/public/invoice/new.php](htdocs/public/invoice/new.php)
- [htdocs/public/webportal/antispamimage.php](htdocs/public/webportal/antispamimage.php)
- [htdocs/public/webportal/tpl/404.tpl.php](htdocs/public/webportal/tpl/404.tpl.php)
- [htdocs/public/webportal/tpl/errors.tpl.php](htdocs/public/webportal/tpl/errors.tpl.php)
- [htdocs/public/webportal/tpl/hero-header-banner.tpl.php](htdocs/public/webportal/tpl/hero-header-banner.tpl.php)
- [htdocs/public/webportal/tpl/home.tpl.php](htdocs/public/webportal/tpl/home.tpl.php)
- [htdocs/public/webportal/tpl/login.tpl.php](htdocs/public/webportal/tpl/login.tpl.php)
- [htdocs/stripe/lib/stripe.lib.php](htdocs/stripe/lib/stripe.lib.php)
- [htdocs/user/passwordforgotten.php](htdocs/user/passwordforgotten.php)

</details>



## Purpose and Scope

This document describes Dolibarr's security architecture and authentication mechanisms. It covers security configuration, password generation modules, CSRF protection, IP restrictions, antivirus integration, login templates, CAPTCHA, LDAP/OpenID Connect, and OAuth integration.

---

## Security Architecture Overview

Dolibarr implements a multi-layered security architecture with protections at multiple levels: configuration, request validation, authentication, authorization, and data protection.

### Defense-in-Depth Layers

```mermaid
graph TB
    subgraph "Layer 1: Configuration Level [conf.php]"
        CONFPHP["conf.php Security Variables"]
        CONFPHP --> PROD["dolibarr_main_prod"]
        CONFPHP --> NOCSRF["dolibarr_nocsrfcheck"]
        CONFPHP --> RESTRICTIP["dolibarr_main_restrict_ip"]
        CONFPHP --> FORCEHTTPS["dolibarr_main_force_https"]
        CONFPHP --> STREAMS["dolibarr_main_stream_to_disable"]
        CONFPHP --> DOLCRYPT["dolibarr_main_dolcrypt_key"]
    end
    
    subgraph "Layer 2: Request Entry Point [filefunc.inc.php]"
        FILEFUNC["filefunc.inc.php"]
        FILEFUNC --> CSRFCHECK["CSRF Validation<br/>Lines 336-363"]
        FILEFUNC --> IPCHECK["IP Restriction Check"]
        FILEFUNC --> STREAMDISABLE["Stream Disabling<br/>stream_wrapper_unregister"]
    end
    
    subgraph "Layer 3: Session & Authentication [master.inc.php]"
        MASTER["master.inc.php"]
        MASTER --> SESSION["dol_session_start"]
        MASTER --> AUTH["checkLoginPassEntity<br/>security2.lib.php"]
        MASTER --> LDAP["Ldap Class<br/>ldap.class.php"]
    end
    
    subgraph "Layer 4: Data Protection [security.lib.php]"
        CRYPTO["Symmetric Encryption"]
        CRYPTO --> ENCRYPT["dolEncrypt"]
        CRYPTO --> DECRYPT["dolDecrypt"]
        CRYPTO --> RANDOM["dolGetRandomBytes"]
    end
    
    CONFPHP --> FILEFUNC
    FILEFUNC --> MASTER
    MASTER --> CRYPTO
```

**Sources:**
- [htdocs/filefunc.inc.php:336-373]()
- [htdocs/core/lib/security.lib.php:129-182]()
- [htdocs/core/lib/security2.lib.php:59-123]()

---

## Configuration Security Parameters

Security behavior is controlled via variables in `conf/conf.php`. These settings define global security policies applied before any application code executes.

### Core Security Configuration Variables

| Variable | Type | Purpose | Risk Level |
|----------|------|---------|------------|
| `$dolibarr_main_prod` | int | Production mode (disables debug output) | **High** - Must be 1 in production |
| `$dolibarr_nocsrfcheck` | int | CSRF protection level (0=strict token, 1=referer only) | **Critical** - Should be 0 |
| `$dolibarr_main_restrict_ip` | string | Comma-separated allowed IPs | Medium - Restricts access by IP |
| `$dolibarr_main_force_https` | int | Force HTTPS redirect | High - Should be 1 |
| `$dolibarr_main_dolcrypt_key` | string | Reversible encryption key for `dolEncrypt` | **Critical** - Must be secret |
| `$dolibarr_main_instance_unique_id` | string | Fallback encryption key | Critical - Unique per install |

**Sources:**
- [htdocs/conf/conf.php.example:195-207]()
- [htdocs/filefunc.inc.php:139-162]()

---

## CSRF Protection

Dolibarr implements CSRF (Cross-Site Request Forgery) protection controlled by `$dolibarr_nocsrfcheck`.

### Referer-Based Validation
When `$dolibarr_nocsrfcheck` is set to 1, Dolibarr performs a basic check that validates the HTTP Referer header matches the host for state-changing requests (POST, PUT, DELETE).

Implementation in [htdocs/filefunc.inc.php:341-363]():
- Line 342: Checks if method is `POST`, `PUT`, or `DELETE`.
- Line 344: Validates `HTTP_REFERER` is not empty.
- Lines 347-351: Compares `HTTP_HOST` with the host parsed from `HTTP_REFERER`.
- Line 357: Triggers `httponly_accessforbidden` on failure.

**Sources:**
- [htdocs/filefunc.inc.php:336-363]()

---

## Symmetric Encryption (dolEncrypt/dolDecrypt)

Dolibarr provides a symmetric encryption layer for sensitive data (e.g., database passwords, external API keys) using the `AES-256-CTR` algorithm.

### Encryption Data Flow

```mermaid
graph LR
    PLAIN["Plain Text"]
    KEY["$conf->file->dolcrypt_key"]
    SEED["Random IV Seed"]
    ALGO["AES-256-CTR"]
    
    PLAIN --> ALGO
    KEY --> ALGO
    SEED --> ALGO
    ALGO --> CIPHER["dolcrypt:ALGO:seed:crypted"]
    
    subgraph "Functions [security.lib.php]"
        direction TB
        FE["dolEncrypt()"]
        FD["dolDecrypt()"]
    end
```

- **dolEncrypt**: Encodes a string. If the string is already prefixed with `dolcrypt:`, it returns it as-is to prevent double encryption [htdocs/core/lib/security.lib.php:139-142](). It uses `openssl_encrypt` with a random IV generated by `dolGetRandomBytes` [htdocs/core/lib/security.lib.php:172-177]().
- **dolDecrypt**: Decodes strings formatted as `dolcrypt:CIPHERING:seed:cryptedpass`. It extracts the algorithm and seed to perform `openssl_decrypt` [htdocs/core/lib/security.lib.php:218-228]().

**Sources:**
- [htdocs/core/lib/security.lib.php:114-114]()
- [htdocs/core/lib/security.lib.php:129-182]()
- [htdocs/core/lib/security.lib.php:194-235]()

---

## Authentication Mechanisms

Dolibarr supports multiple authentication backends defined in `$conf->file->main_authentication`.

### checkLoginPassEntity Flow
The core function `checkLoginPassEntity` iterates through the selected authentication modes (e.g., `dolibarr`, `ldap`, `openid_connect`).

```mermaid
sequenceDiagram
    participant App as master.inc.php
    participant Core as security2.lib.php
    participant AuthMod as functions_xxx.php
    
    App->>Core: checkLoginPassEntity(user, pass, entity, authmode)
    loop for each mode in authmode
        Core->>Core: Locate functions_mode.php
        Core->>AuthMod: include_once
        Core->>AuthMod: call check_user_password_mode()
        AuthMod-->>Core: login string or error
        Note over Core: Stop if login successful
    end
    Core-->>App: Final login result
```

**Sources:**
- [htdocs/core/lib/security2.lib.php:59-123]()
- [htdocs/core/login/functions_dolibarr.php]()
- [htdocs/core/login/functions_ldap.php]()

### LDAP Integration
The `Ldap` class manages connectivity to OpenLDAP or Active Directory. It supports:
- **Binding**: Anonymous or authenticated via `searchUser` and `searchPassword` [htdocs/core/class/ldap.class.php:288-289]().
- **Synchronization**: Bi-directional sync between Dolibarr and LDAP (Users/Groups) [htdocs/core/class/ldap.class.php:257-267]().
- **Attributes**: Mapping of LDAP fields (login, mail, phone) to Dolibarr properties [htdocs/core/class/ldap.class.php:298-305]().

**Sources:**
- [htdocs/core/class/ldap.class.php:39-252]()
- [htdocs/admin/ldap.php]()

### OAuth and OpenID Connect
OAuth configuration is handled via `admin/oauth.php`. It supports providers like Google, GitHub, and Microsoft (Azure).
- **Setup**: Stores provider IDs and secrets in `llx_const` (e.g., `OAUTH_GOOGLE_ID`, `OAUTH_GOOGLE_SECRET`) [htdocs/admin/oauth.php:72-102]().
- **Tokens**: Managed in the `llx_oauth_token` table [htdocs/admin/oauth.php:150-155]().
- **OpenID Connect**: Enabled via `MAIN_AUTHENTICATION_OIDC_ON` [htdocs/core/tpl/login.tpl.php:181]().

**Sources:**
- [htdocs/admin/oauth.php:70-176]()
- [htdocs/core/tpl/login.tpl.php:181-187]()

---

## Login and Password Recovery UI

### Login Template (`login.tpl.php`)
The login page handles:
- **DDOS Protection**: Rejects requests larger than 10KB [htdocs/core/tpl/login.tpl.php:65-69]().
- **Environment Detection**: Client-side timezone and DST detection via `core/js/dst.js` [htdocs/core/tpl/login.tpl.php:151-154]().
- **CAPTCHA**: Integration for brute-force protection [htdocs/core/tpl/login.tpl.php:38]().

### Password Forgotten Template (`passwordforgotten.tpl.php`)
Provides a form to request a new password. It uses `newToken()` for CSRF protection on the recovery request [htdocs/core/tpl/passwordforgotten.tpl.php:154]().

**Sources:**
- [htdocs/core/tpl/login.tpl.php:1-187]()
- [htdocs/core/tpl/passwordforgotten.tpl.php:1-156]()

---

## Antivirus and File Security

Dolibarr integrates with antivirus software (like ClamAV) to scan uploaded files.

### Security Audit Page
[htdocs/admin/system/security.php]() provides a real-time audit of:
- **PHP Environment**: Checks `session.use_strict_mode`, `session.cookie_httponly`, and `open_basedir` [htdocs/admin/system/security.php:131-142]().
- **Web User**: Detects the OS user running the web server using `posix_getpwuid` or external `id` command [htdocs/admin/system/security.php:115-128]().
- **IP Restrictions**: Displays `$dolibarr_main_restrict_ip` status [htdocs/admin/system/security.php:40]().

**Sources:**
- [htdocs/admin/system/security.php:108-142]()
- [htdocs/core/lib/security.lib.php:37-47]()

---

## Summary of Security Functions

| Function | File | Description |
|----------|------|-------------|
| `dol_encode` | `security.lib.php` | Base64 + offset encoding (weak, for obfuscation) |
| `dol_decode` | `security.lib.php` | Decoding for `dol_encode` |
| `dolEncrypt` | `security.lib.php` | AES-256 reversible encryption |
| `dolDecrypt` | `security.lib.php` | AES-256 decryption |
| `dolGetRandomBytes` | `security.lib.php` | Cryptographically secure random bytes |
| `checkLoginPassEntity` | `security2.lib.php` | Multi-backend authentication orchestrator |
| `dol_session_start` | `filefunc.inc.php` | Secure wrapper for `session_start()` |

**Sources:**
- [htdocs/core/lib/security.lib.php:42-111]()
- [htdocs/core/lib/security.lib.php:129-235]()
- [htdocs/filefunc.inc.php:65-68]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [htdocs/accountancy/admin/template/card.php](htdocs/accountancy/admin/template/card.php)
- [htdocs/admin/company.php](htdocs/admin/company.php)
- [htdocs/admin/company_socialnetworks.php](htdocs/admin/company_socialnetworks.php)
- [htdocs/admin/const.php](htdocs/admin/const.php)
- [htdocs/admin/openinghours.php](htdocs/admin/openinghours.php)
- [htdocs/admin/security_headers_http.php](htdocs/admin/security_headers_http.php)
- [htdocs/admin/system/about.php](htdocs/admin/system/about.php)
- [htdocs/admin/system/browser.php](htdocs/admin/system/browser.php)
- [htdocs/admin/system/constall.php](htdocs/admin/system/constall.php)
- [htdocs/admin/system/database-tables.php](htdocs/admin/system/database-tables.php)
- [htdocs/admin/system/database.php](htdocs/admin/system/database.php)
- [htdocs/admin/system/dbtable.php](htdocs/admin/system/dbtable.php)
- [htdocs/admin/system/dolibarr.php](htdocs/admin/system/dolibarr.php)
- [htdocs/admin/system/perf.php](htdocs/admin/system/perf.php)
- [htdocs/admin/system/security.php](htdocs/admin/system/security.php)
- [htdocs/admin/tools/dolibarr_export.php](htdocs/admin/tools/dolibarr_export.php)
- [htdocs/admin/tools/dolibarr_import.php](htdocs/admin/tools/dolibarr_import.php)
- [htdocs/admin/tools/export.php](htdocs/admin/tools/export.php)
- [htdocs/admin/tools/export_files.php](htdocs/admin/tools/export_files.php)
- [htdocs/admin/tools/listsessions.php](htdocs/admin/tools/listsessions.php)
- [htdocs/admin/tools/purge.php](htdocs/admin/tools/purge.php)
- [htdocs/admin/tools/update.php](htdocs/admin/tools/update.php)
- [htdocs/conf/conf.php.example](htdocs/conf/conf.php.example)
- [htdocs/core/class/conf.class.php](htdocs/core/class/conf.class.php)
- [htdocs/core/class/html.formcompany.class.php](htdocs/core/class/html.formcompany.class.php)
- [htdocs/core/class/utils.class.php](htdocs/core/class/utils.class.php)
- [htdocs/core/lib/phpsessionindb.lib.php](htdocs/core/lib/phpsessionindb.lib.php)
- [htdocs/core/lib/security.lib.php](htdocs/core/lib/security.lib.php)
- [htdocs/core/tpl/contacts.tpl.php](htdocs/core/tpl/contacts.tpl.php)
- [htdocs/filefunc.inc.php](htdocs/filefunc.inc.php)
- [htdocs/install/mysql/migration/17.0.0-18.0.0.sql](htdocs/install/mysql/migration/17.0.0-18.0.0.sql)
- [htdocs/install/mysql/migration/20.0.0-21.0.0.sql](htdocs/install/mysql/migration/20.0.0-21.0.0.sql)
- [htdocs/install/mysql/tables/llx_bank_account.sql](htdocs/install/mysql/tables/llx_bank_account.sql)
- [htdocs/install/mysql/tables/llx_bank_import-bank.sql](htdocs/install/mysql/tables/llx_bank_import-bank.sql)
- [htdocs/install/mysql/tables/llx_c_tva.key.sql](htdocs/install/mysql/tables/llx_c_tva.key.sql)
- [htdocs/install/mysql/tables/llx_c_tva.sql](htdocs/install/mysql/tables/llx_c_tva.sql)
- [htdocs/install/mysql/tables/llx_holiday_config.key.sql](htdocs/install/mysql/tables/llx_holiday_config.key.sql)
- [htdocs/install/mysql/tables/llx_holiday_config.sql](htdocs/install/mysql/tables/llx_holiday_config.sql)
- [htdocs/install/mysql/tables/llx_societe_rib.sql](htdocs/install/mysql/tables/llx_societe_rib.sql)
- [htdocs/install/mysql/tables/llx_user_rib.sql](htdocs/install/mysql/tables/llx_user_rib.sql)
- [htdocs/master.inc.php](htdocs/master.inc.php)
- [htdocs/stripe/lib/stripe.lib.php](htdocs/stripe/lib/stripe.lib.php)

</details>



## Purpose and Scope

The Dolibarr configuration system manages application behavior through a multi-tier hierarchy: file-based settings in `conf.php`, global database constants in the `llx_const` table, and user-specific preferences in `llx_user_param`. This system provides centralized access to all settings via the global `$conf` object, ensuring data isolation in multi-company environments and persistence across sessions.

---

## Configuration Architecture Overview

Dolibarr's configuration system uses a three-tier hierarchy where each level can override or extend the previous one.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        FILE["conf.php<br/>(File System)"]
        GLOBAL["llx_const table<br/>(Global Database)"]
        USER["llx_user_param table<br/>(Per-User Database)"]
    end
    
    subgraph "Code Entity Space"
        CONF["$conf object<br/>(class Conf)"]
        CONFFILE["$conf->file<br/>(stdClass)"]
        CONFDB["$conf->db<br/>(stdClass)"]
        CONFGLOBAL["$conf->global<br/>(stdClass)"]
        CONFMODULES["$conf->modules<br/>(array)"]
        CONFENTITY["$conf->entity<br/>(int)"]
    end
    
    subgraph "Access Helpers"
        GETGLOBAL["getDolGlobalString()<br/>getDolGlobalInt()"]
        GETUSER["getDolUserString()<br/>getDolUserInt()"]
    end
    
    FILE -->|Parsed in filefunc.inc.php| CONFFILE
    GLOBAL -->|Loaded in master.inc.php| CONFGLOBAL
    GLOBAL -->|Module activation| CONFMODULES
    USER -->|Loaded in master.inc.php| GETUSER
    
    CONFFILE --> CONF
    CONFDB --> CONF
    CONFGLOBAL --> CONF
    CONFMODULES --> CONF
    CONFENTITY --> CONF
    
    CONF --> GETGLOBAL
    CONF --> GETUSER
    
    GETGLOBAL -.reads.-> CONFGLOBAL
    GETUSER -.reads.-> USER
```

**Sources:**
- [htdocs/core/class/conf.class.php:34-154]()
- [htdocs/filefunc.inc.php:121-177]()
- [htdocs/master.inc.php:1-400]()

---

## The Conf Class

The `Conf` class is the central container for all configuration data. It is instantiated once during bootstrap and made available globally as `$conf`.

### Core Properties

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `$file` | `Object` | Properties found in `conf.php` (paths, instance ID) | [htdocs/core/class/conf.class.php:39]() |
| `$db` | `Object` | Database connection properties (host, user, type) | [htdocs/core/class/conf.class.php:44]() |
| `$global` | `Object` | Global setup found in `llx_const` database table | [htdocs/core/class/conf.class.php:49]() |
| `$modules` | `array` | List of activated modules (key => module name) | [htdocs/core/class/conf.class.php:120]() |
| `$modules_parts` | `array` | Feature registration for modules (hooks, tabs, etc.) | [htdocs/core/class/conf.class.php:124]() |
| `$entity` | `int` | Current running instance ID for multi-company (default 1) | [htdocs/core/class/conf.class.php:149]() |
| `$theme` | `string` | Current theme name (e.g., "eldy") | [htdocs/core/class/conf.class.php:100]() |
| `$cache` | `array` | Store for transient query results to avoid DB hits | [htdocs/core/class/conf.class.php:129]() |

### Module-Specific Dynamic Objects
For every enabled module, the system populates a dynamic property on `$conf` (e.g., `$conf->product`, `$conf->invoice`). These objects typically contain:
- `enabled`: Boolean status.
- `dir_output`: Base directory for generated documents.
- `dir_temp`: Path for temporary files.

**Sources:**
- [htdocs/core/class/conf.class.php:241-326]()
- [htdocs/core/class/conf.class.php:120-130]()

---

## Configuration Loading Sequence

The configuration is loaded in a precise sequence during the bootstrap process to ensure dependencies are met.

```mermaid
sequenceDiagram
    participant S as Script (index.php)
    participant F as filefunc.inc.php
    participant C as conf.php
    participant M as master.inc.php
    participant DB as DoliDB
    participant T as llx_const
    
    S->>F: require 'filefunc.inc.php'
    F->>C: include_once 'conf.php'
    Note over C: Sets $dolibarr_main_db_host, etc.
    C-->>F: Variables defined
    
    S->>M: require 'master.inc.php'
    M->>M: $conf = new Conf()
    M->>M: Populate $conf->file from conf.php
    
    M->>DB: $db = getDoliDBInstance(...)
    DB-->>M: Connection established
    
    M->>T: SELECT name, value FROM llx_const WHERE entity IN (0, $conf->entity)
    T-->>M: Configuration rows
    
    M->>M: Populate $conf->global->NAME = VALUE
    M->>M: Identify enabled modules (MAIN_MODULE_*)
    
    M-->>S: Environment Ready
```

### 1. File-Based Setup (`conf.php`)
The `conf.php` file defines the environment. Key variables include:
- `$dolibarr_main_db_host`: Database server address. [htdocs/filefunc.inc.php:142]()
- `$dolibarr_main_instance_unique_id`: Used for encryption seeds. [htdocs/core/lib/security.lib.php:150]()
- `$dolibarr_main_document_root`: Physical path to web files. [htdocs/filefunc.inc.php:137]()

### 2. Database Constants (`llx_const`)
Global settings are stored in the `llx_const` table. These are loaded into `$conf->global`.
- **Entity Logic**: Rows with `entity = 0` are global. Rows with `entity = $conf->entity` override globals for that specific company instance. [htdocs/core/class/conf.class.php:149-154]()

**Sources:**
- [htdocs/filefunc.inc.php:121-190]()
- [htdocs/master.inc.php:1-400]()
- [htdocs/core/class/conf.class.php:34-154]()

---

## Accessing Configuration Values

Developers must use standardized helper functions to access configuration to ensure type safety and handle default values.

### Global Settings
Use these functions to retrieve values from `$conf->global`:

| Function | File | Description |
|----------|------|-------------|
| `getDolGlobalString()` | `functions.lib.php` | Returns value as string. |
| `getDolGlobalInt()` | `functions.lib.php` | Returns value as integer. |
| `getDolGlobalBool()` | `functions.lib.php` | Returns value as boolean (0/1/true/false). |

### User Preferences
Preferences stored in `llx_user_param` are accessed via:
- `getDolUserString($key, $default, $tmpuser)`: Retrieves a per-user setting.

### Persistent Storage
To save a setting to the database, use:
- `dolibarr_set_const($db, $name, $value, $type, $visible, $note, $entity)`: This function handles both insertion and updating of configuration constants. It also manages encryption if the data is sensitive. [htdocs/core/lib/security.lib.php:119]()

**Sources:**
- [htdocs/core/lib/security.lib.php:117-130]()
- [htdocs/core/lib/admin.lib.php:1-100]()
- [htdocs/admin/const.php:1-50]()

---

## Security and Encryption in Configuration

Dolibarr supports symmetric encryption for sensitive configuration values (like passwords or API keys) stored in the database.

### dolEncrypt and dolDecrypt
- **Encryption Algorithm**: Uses `AES-256-CTR` by default. [htdocs/core/lib/security.lib.php:114]()
- **Key Management**: Uses `$conf->file->instance_unique_id` from `conf.php` as the encryption key if no specific key is provided. [htdocs/core/lib/security.lib.php:144-152]()
- **Storage Format**: Encrypted strings are prefixed with `dolcrypt:CIPHERING:seed:cryptedpass`. [htdocs/core/lib/security.lib.php:125]()

### Configuration Integrity
The system provides admin tools to inspect the environment and security headers:
- **Security Audit**: `htdocs/admin/system/security.php` displays PHP environment settings (e.g., `session.use_strict_mode`, `open_basedir`) and validates file permissions. [htdocs/admin/system/security.php:131-142]()

**Sources:**
- [htdocs/core/lib/security.lib.php:114-182]()
- [htdocs/admin/system/security.php:1-150]()

---

## Administrative Tools

Dolibarr includes several built-in tools for managing and inspecting the configuration and database.

### Database Inspection
- **Database Tables**: `htdocs/admin/system/database-tables.php` provides a list of all tables in the schema, their engine, and row counts.
- **Table Details**: `htdocs/admin/system/dbtable.php` allows viewing the specific structure (fields, indexes) of a single table.

### Maintenance and Export
- **Database Export**: `htdocs/admin/tools/dolibarr_export.php` provides a wizard for creating backups using `mysqldump` or `pg_dump`. [htdocs/admin/tools/dolibarr_export.php:192-205]()
- **File Purge**: `Utils::purgeFiles()` handles the deletion of temporary files, log files, and old exports based on retention policies. [htdocs/core/class/utils.class.php:80-110]()

### System Information
- **Browser Info**: The `$conf->browser` object stores detected client information (OS, layout, UA) to allow for UI optimizations like `dol_optimize_smallscreen`. [htdocs/core/class/conf.class.php:54]() [htdocs/core/class/conf.class.php:169]()

**Sources:**
- [htdocs/admin/tools/dolibarr_export.php:148-210]()
- [htdocs/core/class/utils.class.php:72-105]()
- [htdocs/core/class/conf.class.php:52-175]()

---

# Page: Menu and Navigation

# Menu and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/menus.php](htdocs/admin/menus.php)
- [htdocs/admin/menus/edit.php](htdocs/admin/menus/edit.php)
- [htdocs/admin/menus/index.php](htdocs/admin/menus/index.php)
- [htdocs/admin/sms.php](htdocs/admin/sms.php)
- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/class/html.formadmin.class.php](htdocs/core/class/html.formadmin.class.php)
- [htdocs/core/class/menu.class.php](htdocs/core/class/menu.class.php)
- [htdocs/core/class/menubase.class.php](htdocs/core/class/menubase.class.php)
- [htdocs/core/get_menudiv.php](htdocs/core/get_menudiv.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/lib/treeview.lib.php](htdocs/core/lib/treeview.lib.php)
- [htdocs/core/menus/init_menu_auguria.sql](htdocs/core/menus/init_menu_auguria.sql)
- [htdocs/core/menus/standard/auguria.lib.php](htdocs/core/menus/standard/auguria.lib.php)
- [htdocs/core/menus/standard/auguria_menu.php](htdocs/core/menus/standard/auguria_menu.php)
- [htdocs/core/menus/standard/eldy.lib.php](htdocs/core/menus/standard/eldy.lib.php)
- [htdocs/core/menus/standard/eldy_menu.php](htdocs/core/menus/standard/eldy_menu.php)
- [htdocs/core/menus/standard/empty.php](htdocs/core/menus/standard/empty.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/install/mysql/tables/llx_menu.sql](htdocs/install/mysql/tables/llx_menu.sql)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)
- [htdocs/user/hierarchy.php](htdocs/user/hierarchy.php)
- [htdocs/user/home.php](htdocs/user/home.php)
- [htdocs/user/list.php](htdocs/user/list.php)

</details>



Dolibarr's navigation system consists of three primary components: the **top horizontal menu** (main modules), the **left vertical menu** (context-specific options), and **tab navigation** (object-specific views). This page focuses on the tab generation system, the `societe_prepare_head()` function pattern, dynamic navigation, and the implementation of menu systems like **Eldy** and **Auguria**.

## Navigation Architecture Overview

Dolibarr's navigation system has three layers:

1.  **Top Menu**: Module-level navigation (companies, products, billing, etc.).
2.  **Left Menu**: Context-specific options within a module (e.g., "New Third Party", "List").
3.  **Tabs**: Object-level navigation within card views (e.g., "Card", "Contacts", "Documents").

The system is built on the **prepare_head pattern**: each module provides a `*_prepare_head()` function that returns an array of tab definitions. These functions dynamically construct tabs based on enabled modules (`isModEnabled()`), user permissions (`$user->hasRight()`), and object state.

### Navigation Component Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        TopNav["Top Navigation Bar"]
        SideNav["Vertical Side Menu"]
        ObjectTabs["Object Record Tabs"]
    end

    subgraph "Code Entity Space"
        EldyLib["htdocs/core/menus/standard/eldy.lib.php"]
        PrintEldy["print_eldy_menu()"]
        SocPrepHead["societe_prepare_head()"]
        MenuBase["Menubase Class"]
        DoliFicheHead["dol_fiche_head()"]
    end

    TopNav --- PrintEldy
    SideNav --- EldyLib
    ObjectTabs --- SocPrepHead
    PrintEldy --- MenuBase
    SocPrepHead --- DoliFicheHead
```

Sources:
- [htdocs/core/menus/standard/eldy.lib.php:49-157]()
- [htdocs/core/lib/company.lib.php:43-161]()
- [htdocs/core/class/menubase.class.php:1-50]()

---

## Tab Generation Flow

The tab system is the most frequently used navigation component in card views. The following diagram illustrates the flow from a page controller to the final HTML rendering.

### Tab Rendering Sequence

```mermaid
sequenceDiagram
    participant Page as htdocs/societe/card.php
    participant PrepHead as societe_prepare_head()
    participant Cache as memory.lib.php (dol_getcache)
    participant DB as DoliDB (SQL Queries)
    participant Hook as HookManager (executeHooks)
    participant Renderer as functions2.lib.php (dol_get_fiche_head)
    
    Page->>PrepHead: Call with Societe object
    PrepHead->>PrepHead: Init $head array
    
    Note over PrepHead, Cache: Performance Optimization
    PrepHead->>Cache: dol_getcache('count_contacts_thirdparty_ID')
    alt Cache Miss
        PrepHead->>DB: SELECT COUNT(p.rowid) FROM llx_socpeople
        DB-->>PrepHead: Return count
        PrepHead->>Cache: dol_setcache(key, count, 120)
    else Cache Hit
        Cache-->>PrepHead: Return count
    end
    
    PrepHead->>PrepHead: Add 'contact' tab with badge
    
    PrepHead->>Hook: executeHooks('tabsThirdparty')
    Hook-->>PrepHead: Append external module tabs
    
    PrepHead-->>Page: Return $head array
    Page->>Renderer: dol_get_fiche_head($head, 'card', title)
    Renderer-->>Page: HTML Output
```

Sources:
- [htdocs/core/lib/company.lib.php:43-96]()
- [htdocs/core/lib/company.lib.php:327-333]()
- [htdocs/comm/action/card.php:142-162]()

---

## The societe_prepare_head Function

The `societe_prepare_head()` function in `htdocs/core/lib/company.lib.php` is the canonical example of the tab preparation pattern. It constructs the navigation array based on the business object's properties.

### Tab Array Format
The array returned by these functions follows a specific three-element structure for each entry:
1.  `[0]`: The URL for the link.
2.  `[1]`: The label to display (often translated and may include HTML badges).
3.  `[2]`: A unique key identifier for the tab.

### Key Logic in societe_prepare_head
- **Permissions**: Checks `$user->hasRight('societe', 'contact', 'lire')` before adding the Contacts tab [htdocs/core/lib/company.lib.php:57-57]().
- **Module Activation**: Uses `isModEnabled('member')` or `isModEnabled('accounting')` to conditionally show integration tabs [htdocs/core/lib/company.lib.php:104-104](), [htdocs/core/lib/company.lib.php:144-144]().
- **Dynamic Labels**: Changes labels from "Customer" to "Prospect" based on `$object->client` status [htdocs/core/lib/company.lib.php:109-122]().

Sources:
- [htdocs/core/lib/company.lib.php:43-161]()

---

## Menu Systems: Eldy and Auguria

Dolibarr supports different menu "handlers." The two most prominent are **Eldy** (the default modern theme) and **Auguria** (a legacy/alternative style).

### Eldy Menu Implementation
The Eldy menu is implemented in `htdocs/core/menus/standard/eldy.lib.php`. It builds a nested array of menu entries.

- **Home Page Detection**: Resolves the landing page via `MAIN_HOME_PAGE` global or user setting [htdocs/core/menus/standard/eldy.lib.php:77-82]().
- **Visibility Logic**: Uses `isVisibleToUserType()` to filter entries for external vs. internal users [htdocs/core/menus/standard/eldy.lib.php:113-113]().
- **Icons**: Integrates FontAwesome and standard Dolibarr pictos via `img_picto()` [htdocs/core/menus/standard/eldy.lib.php:121-121]().

### Auguria Menu Implementation
Auguria relies more heavily on the database-driven menu system.
- **Database Loading**: It uses `Menubase::menuTopCharger()` to pull entries from the `llx_menu` table [htdocs/core/menus/standard/auguria.lib.php:55-56]().
- **Substitutions**: Supports dynamic URL variables via `make_substitutions()` [htdocs/core/menus/standard/auguria.lib.php:81-81]().

Sources:
- [htdocs/core/menus/standard/eldy.lib.php:49-157]()
- [htdocs/core/menus/standard/auguria.lib.php:43-146]()

---

## Menu Database and SQL Definitions

The core menu structure is defined in the database, allowing for persistent customization.

### Menu Table: llx_menu
The `llx_menu` table stores the static hierarchy of the navigation system.
- **`fk_menu`**: Defines parent-child relationships for sub-menus [htdocs/core/menus/init_menu_auguria.sql:15-15]().
- **`perms`**: A PHP expression evaluated at runtime to determine if the user has rights to see the entry [htdocs/core/menus/init_menu_auguria.sql:16-16]().
- **`enabled`**: A PHP expression (e.g., `isModEnabled("societe")`) to hide menus when modules are inactive [htdocs/core/menus/init_menu_auguria.sql:16-16]().

### SQL Initialization
Menu entries are inserted during module activation or system installation. For example, `init_menu_auguria.sql` defines the top-level icons for Home, Third Parties, and Products [htdocs/core/menus/init_menu_auguria.sql:15-17]().

Sources:
- [htdocs/core/menus/init_menu_auguria.sql:1-26]()

---

## Dynamic Navigation and Filtering

Navigation is often combined with filtering, especially in list views like the Agenda.

### Filter Forms
The function `print_actions_filter()` in `htdocs/core/lib/agenda.lib.php` generates standardized search bars that integrate with the navigation context.
- **Multi-select**: Supports filtering by multiple event types if `MAIN_ENABLE_MULTISELECT_TYPE` is set [htdocs/core/lib/agenda.lib.php:98-102]().
- **Contextual Search**: Includes project, third party, and user group filters based on active permissions [htdocs/core/lib/agenda.lib.php:106-157]().

### Status Selection
The `FormActions::form_select_status_action()` method provides the standard dropdown for navigation based on object state (e.g., "To Do", "Running", "Done") [htdocs/core/class/html.formactions.class.php:71-117]().

Sources:
- [htdocs/core/lib/agenda.lib.php:54-157]()
- [htdocs/core/class/html.formactions.class.php:71-171]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/get_changed_php.sh](.github/scripts/get_changed_php.sh)
- [htdocs/admin/external_rss.php](htdocs/admin/external_rss.php)
- [htdocs/core/actions_linkedfiles.inc.php](htdocs/core/actions_linkedfiles.inc.php)
- [htdocs/core/ajax/ajaxdirpreview.php](htdocs/core/ajax/ajaxdirpreview.php)
- [htdocs/core/ajax/ajaxdirtree.php](htdocs/core/ajax/ajaxdirtree.php)
- [htdocs/core/ajax/ajaxuploadpage.php](htdocs/core/ajax/ajaxuploadpage.php)
- [htdocs/core/boxes/box_external_rss.php](htdocs/core/boxes/box_external_rss.php)
- [htdocs/core/class/html.formfile.class.php](htdocs/core/class/html.formfile.class.php)
- [htdocs/core/class/rssparser.class.php](htdocs/core/class/rssparser.class.php)
- [htdocs/core/class/vcard.class.php](htdocs/core/class/vcard.class.php)
- [htdocs/core/lib/ecm.lib.php](htdocs/core/lib/ecm.lib.php)
- [htdocs/core/lib/files.lib.php](htdocs/core/lib/files.lib.php)
- [htdocs/core/lib/xcal.lib.php](htdocs/core/lib/xcal.lib.php)
- [htdocs/core/tpl/filemanager.tpl.php](htdocs/core/tpl/filemanager.tpl.php)
- [htdocs/core/upload_page.php](htdocs/core/upload_page.php)
- [htdocs/document.php](htdocs/document.php)
- [htdocs/ecm/class/ecmdirectory.class.php](htdocs/ecm/class/ecmdirectory.class.php)
- [htdocs/ecm/class/ecmfiles.class.php](htdocs/ecm/class/ecmfiles.class.php)
- [htdocs/ecm/class/htmlecm.form.class.php](htdocs/ecm/class/htmlecm.form.class.php)
- [htdocs/ecm/dir_add_card.php](htdocs/ecm/dir_add_card.php)
- [htdocs/ecm/dir_card.php](htdocs/ecm/dir_card.php)
- [htdocs/ecm/file_card.php](htdocs/ecm/file_card.php)
- [htdocs/ecm/file_note.php](htdocs/ecm/file_note.php)
- [htdocs/ecm/index.php](htdocs/ecm/index.php)
- [htdocs/ecm/index_auto.php](htdocs/ecm/index_auto.php)
- [htdocs/ecm/index_medias.php](htdocs/ecm/index_medias.php)
- [htdocs/ecm/search.php](htdocs/ecm/search.php)
- [htdocs/ecm/tpl/enablefiletreeajax.tpl.php](htdocs/ecm/tpl/enablefiletreeajax.tpl.php)
- [htdocs/install/mysql/tables/llx_ecm_directories.sql](htdocs/install/mysql/tables/llx_ecm_directories.sql)
- [htdocs/install/mysql/tables/llx_ecm_files.key.sql](htdocs/install/mysql/tables/llx_ecm_files.key.sql)
- [htdocs/install/mysql/tables/llx_ecm_files.sql](htdocs/install/mysql/tables/llx_ecm_files.sql)
- [htdocs/langs/en_US/ecm.lang](htdocs/langs/en_US/ecm.lang)
- [htdocs/public/ticket/document.php](htdocs/public/ticket/document.php)
- [htdocs/public/users/view.php](htdocs/public/users/view.php)
- [htdocs/user/vcard.php](htdocs/user/vcard.php)
- [htdocs/user/virtualcard.php](htdocs/user/virtualcard.php)
- [htdocs/viewimage.php](htdocs/viewimage.php)
- [htdocs/webportal/controllers/document.controller.class.php](htdocs/webportal/controllers/document.controller.class.php)
- [htdocs/website/samples/wrapper.php](htdocs/website/samples/wrapper.php)

</details>



This page covers Dolibarr's file management infrastructure, including core file operations, upload security, Electronic Content Management (ECM), and the serving of documents through secure wrappers.

## File System Architecture

Dolibarr separates application code from data. Files are stored in `$dolibarr_main_data_root` (often referred to as `DOL_DATA_ROOT`), which is configured in `conf.php`. This directory should ideally be located outside the web server's document root for security.

### Directory Structure and Path Constants

| Path Variable | Example Value | Purpose |
|---------------|---------------|---------|
| `DOL_DOCUMENT_ROOT` | `/var/www/htdocs` | Application source code root. |
| `DOL_DATA_ROOT` | `/var/documents` | File storage root for all generated and uploaded files. |
| `$conf->ecm->dir_output` | `$DOL_DATA_ROOT/ecm` | Root for manual ECM directories [htdocs/core/ajax/ajaxdirpreview.php:91](). |
| `$conf->entity` | `1` | Used to isolate data in multi-company setups [htdocs/document.php:139](). |

The system uses `modulepart` identifiers (e.g., `facture`, `propal`, `product`) to route requests to specific subdirectories within the data root.

**Sources:**
- [htdocs/document.php:28-34]()
- [htdocs/document.php:139-150]()
- [htdocs/core/ajax/ajaxdirpreview.php:91-93]()

## Core File Operations

The library `htdocs/core/lib/files.lib.php` provides the primary API for file system interactions. These functions wrap standard PHP operations with additional logic for UTF-8 compatibility, logging, and security.

### Key Functions

| Function | Definition | Purpose |
|----------|------------|---------|
| `dol_basename()` | [htdocs/core/lib/files.lib.php:39-42]() | Returns the filename part of a path, safe for Cyrillic characters. |
| `dol_dir_list()` | [htdocs/core/lib/files.lib.php:64-65]() | Scans directories with recursive support and regex filtering. |
| `dol_mimetype()` | [htdocs/website/samples/wrapper.php:130]() | Detects the MIME type of a file based on extension. |

### File System Interaction Logic

```mermaid
graph TD
    subgraph "Code Entity Space"
        FL["files.lib.php"]
        D_LIST["dol_dir_list()"]
        D_BASE["dol_basename()"]
    end

    subgraph "Natural Language Space"
        OP1["Scan Directory"]
        OP2["Get Filename"]
        OP3["Filter Results"]
    end

    OP1 --> D_LIST
    OP2 --> D_BASE
    OP3 --> D_LIST
    
    D_LIST -- "Uses" --> GLOB["PHP glob()"]
    D_LIST -- "Uses" --> PREG["preg_match() filters"]
```

**Sources:**
- [htdocs/core/lib/files.lib.php:39-130]()
- [htdocs/website/samples/wrapper.php:130-131]()

## File Upload Security

Dolibarr implements a multi-layered security approach for file uploads to prevent malicious execution and unauthorized access.

### Security Validation Layers

1.  **Extension Renaming**: Executable scripts (e.g., `.php`, `.php3`, `.pl`, `.cgi`) are typically renamed by adding `.noexe` to the extension unless specifically configured otherwise.
2.  **Size Enforcement**: Uploads are checked against `MAX_FILE_SIZE` and PHP's `post_max_size` [htdocs/core/actions_linkedfiles.inc.php:47-53]().
3.  **Antivirus Integration**: Files can be scanned via `dolCheckVirus()` (configured via `MAIN_ANTIVIRUS_COMMAND`).
4.  **Filename Sanitization**: Files containing `__.*__` are rejected to prevent internal naming conflicts [htdocs/core/actions_linkedfiles.inc.php:97-101]().

### Upload Processing Flow

The file `htdocs/core/actions_linkedfiles.inc.php` acts as the central controller for processing uploads across various modules.

```mermaid
sequenceDiagram
    participant B as Browser
    participant P as Page (e.g. invoice card)
    participant AL as actions_linkedfiles.inc.php
    participant S as Security Checks
    participant FS as File System

    B->>P: POST multipart/form-data
    P->>AL: Include actions_linkedfiles.inc.php
    AL->>S: Check post_max_size [htdocs/core/actions_linkedfiles.inc.php:47]
    AL->>S: Validate $permissiontoadd [htdocs/core/actions_linkedfiles.inc.php:59]
    AL->>S: Check filename for illegal patterns [htdocs/core/actions_linkedfiles.inc.php:97]
    S-->>AL: Validation Result
    alt Valid
        AL->>FS: dol_add_file_process()
        FS-->>P: Success Message
    else Invalid
        AL-->>P: setEventMessages(Error)
    end
```

**Sources:**
- [htdocs/core/actions_linkedfiles.inc.php:47-118]()
- [htdocs/core/class/html.formfile.class.php:113-116]()

## Electronic Content Management (ECM)

The ECM system provides a structured way to manage files both manually and automatically. It uses the `llx_ecm_files` table to store metadata and indexing information.

### Data Model

- **`EcmDirectory`**: Manages the directory tree structure [htdocs/ecm/class/ecmdirectory.class.php]().
- **`EcmFiles`**: Manages file metadata, including labels, descriptions, and sharing hashes [htdocs/ecm/class/ecmfiles.class.php:37-160]().

| Field | Purpose |
|-------|---------|
| `ref` | Hash of filename + filepath [htdocs/ecm/class/ecmfiles.class.php:162](). |
| `label` | Hash of file content [htdocs/ecm/class/ecmfiles.class.php:163](). |
| `share` | Public hash for external file sharing [htdocs/ecm/class/ecmfiles.class.php:164](). |
| `src_object_type` | Link to business module (e.g., 'invoice') [htdocs/ecm/class/ecmfiles.class.php:168](). |

### Automatic vs Manual ECM
- **Manual**: Users create directories via the ECM module [htdocs/ecm/index.php]().
- **Automatic**: The system mirrors the business object structure (e.g., `documents/facture/REF/`) and synchronizes it with the database [htdocs/ecm/index_auto.php:175-214]().

**Sources:**
- [htdocs/ecm/class/ecmfiles.class.php:37-173]()
- [htdocs/ecm/index_auto.php:175-214]()
- [htdocs/install/mysql/tables/llx_ecm_files.sql]()

## Document Serving and Wrappers

Files stored in the data root are not directly accessible via URL. Dolibarr uses "wrapper" scripts to serve files after verifying permissions.

### Serving Components

- **`document.php`**: The main wrapper for downloading documents [htdocs/document.php:28-34]().
- **`viewimage.php`**: Specialized wrapper for displaying images and thumbnails in the UI [htdocs/viewimage.php:24-29]().
- **`wrapper.php`**: A sample wrapper used by the Website module to serve public assets [htdocs/website/samples/wrapper.php:19-23]().

### Access Control Logic

When a file is requested via `document.php`:
1.  **Public Access**: If a `hashp` (public hash) is provided, the system checks `llx_ecm_files` for a matching share key [htdocs/document.php:179-185]().
2.  **Private Access**: The system verifies the user's session and specific module permissions (e.g., `facture` -> `lire` right) [htdocs/document.php:122-132]().
3.  **Security Headers**: To prevent sniffing and frame injection, headers like `X-Content-Type-Options: nosniff` and `Content-Security-Policy` are set [htdocs/document.php:36](), [htdocs/website/samples/wrapper.php:77]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        DOC_PHP["document.php"]
        VIEW_IMG["viewimage.php"]
        HASHP["GET hashp"]
        MPART["GET modulepart"]
    end

    subgraph "Security Logic"
        AUTH["Session Check"]
        PERM["hasRight() Check"]
        SHARE["Share Key Check"]
    end

    DOC_PHP --> HASHP
    DOC_PHP --> MPART
    HASHP --> SHARE
    MPART --> AUTH
    AUTH --> PERM
    
    SHARE --> SERVE["Serve File"]
    PERM --> SERVE
```

**Sources:**
- [htdocs/document.php:36-64]()
- [htdocs/document.php:179-185]()
- [htdocs/viewimage.php:24-105]()
- [htdocs/website/samples/wrapper.php:55-111]()

## UI Components for File Management

Dolibarr provides standardized UI components for file listing and uploading via the `FormFile` class.

### FormFile Class Features

- **`showImageToEdit()`**: Renders an image with delete and upload controls, handling thumbnail generation [htdocs/core/class/html.formfile.class.php:81-151]().
- **`form_attach_new_file()`**: Generates the standard upload form seen on document tabs [htdocs/core/class/html.formfile.class.php:155-165]().
- **`filemanager.tpl.php`**: A template for the full-featured ECM file browser, including directory trees and toolbar actions [htdocs/core/tpl/filemanager.tpl.php:1-58]().

### File Manager Toolbar
The file manager includes actions for:
- Creating directories [htdocs/core/tpl/filemanager.tpl.php:107-116]().
- Resyncing directories with the database [htdocs/core/tpl/filemanager.tpl.php:119-122]().
- Converting images to WebP format [htdocs/core/tpl/filemanager.tpl.php:125-134]().

**Sources:**
- [htdocs/core/class/html.formfile.class.php:38-151]()
- [htdocs/core/tpl/filemanager.tpl.php:98-134]()
- [htdocs/core/ajax/ajaxdirpreview.php:217-222]()

## Specialized File Formats

Dolibarr includes libraries for managing non-standard file types:
- **vCard**: Generating contact files (`.vcf`) [htdocs/public/users/view.php:102-103]().
- **iCalendar/vCalendar**: Building calendar exports (`.ics`, `.vcs`) [htdocs/core/lib/xcal.lib.php:36-152]().
- **RSS**: Parsing and generating RSS feeds [htdocs/website/samples/wrapper.php:150-180]().

**Sources:**
- [htdocs/core/lib/xcal.lib.php:36-152]()
- [htdocs/public/users/view.php:102-103]()
- [htdocs/website/samples/wrapper.php:150-180]()

---

# Page: Business Objects

# Business Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

This page documents Dolibarr's **Business Objects** architecture—the foundational layer of classes representing business entities such as customers, products, invoices, orders, and contracts. All business objects inherit from the `CommonObject` base class, which provides standardized CRUD operations, metadata management, trigger integration, and UI generation capabilities.

For detailed information about specific business object types, see:
- Third parties (customers, prospects, suppliers): [Third Parties](#3.2)
- Products and services: [Products and Services](#3.3)
- Contacts: [Contacts](#3.4)
- Users and membership: [Users and Members](#3.5)

For information about document-specific objects (invoices, orders, proposals), see [Commercial Workflow](#4).

---

## CommonObject Base Class

The `CommonObject` class ([htdocs/core/class/commonobject.class.php:54]()) serves as the abstract parent class for all business entities. It provides a consistent interface and common functionality across all business objects in Dolibarr.

### Core Responsibilities

**CommonObject Class Structure**

```mermaid
classDiagram
    class CommonObject {
        +DoliDB db
        +int id
        +int entity
        +string element
        +string table_element
        +array fields
        +string error
        +array errors
        +array array_options
        +int create(User user)
        +int fetch(int id, string ref)
        +int update(User user, int notrigger)
        +int delete(User user)
        +int call_trigger(string triggerName, User user)
        +int fetchObjectLinked()
        +int setStatut(int status)
        +string getLibStatut(int mode)
        +int insertExtraFields()
        +int updateExtraFields()
    }
    
    class DolDeprecationHandler {
        <<trait>>
    }
    
    class CommonTrigger {
        <<trait>>
        +string TRIGGER_PREFIX
        +int call_trigger(string triggerName, User user)
    }
    
    CommonObject --|> DolDeprecationHandler : uses
    CommonObject --|> CommonTrigger : uses
```

**Sources:** [htdocs/core/class/commonobject.class.php:54-152]()

### Essential Properties

| Property | Type | Description |
|----------|------|-------------|
| `$db` | `DoliDB` | Database handler instance [htdocs/core/class/commonobject.class.php:67]() |
| `$id` | `int` | Primary key identifier [htdocs/core/class/commonobject.class.php:72]() |
| `$element` | `string` | Element type identifier (e.g., 'product', 'societe', 'facture') [htdocs/core/class/commonobject.class.php:108]() |
| `$table_element` | `string` | Database table name without prefix [htdocs/core/class/commonobject.class.php:126]() |
| `$fields` | `array` | Metadata array defining structure, validation, and UI rendering [htdocs/core/class/commonobject.class.php:156]() |
| `$entity` | `int` | Multi-company entity ID [htdocs/core/class/commonobject.class.php:77]() |
| `$array_options` | `array` | Extrafields key-value storage [htdocs/core/class/commonobject.class.php:152]() |

**Sources:** [htdocs/core/class/commonobject.class.php:59-156]()

---

## The $fields Metadata Array

The `$fields` property is a powerful metadata array that serves as a **single source of truth** for both database schema definition and UI generation. Each business object class defines this array to describe its table structure and presentation requirements.

### Structure and Format

```mermaid
graph LR
    FIELDS["$fields array"] --> FIELDNAME1["'fieldname1'"]
    FIELDS --> FIELDNAME2["'fieldname2'"]
    
    FIELDNAME1 --> TYPE["type: 'varchar(100)'<br/>'integer'<br/>'double(24,8)'<br/>'date'<br/>'text'<br/>'select'<br/>etc."]
    FIELDNAME1 --> LABEL["label: translation key"]
    FIELDNAME1 --> VISIBLE["visible: -6 to 6<br/>controls list/form display"]
    FIELDNAME1 --> ENABLED["enabled: condition<br/>when field is active"]
    FIELDNAME1 --> NOTNULL["notnull: 1/0<br/>database constraint"]
```

### Field Definition Options

| Option | Type | Description |
|--------|------|-------------|
| `type` | string | Data type: `varchar(x)`, `integer`, `price`, `date`, `boolean`, etc. [htdocs/core/class/commonobject.class.php:158-168]() |
| `label` | string | Translation key for field label [htdocs/core/class/commonobject.class.php:171]() |
| `enabled` | string\|int | Condition for field management (e.g. `isModEnabled("multicurrency")`) [htdocs/core/class/commonobject.class.php:175]() |
| `visible` | int | Visibility: `-6` to `6` controlling display in lists and forms [htdocs/core/class/commonobject.class.php:156]() |
| `notnull` | int | Database constraint: `1`=Required, `0`=Optional [htdocs/core/class/commonobject.class.php:156]() |
| `searchall` | int | Include in quick search: `1`=Yes [htdocs/core/class/commonobject.class.php:156]() |

**Sources:** [htdocs/core/class/commonobject.class.php:156-175]()

---

## Business Object Inheritance Hierarchy

Dolibarr organizes business objects into a hierarchy with `CommonObject` at the root. Specialized intermediate classes like `CommonInvoice` and `CommonOrder` provide shared functionality for commercial documents.

**Complete Business Object Hierarchy**

```mermaid
classDiagram
    class CommonObject {
        <<abstract>>
        +create()
        +fetch()
        +update()
        +delete()
    }
    
    class CommonInvoice {
        <<abstract>>
    }
    
    class CommonOrder {
        <<abstract>>
    }
    
    class Facture {
        +ref
        +total_ttc
    }
    
    class FactureFournisseur {
        +ref
        +total_ttc
    }
    
    class Commande {
        +ref
        +billed
    }
    
    class CommandeFournisseur {
        +ref
        +billed
    }
    
    class Propal {
        +ref
        +price
    }
    
    CommonObject <|-- CommonInvoice
    CommonObject <|-- CommonOrder
    CommonObject <|-- Propal
    
    CommonInvoice <|-- Facture
    CommonInvoice <|-- FactureFournisseur
    
    CommonOrder <|-- Commande
    CommonOrder <|-- CommandeFournisseur
```

**Sources:** [htdocs/compta/facture/class/facture.class.php:66](), [htdocs/fourn/class/fournisseur.facture.class.php:54](), [htdocs/commande/class/commande.class.php:51](), [htdocs/fourn/class/fournisseur.commande.class.php:54](), [htdocs/comm/propal/class/propal.class.php:55]()

### Key Classes and Elements

| Class | Element | Table Element | Description |
|-------|---------|---------------|-------------|
| `Facture` | `facture` | `facture` | Customer Invoice [htdocs/compta/facture/class/facture.class.php:73-78]() |
| `FactureFournisseur` | `invoice_supplier` | `facture_fourn` | Supplier Invoice [htdocs/fourn/class/fournisseur.facture.class.php:61-66]() |
| `Commande` | `commande` | `commande` | Sales Order [htdocs/commande/class/commande.class.php:58-69]() |
| `CommandeFournisseur` | `order_supplier` | `commande_fournisseur` | Purchase Order [htdocs/fourn/class/fournisseur.commande.class.php:61-66]() |
| `Propal` | `propal` | `propal` | Commercial Proposal [htdocs/comm/propal/class/propal.class.php:68-73]() |
| `Expedition` | `shipping` | `expedition` | Shipment [htdocs/expedition/card.php:117]() |

---

## Document Workflow and Conversion

Business objects facilitate the commercial workflow through conversion methods. Objects track their origin using `origin` and `origin_id` properties to maintain the link to the preceding document in the chain.

**Code Entity Space Workflow**

```mermaid
graph LR
    PROPAL["class Propal<br/>(htdocs/comm/propal/class/propal.class.php)"] -->|"createFromProposal()"| ORDER["class Commande<br/>(htdocs/commande/class/commande.class.php)"]
    ORDER -->|"createFromOrder()"| INVOICE["class Facture<br/>(htdocs/compta/facture/class/facture.class.php)"]
    ORDER -->|"createFromOrder()"| SHIPMENT["class Expedition<br/>(htdocs/expedition/class/expedition.class.php)"]
    
    subgraph "Origin Tracking"
        ORIGIN["$object->origin"]
        ORIGINID["$object->origin_id"]
    end
```

### Conversion Examples

*   **Proposal to Order**: `Commande` can be created from a `Propal` [htdocs/commande/card.php:151]().
*   **Order to Invoice**: `Facture` can be created from a `Commande` [htdocs/compta/facture/card.php:122]().
*   **Order to Shipment**: `Expedition` is generated from a `Commande` origin [htdocs/expedition/card.php:118]().

**Sources:** [htdocs/compta/facture/card.php:104-122](), [htdocs/commande/card.php:105-143](), [htdocs/expedition/card.php:88-118]()

---

## CRUD Operations and UI Pattern

Dolibarr uses a standardized pattern for object management pages (cards). These pages load the business object and use its properties to render the UI.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    UI_VIEW["'View Object Card'"] --> CODE_CARD["htdocs/{module}/card.php"]
    CODE_CARD --> FETCH["$object->fetch($id)"]
    CODE_CARD --> HOOKS["$hookmanager->initHooks(array('globalcard', ...))"]
    CODE_CARD --> EXTRA["$extrafields->fetch_name_optionals_label()"]
    
    subgraph "Standard CRUD Actions"
        ACT_ADD["action == 'add'"]
        ACT_UPDATE["action == 'update'"]
        ACT_DELETE["action == 'delete'"]
    end
    
    CODE_CARD --> ACT_ADD
    CODE_CARD --> ACT_UPDATE
    CODE_CARD --> ACT_DELETE
```

### Common Card Pattern
1.  **Environment Load**: `main.inc.php` is included to initialize `$db`, `$user`, `$conf`, and `$langs`.
2.  **Object Initialization**: The specific class (e.g., `Facture`) is instantiated [htdocs/compta/facture/card.php:122]().
3.  **Fetch**: Data is loaded from the database via `$object->fetch($id)` [htdocs/compta/facture/card.php:144]().
4.  **Extrafields**: Custom attributes are loaded via the `ExtraFields` class [htdocs/compta/facture/card.php:126]().
5.  **Hooks**: UI extension points are initialized via `$hookmanager->initHooks()` [htdocs/compta/facture/card.php:152]().

**Sources:** [htdocs/compta/facture/card.php:45-152](), [htdocs/commande/card.php:42-151](), [htdocs/fourn/facture/card.php:39-121]()

---

# Page: CommonObject Architecture

# CommonObject Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/actions_extrafields.inc.php](htdocs/core/actions_extrafields.inc.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/class/extrafields.class.php](htdocs/core/class/extrafields.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/core/tpl/admin_extrafields_add.tpl.php](htdocs/core/tpl/admin_extrafields_add.tpl.php)
- [htdocs/core/tpl/admin_extrafields_edit.tpl.php](htdocs/core/tpl/admin_extrafields_edit.tpl.php)
- [htdocs/core/tpl/admin_extrafields_view.tpl.php](htdocs/core/tpl/admin_extrafields_view.tpl.php)
- [htdocs/core/tpl/extrafields_list_array_fields.tpl.php](htdocs/core/tpl/extrafields_list_array_fields.tpl.php)
- [htdocs/core/tpl/extrafields_list_print_fields.tpl.php](htdocs/core/tpl/extrafields_list_print_fields.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_input.tpl.php](htdocs/core/tpl/extrafields_list_search_input.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_param.tpl.php](htdocs/core/tpl/extrafields_list_search_param.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_sql.tpl.php](htdocs/core/tpl/extrafields_list_search_sql.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_title.tpl.php](htdocs/core/tpl/extrafields_list_search_title.tpl.php)
- [htdocs/core/tpl/extrafields_view.tpl.php](htdocs/core/tpl/extrafields_view.tpl.php)
- [htdocs/core/tpl/resource_add.tpl.php](htdocs/core/tpl/resource_add.tpl.php)
- [htdocs/core/tpl/resource_view.tpl.php](htdocs/core/tpl/resource_view.tpl.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/install/mysql/tables/llx_extrafields.sql](htdocs/install/mysql/tables/llx_extrafields.sql)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

This document describes the `CommonObject` class, which serves as the foundational base class for all business entities in Dolibarr (invoices, orders, products, third parties, users, etc.). It provides standardized CRUD operations, metadata-driven UI generation, trigger support, and common properties that all business objects share.

For information about specific business object implementations, see:
- Third Parties: [3.2]() 
- Products and Services: [3.3]()
- Invoices and commercial documents: [4.4]()
- For UI form generation details: [6.1]()
- For the trigger/hook extension system: [8.3]()

---

## Class Overview and Inheritance

`CommonObject` is an abstract PHP class located at [htdocs/core/class/commonobject.class.php:54]() that all business entities must extend. It uses two traits to augment its functionality: `DolDeprecationHandler` for backward compatibility and `CommonTrigger` for event management.

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class CommonObject {
        <<abstract>>
        +DoliDB db
        +int id
        +string element
        +string table_element
        +array fields
        +array array_options
        +create(User user)
        +fetch(int id)
        +update(User user)
        +delete(User user)
        +call_trigger(string trigger_name, User user)
        +fetchObjectLinked()
    }
    
    class DolDeprecationHandler {
        <<trait>>
        +__get(string name)
        +__set(string name, value)
    }
    
    class CommonTrigger {
        <<trait>>
        +string TRIGGER_PREFIX
        +call_trigger(string trigger_name, User user)
    }
    
    class Product {
        +string element = "product"
        +string table_element = "product"
        +string TRIGGER_PREFIX = "PRODUCT"
    }
    
    class Societe {
        +string element = "societe"
        +string table_element = "societe"
        +string TRIGGER_PREFIX = "COMPANY"
    }
    
    class Facture {
        +string element = "facture"
        +string table_element = "facture"
        +string TRIGGER_PREFIX = "BILL"
    }
    
    class Commande {
        +string element = "commande"
        +string table_element = "commande"
        +string TRIGGER_PREFIX = "ORDER"
    }
    
    CommonObject ..|> DolDeprecationHandler : uses
    CommonObject ..|> CommonTrigger : uses
    Product --|> CommonObject : extends
    Societe --|> CommonObject : extends
    Facture --|> CommonInvoice : extends
    CommonInvoice --|> CommonObject : extends
    Commande --|> CommonOrder : extends
    CommonOrder --|> CommonObject : extends
```

**Sources:**
- [htdocs/core/class/commonobject.class.php:54-57]()
- [htdocs/compta/facture/class/facture.class.php:66-78]()
- [htdocs/commande/class/commande.class.php:51-69]()
- [htdocs/comm/propal/class/propal.class.php:55-73]()

---

## Core Properties

Every `CommonObject` defines several mandatory properties that identify it within the system:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `$element` | string | Logical identifier for the object type | `'product'`, `'facture'`, `'propal'` |
| `$table_element` | string | Database table name without prefix | `'product'`, `'facture'`, `'propal'` |
| `$table_rowid` | ?string | Name of the primary key column | `'rowid'` (default) |
| `$fk_element` | string\|int | Field name of parent ID in lines | `'fk_facture'`, `'fk_propal'` |
| `$fields` | array | Metadata array defining all fields | See next section |
| `$ismultientitymanaged` | int\|string\|null | Multi-company support flag | `0`, `1`, `'field@table'` |
| `$TRIGGER_PREFIX` | string | Prefix for trigger event names | `'ORDER'`, `'PROPAL'`, `'BILL'` |

**Sources:**
- [htdocs/core/class/commonobject.class.php:108-142]()
- [htdocs/compta/facture/class/facture.class.php:73-93]()
- [htdocs/commande/class/commande.class.php:58-84]()

---

## The $fields Array: Single Source of Truth

The `$fields` array is the cornerstone of CommonObject's metadata-driven architecture. It serves as a **single source of truth** for database schema definition, validation, and UI rendering.

### Field Metadata Structure

```mermaid
graph TB
    subgraph "Natural Language Space (Metadata Definitions)"
        LABEL["'label': 'TranslationKey'"]
        HELP["'help': 'TooltipText'"]
    end

    subgraph "Code Entity Space ($fields Array)"
        FIELDS["CommonObject::$fields"]
        TYPE["'type': 'varchar(50)', 'integer', 'price', 'date', 'select'"]
        ENABLED["'enabled': 'isModEnabled(..)'"]
        VISIBLE["'visible': 1 (List+Form), -1 (Hidden)"]
        VALIDATE["'validate': 1"]
    end

    subgraph "System Output"
        DB["SQL Generator (createCommon/updateCommon)"]
        UI["Form::editfieldval() / List Pages"]
    end

    LABEL -.-> FIELDS
    HELP -.-> FIELDS
    TYPE --> FIELDS
    ENABLED --> FIELDS
    VISIBLE --> FIELDS
    
    FIELDS --> DB
    FIELDS --> UI
```

### Example Field Definitions

Common types used in the `$fields` array include:
- `varchar(x)`: Standard string.
- `integer:ObjectClass:Path`: Foreign key with autocomplete support.
- `price`: Floating point with currency formatting.
- `sellist:TableName:LabelField`: Dropdown populated from a database table.

**Sources:**
- [htdocs/core/class/commonobject.class.php:156-197]()
- [htdocs/core/class/extrafields.class.php:77-108]()

---

## CRUD Operations and Data Flow

`CommonObject` provides standardized CRUD methods. While many older classes have manual `create()` or `fetch()` methods, modern implementations use `createCommon()`, `fetchCommon()`, and `updateCommon()` which iterate through the `$fields` metadata.

### Data Flow: Fetching an Object

```mermaid
sequenceDiagram
    participant Page as card.php
    participant Object as Facture Object
    participant CO as CommonObject
    participant DB as DoliDB

    Page->>Object: fetch(id)
    Object->>CO: fetchCommon(id)
    CO->>DB: SELECT * FROM llx_facture WHERE rowid = id
    DB-->>CO: Result Set
    CO->>CO: Loop through $fields
    CO->>Object: Assign values to properties
    CO->>CO: fetch_optionals()
    Note right of CO: Loads ExtraFields (llx_facture_extrafields)
    CO-->>Page: Return 1 (Success)
```

### Key CRUD Methods

| Method | File:Line | Purpose |
|--------|-----------|---------|
| `createCommon()` | [htdocs/core/class/commonobject.class.php:1434]() | Generic insertion using `$fields` metadata. |
| `fetchCommon()` | [htdocs/core/class/commonobject.class.php:1982]() | Generic loading of object properties. |
| `updateCommon()` | [htdocs/core/class/commonobject.class.php:2151]() | Generic update of record. |
| `deleteCommon()` | [htdocs/core/class/commonobject.class.php:2568]() | Generic deletion with dependency checks. |
| `call_trigger()` | [htdocs/core/class/commontrigger.class.php:51]() | Executes module triggers for an event. |

**Sources:**
- [htdocs/core/class/commonobject.class.php:1434-2600]()
- [htdocs/core/class/commontrigger.class.php:47-120]()

---

## ExtraFields System

The ExtraFields system allows users and modules to add custom attributes to any business object without modifying the database schema of the main table.

1.  **Storage**: Extra attributes are stored in a shadow table named `[table_element]_extrafields` (e.g., `llx_facture_extrafields`).
2.  **Management**: Handled by the `ExtraFields` class.
3.  **Integration**: `CommonObject` automatically fetches these during `fetch()` and stores them in the `$array_options` property.

**Sources:**
- [htdocs/core/class/extrafields.class.php:42-138]()
- [htdocs/core/class/commonobject.class.php:152]()
- [htdocs/core/actions_extrafields.inc.php:1-100]()

---

## Standard Card/List Page Pattern

Dolibarr uses a consistent pattern for business object management pages:

### Card Page (`card.php`)
Located in entity directories (e.g., [htdocs/compta/facture/card.php]()), these pages handle the View/Edit/Create actions.
- **Initialization**: Loads environment (`main.inc.php`) and instantiates the object.
- **Action Handling**: Processes `GETPOST('action')` (e.g., `add`, `update`, `validate`).
- **Permissions**: Checks `$user->hasRight()`.
- **UI Rendering**: Uses `Form` class methods like `editfieldkey()` and `editfieldval()` to render fields defined in `$fields`.

### List Page (`list.php`)
Handles searching, filtering, and pagination.
- **SQL Construction**: Uses `extrafields->getSearchLists()` to include custom fields in filters.
- **Mass Actions**: Supports bulk updates or deletions via `toselect` arrays.

**Sources:**
- [htdocs/compta/facture/card.php:94-162]()
- [htdocs/commande/card.php:94-165]()
- [htdocs/fourn/facture/card.php:81-151]()
- [htdocs/core/class/html.form.class.php:164-459]()

---

# Page: Third Parties

# Third Parties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/admin/company.php](htdocs/admin/company.php)
- [htdocs/admin/company_socialnetworks.php](htdocs/admin/company_socialnetworks.php)
- [htdocs/admin/openinghours.php](htdocs/admin/openinghours.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/core/actions_builddoc.inc.php](htdocs/core/actions_builddoc.inc.php)
- [htdocs/core/class/html.formcompany.class.php](htdocs/core/class/html.formcompany.class.php)
- [htdocs/core/class/openid.class.php](htdocs/core/class/openid.class.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/modules/bank/doc/pdf_ban.modules.php](htdocs/core/modules/bank/doc/pdf_ban.modules.php)
- [htdocs/core/modules/bank/doc/pdf_sepamandate.modules.php](htdocs/core/modules/bank/doc/pdf_sepamandate.modules.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/core/tpl/contacts.tpl.php](htdocs/core/tpl/contacts.tpl.php)
- [htdocs/install/mysql/migration/17.0.0-18.0.0.sql](htdocs/install/mysql/migration/17.0.0-18.0.0.sql)
- [htdocs/install/mysql/migration/20.0.0-21.0.0.sql](htdocs/install/mysql/migration/20.0.0-21.0.0.sql)
- [htdocs/install/mysql/tables/llx_bank_account.sql](htdocs/install/mysql/tables/llx_bank_account.sql)
- [htdocs/install/mysql/tables/llx_bank_import-bank.sql](htdocs/install/mysql/tables/llx_bank_import-bank.sql)
- [htdocs/install/mysql/tables/llx_c_tva.key.sql](htdocs/install/mysql/tables/llx_c_tva.key.sql)
- [htdocs/install/mysql/tables/llx_c_tva.sql](htdocs/install/mysql/tables/llx_c_tva.sql)
- [htdocs/install/mysql/tables/llx_holiday_config.key.sql](htdocs/install/mysql/tables/llx_holiday_config.key.sql)
- [htdocs/install/mysql/tables/llx_holiday_config.sql](htdocs/install/mysql/tables/llx_holiday_config.sql)
- [htdocs/install/mysql/tables/llx_societe_rib.sql](htdocs/install/mysql/tables/llx_societe_rib.sql)
- [htdocs/install/mysql/tables/llx_user_rib.sql](htdocs/install/mysql/tables/llx_user_rib.sql)
- [htdocs/langs/en_US/stripe.lang](htdocs/langs/en_US/stripe.lang)
- [htdocs/langs/en_US/suppliers.lang](htdocs/langs/en_US/suppliers.lang)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/suppliers.lang](htdocs/langs/fr_FR/suppliers.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/mailmanspip/class/mailmanspip.class.php](htdocs/mailmanspip/class/mailmanspip.class.php)
- [htdocs/paybox/admin/paybox.php](htdocs/paybox/admin/paybox.php)
- [htdocs/paybox/lib/paybox.lib.php](htdocs/paybox/lib/paybox.lib.php)
- [htdocs/paypal/admin/paypal.php](htdocs/paypal/admin/paypal.php)
- [htdocs/paypal/lib/paypal.lib.php](htdocs/paypal/lib/paypal.lib.php)
- [htdocs/public/stripe/ipn.php](htdocs/public/stripe/ipn.php)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/companybankaccount.class.php](htdocs/societe/class/companybankaccount.class.php)
- [htdocs/societe/class/companypaymentmode.class.php](htdocs/societe/class/companypaymentmode.class.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/societe/class/societeaccount.class.php](htdocs/societe/class/societeaccount.class.php)
- [htdocs/societe/paymentmodes.php](htdocs/societe/paymentmodes.php)
- [htdocs/societe/website.php](htdocs/societe/website.php)
- [htdocs/stripe/admin/stripe.php](htdocs/stripe/admin/stripe.php)
- [htdocs/stripe/charge.php](htdocs/stripe/charge.php)
- [htdocs/stripe/class/actions_stripe.class.php](htdocs/stripe/class/actions_stripe.class.php)
- [htdocs/stripe/class/stripe.class.php](htdocs/stripe/class/stripe.class.php)
- [htdocs/stripe/payout.php](htdocs/stripe/payout.php)
- [htdocs/stripe/transaction.php](htdocs/stripe/transaction.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)

</details>



## Purpose and Scope

This page documents the Third Party system in Dolibarr, which is the foundation for managing customers, suppliers, prospects, and other business relationships. Third parties are central entities in Dolibarr that connect to many other modules such as invoices, orders, contracts, and projects. 

For information about managing contacts that belong to third parties, see [Contacts](#3.4). For details on user accounts that can be associated with third parties, see [Users and Members](#3.5).

## Overview

The Third Party system allows you to manage any external entities with which your organization interacts. The system is highly versatile, enabling you to:

- Categorize entities as customers, prospects, suppliers, or combinations. [htdocs/societe/class/societe.class.php:53-55]()
- Store comprehensive contact information and social media details. [htdocs/societe/class/societe.class.php:58-59]()
- Manage business relationships, payment terms, and commercial settings. [htdocs/societe/class/societe.class.php:407-440]()
- Track bank accounts (RIB), Stripe integration, and accounting codes. [htdocs/societe/paymentmodes.php:41-45]()
- Associate with contacts, users, and other Dolibarr entities. [htdocs/societe/class/societe.class.php:95-109]()

Sources: [htdocs/societe/class/societe.class.php:52-110](). [htdocs/societe/card.php:37-65]().

## Core Data Structure

Third parties are primarily managed through the `Societe` class, which serves as the foundation for customer, supplier, and prospect management.

### Entity Mapping: Natural Language to Code
This diagram maps business concepts to the specific PHP classes and database tables used in the Dolibarr Third Party subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["Third Party"]
        B2["Contact / Address"]
        B3["Bank Account / RIB"]
        B4["Payment Mode"]
        B5["Stripe Customer"]
    end

    subgraph "Code Entity Space"
        C1["Societe Class<br/>(llx_societe)"]
        C2["Contact Class<br/>(llx_socpeople)"]
        C3["CompanyBankAccount Class<br/>(llx_societe_rib)"]
        C4["CompanyPaymentMode Class<br/>(llx_societe_paymentmode)"]
        C5["SocieteAccount Class<br/>(llx_societe_account)"]
    end

    B1 --- C1
    B2 --- C2
    B3 --- C3
    B4 --- C4
    B5 --- C5
```
Sources: [htdocs/societe/class/societe.class.php:55-80](), [htdocs/contact/class/contact.class.php:44-63](), [htdocs/societe/class/companybankaccount.class.php:1-50](), [htdocs/societe/class/societeaccount.class.php:1-30]().

### Key Properties

The `Societe` class contains numerous properties to store third party information. The class extends `CommonObject` and uses three traits:
- `CommonIncoterm` - for managing international commercial terms. [htdocs/societe/class/societe.class.php:57]()
- `CommonSocialNetworks` - for social media links. [htdocs/societe/class/societe.class.php:58]()
- `CommonPeople` - for managing people-related properties (civility, gender, birth date). [htdocs/societe/class/societe.class.php:59]()

| Property Type | Key Properties | Description |
|---------------|----------------|-------------|
| Identity | `nom`, `name_alias`, `ref_ext`, `entity` | Core identifying information. [htdocs/societe/class/societe.class.php:184-200]() |
| Classification | `client`, `fournisseur` | Type flags (0=None, 1=Customer, 2=Prospect, 3=Both). [htdocs/societe/class/societe.class.php:204-207]() |
| Financial | `tva_intra`, `tva_assuj`, `capital`, `outstanding_limit` | Tax and credit limit data. [htdocs/societe/class/societe.class.php:441-470]() |
| Professional IDs | `idprof1` through `idprof6` | Country-specific IDs (SIRET, VAT, etc.). [htdocs/societe/class/societe.class.php:407-434]() |
| Accounting | `code_compta`, `code_compta_fournisseur` | General ledger codes. [htdocs/societe/class/societe.class.php:215-218]() |

Sources: [htdocs/societe/class/societe.class.php:184-487]().

## Relationships and Data Flow

### Third Party to Related Entities
The `Societe` object acts as a hub for commercial data.

```mermaid
graph LR
    subgraph "Core Hub"
        S["Societe Object<br/>(societe.class.php)"]
    end

    subgraph "Financials"
        RIB["CompanyBankAccount<br/>(llx_societe_rib)"]
        PM["CompanyPaymentMode<br/>(llx_societe_paymentmode)"]
        STR["Stripe Customer<br/>(cus_...)"]
    end

    subgraph "People"
        CON["Contact Object<br/>(socpeople table)"]
        USR["User Object<br/>(fk_soc link)"]
        MBR["Adherent Object<br/>(adherent table)"]
    end

    S --> RIB
    S --> PM
    S --> STR
    S --> CON
    S --> USR
    S --> MBR
```
Sources: [htdocs/societe/class/societe.class.php:95-131](), [htdocs/societe/paymentmodes.php:41-45](), [htdocs/user/class/user.class.php:239]().

### Stripe Integration and Payment Modes
Dolibarr integrates with Stripe to manage remote customer profiles and automated payments.

- **Stripe Customer**: Managed via `Stripe::getStripeCustomerAccount()`. [htdocs/stripe/class/stripe.class.php:147-159]()
- **Webhook Processing**: Handled by `htdocs/public/stripe/ipn.php` to sync payment events back to Dolibarr. [htdocs/public/stripe/ipn.php:134-150]()
- **Bank Accounts (RIB)**: Stored in `llx_societe_rib` via the `CompanyBankAccount` class. [htdocs/societe/class/companybankaccount.class.php:1-50]()

Sources: [htdocs/societe/paymentmodes.php:99-121](), [htdocs/stripe/class/stripe.class.php:172-210]().

## Key Functions and Methods

### Lifecycle Management
- `Societe::create()`: Inserts a new third party record and triggers `COMPANY_CREATE`. [htdocs/societe/class/societe.class.php:980-1087]()
- `Societe::update()`: Updates existing records and triggers `COMPANY_MODIFY`. [htdocs/societe/class/societe.class.php:1591-1724]()
- `Societe::delete()`: Removes the record and associated data (cascade). [htdocs/societe/class/societe.class.php:1865-1896]()

### Specialized Logic
- `Societe::mergeCompany(id_to_merge)`: Merges two companies, transferring all linked elements (invoices, orders, etc.) to the destination. [htdocs/societe/class/societe.class.php:2460-2500]()
- `societe_prepare_head()`: Generates the tabbed navigation for the third party card. [htdocs/core/lib/company.lib.php:43-538]()

Sources: [htdocs/societe/class/societe.class.php:55-2500](), [htdocs/core/lib/company.lib.php:43-538]().

## UI and Navigation

The third party interface is centered around `htdocs/societe/card.php`. It dynamically loads tabs based on the third party's role (Customer/Supplier) and enabled modules.

| Tab | Script | Purpose |
|-----|--------|---------|
| Card | `societe/card.php` | Main identity and contact info. [htdocs/societe/card.php:37-40]() |
| Customer | `comm/card.php` | Commercial follow-up and outstanding limits. [htdocs/core/lib/company.lib.php:180-190]() |
| Supplier | `fourn/card.php` | Supplier-specific settings. [htdocs/core/lib/company.lib.php:230-240]() |
| Payment Modes | `societe/paymentmodes.php` | Bank accounts and Stripe links. [htdocs/societe/paymentmodes.php:30-33]() |

Sources: [htdocs/societe/card.php:1-161](), [htdocs/core/lib/company.lib.php:43-538]().

## Technical Implementation Details

### Database Schema (llx_societe)
The schema is driven by the `$fields` array in `societe.class.php`. This array defines database types, UI visibility, and validation rules.

| Field | Type | Description |
|-------|------|-------------|
| `rowid` | `integer` | Primary key. [htdocs/societe/class/societe.class.php:184]() |
| `nom` | `varchar(128)` | Name of company. [htdocs/societe/class/societe.class.php:187]() |
| `client` | `tinyint` | 0=None, 1=Customer, 2=Prospect, 3=Both. [htdocs/societe/class/societe.class.php:204]() |
| `fournisseur` | `tinyint` | 0=No, 1=Yes. [htdocs/societe/class/societe.class.php:207]() |
| `code_client` | `varchar(24)` | Unique customer reference. [htdocs/societe/class/societe.class.php:211]() |

Sources: [htdocs/societe/class/societe.class.php:184-269]().

### Cascade Deletion
Dolibarr manages data integrity via the `$childtablesoncascade` array. When a `Societe` is deleted, related records in tables like `llx_societe_rib`, `llx_societe_account`, and `llx_socpeople` are cleaned up. [htdocs/societe/class/societe.class.php:115-131]()

Sources: [htdocs/societe/class/societe.class.php:115-131]().

---

# Page: Products and Services

# Products and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/resources/iso-normes/qr-bar-codes/barcode_EAN13.txt](dev/resources/iso-normes/qr-bar-codes/barcode_EAN13.txt)
- [htdocs/admin/barcode.php](htdocs/admin/barcode.php)
- [htdocs/barcode/codeinit.php](htdocs/barcode/codeinit.php)
- [htdocs/barcode/printsheet.php](htdocs/barcode/printsheet.php)
- [htdocs/comm/propal/class/propaleligne.class.php](htdocs/comm/propal/class/propaleligne.class.php)
- [htdocs/commande/class/orderline.class.php](htdocs/commande/class/orderline.class.php)
- [htdocs/compta/facture/class/factureligne.class.php](htdocs/compta/facture/class/factureligne.class.php)
- [htdocs/core/class/html.formbarcode.class.php](htdocs/core/class/html.formbarcode.class.php)
- [htdocs/core/lib/barcode.lib.php](htdocs/core/lib/barcode.lib.php)
- [htdocs/core/modules/barcode/doc/phpbarcode.modules.php](htdocs/core/modules/barcode/doc/phpbarcode.modules.php)
- [htdocs/core/modules/barcode/doc/tcpdfbarcode.modules.php](htdocs/core/modules/barcode/doc/tcpdfbarcode.modules.php)
- [htdocs/core/modules/barcode/mod_barcode_product_standard.php](htdocs/core/modules/barcode/mod_barcode_product_standard.php)
- [htdocs/core/modules/barcode/mod_barcode_thirdparty_standard.php](htdocs/core/modules/barcode/mod_barcode_thirdparty_standard.php)
- [htdocs/core/modules/barcode/modules_barcode.class.php](htdocs/core/modules/barcode/modules_barcode.class.php)
- [htdocs/core/modules/payment/mod_payment_ant.php](htdocs/core/modules/payment/mod_payment_ant.php)
- [htdocs/core/modules/payment/mod_payment_cicada.php](htdocs/core/modules/payment/mod_payment_cicada.php)
- [htdocs/core/modules/product/mod_codeproduct_elephant.php](htdocs/core/modules/product/mod_codeproduct_elephant.php)
- [htdocs/core/modules/product/mod_codeproduct_leopard.php](htdocs/core/modules/product/mod_codeproduct_leopard.php)
- [htdocs/core/modules/product/modules_product.class.php](htdocs/core/modules/product/modules_product.class.php)
- [htdocs/core/modules/societe/mod_codeclient_elephant.php](htdocs/core/modules/societe/mod_codeclient_elephant.php)
- [htdocs/core/modules/societe/mod_codeclient_leopard.php](htdocs/core/modules/societe/mod_codeclient_leopard.php)
- [htdocs/core/modules/societe/mod_codeclient_monkey.php](htdocs/core/modules/societe/mod_codeclient_monkey.php)
- [htdocs/core/modules/societe/mod_codecompta_aquarium.php](htdocs/core/modules/societe/mod_codecompta_aquarium.php)
- [htdocs/core/modules/societe/mod_codecompta_digitaria.php](htdocs/core/modules/societe/mod_codecompta_digitaria.php)
- [htdocs/core/modules/societe/mod_codecompta_panicum.php](htdocs/core/modules/societe/mod_codecompta_panicum.php)
- [htdocs/core/modules/societe/modules_societe.class.php](htdocs/core/modules/societe/modules_societe.class.php)
- [htdocs/fourn/class/fournisseur.product.class.php](htdocs/fourn/class/fournisseur.product.class.php)
- [htdocs/langs/en_US/products.lang](htdocs/langs/en_US/products.lang)
- [htdocs/langs/fr_FR/products.lang](htdocs/langs/fr_FR/products.lang)
- [htdocs/product/admin/product.php](htdocs/product/admin/product.php)
- [htdocs/product/card.php](htdocs/product/card.php)
- [htdocs/product/class/product.class.php](htdocs/product/class/product.class.php)
- [htdocs/product/class/productbatch.class.php](htdocs/product/class/productbatch.class.php)
- [htdocs/product/class/productcustomerprice.class.php](htdocs/product/class/productcustomerprice.class.php)
- [htdocs/product/class/propalmergepdfproduct.class.php](htdocs/product/class/propalmergepdfproduct.class.php)
- [htdocs/product/dynamic_price/class/price_expression.class.php](htdocs/product/dynamic_price/class/price_expression.class.php)
- [htdocs/product/dynamic_price/class/price_global_variable.class.php](htdocs/product/dynamic_price/class/price_global_variable.class.php)
- [htdocs/product/dynamic_price/class/price_global_variable_updater.class.php](htdocs/product/dynamic_price/class/price_global_variable_updater.class.php)
- [htdocs/product/price.php](htdocs/product/price.php)
- [htdocs/product/price_suppliers.php](htdocs/product/price_suppliers.php)
- [htdocs/product/stock/class/productstockentrepot.class.php](htdocs/product/stock/class/productstockentrepot.class.php)
- [htdocs/societe/price.php](htdocs/societe/price.php)
- [htdocs/variants/admin/admin.php](htdocs/variants/admin/admin.php)
- [htdocs/variants/ajax/getCombinations.php](htdocs/variants/ajax/getCombinations.php)
- [htdocs/variants/ajax/get_attribute_values.php](htdocs/variants/ajax/get_attribute_values.php)
- [htdocs/variants/ajax/orderAttribute.php](htdocs/variants/ajax/orderAttribute.php)
- [htdocs/variants/card.php](htdocs/variants/card.php)
- [htdocs/variants/class/ProductAttribute.class.php](htdocs/variants/class/ProductAttribute.class.php)
- [htdocs/variants/class/ProductAttributeValue.class.php](htdocs/variants/class/ProductAttributeValue.class.php)
- [htdocs/variants/class/ProductCombination.class.php](htdocs/variants/class/ProductCombination.class.php)
- [htdocs/variants/class/ProductCombination2ValuePair.class.php](htdocs/variants/class/ProductCombination2ValuePair.class.php)
- [htdocs/variants/combinations.php](htdocs/variants/combinations.php)
- [htdocs/variants/list.php](htdocs/variants/list.php)
- [htdocs/variants/tpl/productattributevalueline_create.tpl.php](htdocs/variants/tpl/productattributevalueline_create.tpl.php)
- [htdocs/variants/tpl/productattributevalueline_title.tpl.php](htdocs/variants/tpl/productattributevalueline_title.tpl.php)
- [htdocs/variants/tpl/productattributevalueline_view.tpl.php](htdocs/variants/tpl/productattributevalueline_view.tpl.php)

</details>



This page provides a comprehensive technical overview of the Products and Services management system in Dolibarr. It describes the core data structures, functionalities, and relationships with other modules. For information about inventory management, see [Stock and Warehouse Management](#10.1).

## 1. Overview

The Products and Services module serves as a central repository for items that can be sold, purchased, or used in other operations throughout Dolibarr. The system handles both physical products and intangible services with a unified approach but different behaviors.

The module supports:
- Product and service creation and management
- Multiple price levels and price calculation methods
- Supplier/vendor price tracking
- Product composition (kits/assemblies) and Variants
- Batch/Lot tracking and serial numbers
- Barcode integration and dynamic pricing expressions
- Integration with accounting, inventory, sales, and manufacturing (BOM/MRP)

Sources:
- [htdocs/product/class/product.class.php:38-46]()
- [htdocs/product/card.php:41-59]()

## 2. Core Data Model

### 2.1 Product Class Structure

The product management system is centered around the `Product` class located at [htdocs/product/class/product.class.php:51](), which extends `CommonObject` to inherit standard CRUD operations and the `$fields` metadata array.

**Class Hierarchy and Dependencies**

```mermaid
classDiagram
    CommonObject <|-- Product
    Product o-- ProductBatch
    Product o-- ProductLot
    Product o-- Entrepot
    Product <|-- ProductFournisseur
    
    class CommonObject {
        +int id
        +string element
        +string table_element
        +array fields
        +DoliDB db
        +fetch()
        +create()
        +update()
        +delete()
        +call_trigger()
    }
    
    class Product {
        +string TRIGGER_PREFIX = "PRODUCT"
        +string element = "product"
        +string table_element = "product"
        +int type
        +float price
        +float price_ttc
        +array multiprices
        +float stock_reel
        +int status
        +int status_buy
        +int status_batch
        +int finished
        +array sousprods
        +const TYPE_PRODUCT = 0
        +const TYPE_SERVICE = 1
        +create()
        +update()
        +updatePrice()
        +get_buyprice()
        +add_sousproduit()
        +load_stock()
    }
    
    class ProductFournisseur {
        +int product_fourn_price_id
        +string ref_supplier
        +float fourn_qty
        +float fourn_pu
        +update_buyprice()
        +find_min_price()
    }
    
    class ProductBatch {
        +string batch
        +int fk_product
        +datetime eatby
        +datetime sellby
    }
    
    class ProductLot {
        +string batch
        +int fk_product
        +datetime eatby
        +datetime sellby
    }
```

Sources:
- [htdocs/product/class/product.class.php:51-103]()
- [htdocs/fourn/class/fournisseur.product.class.php:41-152]()
- [htdocs/product/class/productbatch.class.php:1-40]()
- [htdocs/product/stock/class/productlot.class.php:1-40]()

### 2.2 Key Attributes

Products and services share the same data structure but are distinguished by the `type` attribute. The `$fields` array (inherited or defined in subclasses like `ProductCustomerPrice` [htdocs/product/class/productcustomerprice.class.php:37-52]()) defines database schema and UI metadata.

**Core Product Properties**

| Attribute | Description | Type | Notes |
|-----------|-------------|------|-------|
| `id` / `rowid` | Unique identifier | int | Primary key |
| `ref` | Reference code | varchar(128) | Indexed, searchable [htdocs/product/class/product.class.php:121]() |
| `label` | Product name | varchar(255) | Required [htdocs/product/class/product.class.php:135]() |
| `type` | 0=Product, 1=Service | int | `TYPE_PRODUCT` or `TYPE_SERVICE` [htdocs/product/class/product.class.php:156]() |
| `price` | Base price excl. tax | float | Calculated from `price_ttc` if base is TTC [htdocs/product/class/product.class.php:163]() |
| `price_ttc` | Base price incl. tax | float | Calculated from `price` if base is HT [htdocs/product/class/product.class.php:175]() |
| `price_min` | Minimum selling price | float | [htdocs/product/class/product.class.php:187]() |
| `status` | For sale (1) or not (0) | int | Controls selling visibility |
| `status_buy` | For purchase (1) or not (0) | int | Controls procurement visibility |
| `status_batch` | Lot/batch tracking | int | 0=No, 1=Yes, 2=Unique serials |
| `barcode` | Barcode value | string | Managed by `FormBarcode` [htdocs/product/admin/product.php:49]() |

Sources:
- [htdocs/product/class/product.class.php:120-205]()
- [htdocs/product/class/productcustomerprice.class.php:37-52]()

## 3. Pricing System

Dolibarr supports a multi-tiered pricing architecture configured in the Product module setup [htdocs/product/admin/product.php:68-85]().

### 3.1 Pricing Modes
The system allows selecting one of several pricing rules:
*   **Unique Price**: One price per product.
*   **Multi-prices**: Different price levels (segments) per product (e.g., Retail, Wholesale) [htdocs/product/admin/product.php:70]().
*   **Price by Customer**: Specific prices defined for a specific third party [htdocs/product/class/productcustomerprice.class.php:32]().
*   **Price by Quantity**: Volume-based discounts (experimental) [htdocs/product/admin/product.php:76]().

### 3.2 Multi-Price Implementation
When `PRODUIT_MULTIPRICES` is enabled, the `Product` class populates arrays for each level:
*   `multiprices[]`: HT prices per level [htdocs/product/class/product.class.php:210]().
*   `multiprices_ttc[]`: TTC prices per level [htdocs/product/class/product.class.php:214]().
*   `multiprices_tva_tx[]`: Specific VAT rates per level [htdocs/product/class/product.class.php:234]().

### 3.3 Dynamic Pricing Expressions
Dolibarr supports dynamic price calculation using mathematical expressions. This involves the `PriceExpression` and `PriceParser` classes.
*   **Expression Storage**: `PriceExpression` class manages the formulas [htdocs/product/price.php:44-45]().
*   **Parsing**: The `PriceParser` evaluates expressions at runtime to determine the final price based on variables [htdocs/product/price.php:45]().

Sources:
- [htdocs/product/admin/product.php:68-85]()
- [htdocs/product/class/product.class.php:210-239]()
- [htdocs/product/price.php:44-62]()

## 4. Product Variants

The Variants module allows creating variations of a "Parent" product based on attributes (e.g., Color, Size).

**Variant Architecture**

```mermaid
graph TD
    Parent["Product (Parent)"] -->|"has"| Combination["ProductCombination"]
    Combination -->|"points to"| Child["Product (Variant)"]
    Combination -->|"linked to"| AttrValue["ProductAttributeValue"]
    AttrValue -->|"belongs to"| Attribute["ProductAttribute"]
    
    subgraph "Logic Entities"
        Attribute["ProductAttribute (e.g. Color)"]
        AttrValue["ProductAttributeValue (e.g. Blue)"]
        Combination["ProductCombination (Price/Weight Impact)"]
    end
```

*   **ProductAttribute**: Defines the axis of variation (e.g., "Color") [htdocs/variants/class/ProductAttribute.class.php:36]().
*   **ProductAttributeValue**: Defines specific values (e.g., "Red", "Blue") [htdocs/variants/class/ProductAttributeValue.class.php:1]().
*   **ProductCombination**: Represents the link between a parent product and a child variant, including price and weight impacts [htdocs/variants/class/ProductCombination.class.php:42]().
*   **Impacts**: Variants can have a `variation_price` (float or percentage) and `variation_weight` [htdocs/variants/class/ProductCombination.class.php:72-85]().

Sources:
- [htdocs/variants/class/ProductAttribute.class.php:36-108]()
- [htdocs/variants/class/ProductCombination.class.php:42-103]()
- [htdocs/variants/combinations.php:24-31]()

## 5. Stock and Batch Management

### 5.1 Warehouse and Stock Levels
Stock is tracked per product and warehouse (`Entrepot`).
*   **Real Stock**: `stock_reel` is the physical quantity [htdocs/product/class/product.class.php:51]().
*   **Theoretical Stock**: Includes pending orders and shipments.
*   **Load Method**: `load_stock()` aggregates quantities across all warehouses [htdocs/product/class/product.class.php:42]().

### 5.2 Batch/Lot Tracking
If `status_batch` is enabled, Dolibarr tracks items using `ProductLot` [htdocs/product/stock/class/productlot.class.php:45]().
*   **Expiration**: Supports "Sell-by" and "Eat-by" dates via `Product::SELL_OR_EAT_BY_MANDATORY_ID_*` constants [htdocs/product/class/product.class.php:56-59]().
*   **Traceability**: Every stock movement (`MouvementStock`) is linked to a lot if tracking is active.

Sources:
- [htdocs/product/class/product.class.php:42-59]()
- [htdocs/product/stock/class/entrepot.class.php:46]()
- [htdocs/product/stock/class/productlot.class.php:45]()

## 6. Manufacturing and Kits (BOM)

### 6.1 Kits (Virtual Products)
Kits are defined using the `sousprods` array in the `Product` class. They allow a parent product to "contain" other products.
*   **Stock Impact**: When a kit is sold, Dolibarr can decrement the stock of the kit itself or its components, depending on configuration.

### 6.2 Bill of Materials (BOM)
The BOM module (enabled via `isModEnabled("bom")`) manages complex manufacturing recipes.
*   **Relationships**: The `Product` class tracks its relationship to BOMs via the `$childtables` property [htdocs/product/class/product.class.php:94-95]().
*   **BOM Lines**: Components required for production are defined in `BOMLine` [htdocs/product/class/product.class.php:95]().

Sources:
- [htdocs/product/class/product.class.php:85-96]()
- [htdocs/product/card.php:82-85]()

## 7. Technical Implementation Flow

### 7.1 Product Card Lifecycle
The page `product/card.php` handles the lifecycle of a product record.

```mermaid
sequenceDiagram
    participant User
    participant Card as product/card.php
    participant Prod as Product.class
    participant DB as llx_product
    
    User->>Card: GET id=123
    Card->>Prod: fetch(123)
    Prod->>DB: SELECT * FROM llx_product
    DB-->>Prod: Data
    Prod-->>Card: Object
    Card->>User: Display Product Card
    
    User->>Card: POST action=update
    Card->>Prod: update(user)
    Prod->>DB: UPDATE llx_product SET ...
    Prod->>Prod: call_trigger('PRODUCT_MODIFY')
    DB-->>Card: Success
    Card->>User: Refresh Page
```

### 7.2 Barcode Integration
Barcode management is integrated via `FormBarcode` and specific modules.
*   **Setup**: Configured in `admin/barcode.php` [htdocs/admin/barcode.php:1]().
*   **Generation**: Modules like `mod_barcode_product_standard.php` handle the logic for generating values.
*   **Printing**: `barcode/printsheet.php` handles generating PDF labels with barcodes for products [htdocs/barcode/printsheet.php:24-27]().

Sources:
- [htdocs/product/card.php:112-167]()
- [htdocs/barcode/printsheet.php:24-88]()
- [htdocs/product/admin/product.php:49]()

## 8. Summary of Database Tables

| Table | Entity / Class | Purpose |
|-------|----------------|---------|
| `llx_product` | `Product` | Main product and service registry |
| `llx_product_price` | `Product` | History of selling prices |
| `llx_product_fournisseur_price` | `ProductFournisseur` | Vendor-specific purchase prices |
| `llx_product_customer_price` | `ProductCustomerPrice` | Specific prices for third parties |
| `llx_product_attribute` | `ProductAttribute` | Variant attributes (e.g. Color) |
| `llx_product_attribute_value` | `ProductAttributeValue` | Variant attribute values (e.g. Blue) |
| `llx_product_attribute_combination`| `ProductCombination` | Links variants to parent products |
| `llx_product_lot` | `ProductLot` | Batch/Lot and Serial number tracking |

Sources:
- [htdocs/product/class/product.class.php:75]()
- [htdocs/product/class/productcustomerprice.class.php:62]()
- [htdocs/variants/class/ProductAttribute.class.php:57]()
- [htdocs/variants/class/ProductCombination.class.php:138]()

---

# Page: Contacts

# Contacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/contact/agenda.php](htdocs/contact/agenda.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/contact/consumption.php](htdocs/contact/consumption.php)
- [htdocs/contact/document.php](htdocs/contact/document.php)
- [htdocs/contact/info.php](htdocs/contact/info.php)
- [htdocs/contact/note.php](htdocs/contact/note.php)
- [htdocs/contact/perso.php](htdocs/contact/perso.php)
- [htdocs/contact/project.php](htdocs/contact/project.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/lib/contact.lib.php](htdocs/core/lib/contact.lib.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/product/agenda.php](htdocs/product/agenda.php)
- [htdocs/product/composition/card.php](htdocs/product/composition/card.php)
- [htdocs/product/document.php](htdocs/product/document.php)
- [htdocs/product/messaging.php](htdocs/product/messaging.php)
- [htdocs/product/note.php](htdocs/product/note.php)
- [htdocs/product/traduction.php](htdocs/product/traduction.php)
- [htdocs/projet/agenda.php](htdocs/projet/agenda.php)
- [htdocs/projet/document.php](htdocs/projet/document.php)
- [htdocs/projet/messaging.php](htdocs/projet/messaging.php)
- [htdocs/projet/note.php](htdocs/projet/note.php)
- [htdocs/societe/agenda.php](htdocs/societe/agenda.php)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/societe/consumption.php](htdocs/societe/consumption.php)
- [htdocs/societe/document.php](htdocs/societe/document.php)
- [htdocs/societe/messaging.php](htdocs/societe/messaging.php)
- [htdocs/societe/note.php](htdocs/societe/note.php)
- [htdocs/societe/notify/card.php](htdocs/societe/notify/card.php)
- [htdocs/societe/project.php](htdocs/societe/project.php)
- [htdocs/societe/societecontact.php](htdocs/societe/societecontact.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)

</details>



## Purpose and Scope

This document describes the **Contact** subsystem in Dolibarr, which manages persons (individuals) associated with third parties (companies). Contacts represent physical persons who work for or are related to customers, suppliers, prospects, or other third-party organizations.

For information about third parties (companies), see [Third Parties](3.2). For information about users (system login accounts), see [Users and Members](3.5).

---

## Contact Class Architecture

The `Contact` class (defined in `htdocs/contact/class/contact.class.php`) extends `CommonObject` and utilizes traits to provide standard functionality for person-related data and social network integration.

### Class Inheritance and Traits

```mermaid
classDiagram
    class CommonObject {
        +int id
        +DoliDB db
        +User user
        +create()
        +fetch()
        +update()
        +delete()
    }
    
    class CommonSocialNetworks {
        <<trait>>
        +array socialnetworks
        +getSocialNetworkUrl()
    }
    
    class CommonPeople {
        <<trait>>
        +string civility_id
        +string civility_code
        +string firstname
        +string lastname
        +string gender
        +int birth
        +getFullName()
        +getPhoto()
    }
    
    class Contact {
        +string element = "contact"
        +string table_element = "socpeople"
        +string TRIGGER_PREFIX = "CONTACT"
        +int socid
        +string lastname
        +string firstname
        +string address
        +string zip
        +string town
        +string phone
        +string email
        +int no_email
        +int statut
        +create()
        +fetch()
        +update()
        +delete()
        +fetch_contact()
        +getLibStatut()
        +getNomUrl()
    }
    
    CommonObject <|-- Contact
    Contact ..|> CommonSocialNetworks : uses
    Contact ..|> CommonPeople : uses
```

**Sources:**
- [htdocs/contact/class/contact.class.php:44-59]() (Class definition and trait usage)
- [htdocs/contact/class/contact.class.php:53-68]() (Class properties)

---

## Data Model and Database Mapping

Contacts are stored in the `llx_socpeople` table. The `Contact` class maps these database fields to object properties via the `$fields` array metadata.

### System Name to Code Entity Mapping

| Database Field | Class Property | Type | Description |
| :--- | :--- | :--- | :--- |
| `rowid` | `id` | `integer` | Primary Key |
| `fk_soc` | `socid` | `integer` | Foreign Key to `llx_societe` |
| `lastname` | `lastname` | `varchar(50)` | Contact Last Name |
| `firstname` | `firstname` | `varchar(50)` | Contact First Name |
| `email` | `email` | `mail` | Email address |
| `priv` | `priv` | `integer` | 1 if private contact (no company link) |
| `statut` | `statut` | `integer` | Status (0=Inactive, 1=Active) |

**Sources:**
- [htdocs/contact/class/contact.class.php:63-103]() (Table name and field mapping)

---

## Relationship with Third Parties and Users

The Contact entity serves as a bridge between the corporate entity (`Societe`) and the system identity (`User`).

### Entity Relationship Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        TP["Third Party (Company)"]
        CON["Contact (Person)"]
        SYS["System User (Login)"]
    end

    subgraph "Code Entity Space"
        SOCIETE["Societe Class<br/>(htdocs/societe/class/societe.class.php)"]
        CONTACT["Contact Class<br/>(htdocs/contact/class/contact.class.php)"]
        USER["User Class<br/>(htdocs/user/class/user.class.php)"]
        
        SOCIETE -- "1:N (fk_soc)" --> CONTACT
        CONTACT -- "create_from_contact()" --> USER
        USER -- "contact_id" --> CONTACT
    end

    TP --- SOCIETE
    CON --- CONTACT
    SYS --- USER
```

### Contact-to-User Conversion
A key technical feature is the ability to generate a system `User` from an existing `Contact`. This is handled by `User::create_from_contact()`.
- The `User` object maintains a link back via `User->contact_id`.
- The `Societe` object tracks related contacts via the `childtablesoncascade` array, specifically targeting `fk_soc` in `socpeople`.

**Sources:**
- [htdocs/user/class/user.class.php:244-244]() (`contact_id` property)
- [htdocs/societe/class/societe.class.php:120-120]() (Cascade link to contacts)
- [htdocs/contact/card.php:170-171]() (Call to `create_from_contact`)

---

## Key Functions and Implementation

### CRUD Operations

The `Contact` class implements standard CRUD methods inherited and overridden from `CommonObject`.

1.  **`create(User $user)`**: Inserts the record into `llx_socpeople`. It triggers `CONTACT_CREATE`.
2.  **`fetch($id, $user, $ref_ext)`**: Retrieves data. If `id` is provided, it fetches by primary key. It also supports fetching by external reference.
3.  **`update($id, User $user)`**: Updates the contact details. It calls the `CONTACT_MODIFY` trigger.
4.  **`delete($id, User $user)`**: Removes the contact. It checks for dependencies in business documents (linked via `llx_element_contact`) before allowing deletion.

### Role Management
Contacts are linked to business elements (Invoices, Orders, etc.) through roles. This is managed via the `llx_element_contact` table, where `fk_c_type_contact` defines the role (e.g., Billing, Shipping).

**Sources:**
- [htdocs/contact/class/contact.class.php:53-53]() (`TRIGGER_PREFIX`)
- [htdocs/contact/card.php:109-110]() (Trigger and permission context)

---

## Contact Interface and Views

### Card View (`htdocs/contact/card.php`)
The card page manages the lifecycle of a single contact. It handles:
- **Initialization**: Loads the environment and initializes the `Contact` object.
- **Action Handling**: Processes `add`, `update`, `delete`, and `confirm_create_user`.
- **Security**: Uses `restrictedArea()` to ensure the user has permissions for the specific contact or its parent third party.

### List View (`htdocs/contact/list.php`)
The list view provides a searchable interface for all contacts.
- **Filtering**: Supports searching by name, email, town, and associated third party.
- **Mass Actions**: Allows for bulk deletion or status updates.
- **ExtraFields**: Dynamically includes custom fields in the list columns.

**Sources:**
- [htdocs/contact/card.php:77-81]() (Object and ExtraFields initialization)
- [htdocs/contact/card.php:124-124]() (Security check with `restrictedArea`)

---

## Social Networks and Metadata

The Contact subsystem integrates social media profiles through the `CommonSocialNetworks` trait. Profiles are stored as a structured array/JSON within the `socpeople` table.

**Key Social Network Fields:**
- Facebook, Twitter, LinkedIn, Skype, etc.
- Managed via `getArrayOfSocialNetworks()` helper.

**Sources:**
- [htdocs/contact/class/contact.class.php:46-46]() (Trait inclusion)
- [htdocs/contact/card.php:83-83]() (Loading social networks)

---

# Page: Users and Members

# Users and Members

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/agenda.php](htdocs/adherents/agenda.php)
- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/document.php](htdocs/adherents/document.php)
- [htdocs/adherents/ldap.php](htdocs/adherents/ldap.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/note.php](htdocs/adherents/note.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_ldap.php](htdocs/adherents/type_ldap.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/admin/ihm.php](htdocs/admin/ihm.php)
- [htdocs/admin/menus.php](htdocs/admin/menus.php)
- [htdocs/admin/menus/edit.php](htdocs/admin/menus/edit.php)
- [htdocs/admin/menus/index.php](htdocs/admin/menus/index.php)
- [htdocs/admin/sms.php](htdocs/admin/sms.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/contact/ldap.php](htdocs/contact/ldap.php)
- [htdocs/core/class/html.formadmin.class.php](htdocs/core/class/html.formadmin.class.php)
- [htdocs/core/class/menu.class.php](htdocs/core/class/menu.class.php)
- [htdocs/core/class/menubase.class.php](htdocs/core/class/menubase.class.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/lib/treeview.lib.php](htdocs/core/lib/treeview.lib.php)
- [htdocs/core/lib/usergroups.lib.php](htdocs/core/lib/usergroups.lib.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/install/mysql/tables/llx_menu.sql](htdocs/install/mysql/tables/llx_menu.sql)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/user/agenda_extsites.php](htdocs/user/agenda_extsites.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/bank.php](htdocs/user/bank.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/class/usergroup.class.php](htdocs/user/class/usergroup.class.php)
- [htdocs/user/clicktodial.php](htdocs/user/clicktodial.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)
- [htdocs/user/document.php](htdocs/user/document.php)
- [htdocs/user/group/card.php](htdocs/user/group/card.php)
- [htdocs/user/group/ldap.php](htdocs/user/group/ldap.php)
- [htdocs/user/group/list.php](htdocs/user/group/list.php)
- [htdocs/user/group/perms.php](htdocs/user/group/perms.php)
- [htdocs/user/hierarchy.php](htdocs/user/hierarchy.php)
- [htdocs/user/home.php](htdocs/user/home.php)
- [htdocs/user/ldap.php](htdocs/user/ldap.php)
- [htdocs/user/list.php](htdocs/user/list.php)
- [htdocs/user/note.php](htdocs/user/note.php)
- [htdocs/user/notify/card.php](htdocs/user/notify/card.php)
- [htdocs/user/param_ihm.php](htdocs/user/param_ihm.php)
- [htdocs/user/perms.php](htdocs/user/perms.php)

</details>



This document covers the dual user/member system in Dolibarr, which manages both **application users** (for authentication and access control) and **foundation members** (for membership organizations). Users are managed via the `User` class for login and permissions, while members are managed via the `Adherent` class for membership tracking and subscriptions.

---

## User System

The User system handles authentication, authorization, and access control. It manages user accounts, login credentials, permissions, and organizational hierarchy.

### User Class Architecture

The `User` class extends `CommonObject` and uses the `CommonPeople` trait for shared person-related functionality.

```mermaid
graph TB
    subgraph "User Class Structure"
        User["User<br/>(user.class.php)"]
        CommonObject["CommonObject<br/>(commonobject.class.php)"]
        CommonPeople["CommonPeople trait<br/>(commonpeople.class.php)"]
        
        User --> |"extends"| CommonObject
        User --> |"uses"| CommonPeople
    end
    
    subgraph "Core Properties"
        Props["id (rowid)<br/>login<br/>pass_crypted<br/>admin<br/>status (statut)<br/>entity<br/>socid<br/>fk_member<br/>email<br/>api_key"]
    end
    
    subgraph "Permission Objects"
        Rights["rights stdClass<br/>$user->rights->module->perm"]
        Conf["conf stdClass<br/>$user->conf->PARAM"]
    end
    
    subgraph "Key Methods"
        Methods["fetch()<br/>loadRights()<br/>hasRight()<br/>setPassword()<br/>create()<br/>update()<br/>setstatus()"]
    end
    
    User --> Props
    User --> Rights
    User --> Conf
    User --> Methods
    
    subgraph "Database Tables"
        Tables["llx_user<br/>llx_user_rights<br/>llx_user_param<br/>llx_usergroup_user"]
    end
    
    User -.-> Tables
```

**Sources:** [htdocs/user/class/user.class.php:49-516](), [htdocs/core/class/commonobject.class.php:1-100](), [htdocs/core/class/commonpeople.class.php:1-50]()

### Key User Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` / `rowid` | int | Unique user ID in `llx_user`. |
| `login` | string | Login username used for authentication. |
| `pass_crypted` | string | Encrypted password stored in the database. |
| `admin` | int | 1 if the user is an administrator, 0 otherwise. |
| `status` | int | 0=disabled, 1=enabled. |
| `entity` | int | Multi-company entity (0=superadmin, >0=specific entity). |
| `socid` | int | Third-party ID; if > 0, the user is an **External User**. |
| `fk_member` | int | Linked member ID from the `Adherent` system. |
| `api_key` | string | Key used for REST API authentication. |

**Sources:** [htdocs/user/class/user.class.php:76-363]()

### Permission System Implementation

Dolibarr uses a granular permission system stored in `llx_user_rights` and `llx_usergroup_rights`. Permissions are loaded into the `$user->rights` object.

**Permission Logic Space to Code Space:**

```mermaid
graph TD
    UserEntity["User Instance"] --> LoadRights["loadRights()"]
    LoadRights --> DB_UserRights["llx_user_rights"]
    LoadRights --> DB_GroupRights["llx_usergroup_rights"]
    
    UserEntity --> HasRight["hasRight($module, $perm1, $perm2)"]
    
    subgraph "Permission Check Examples"
        Check1["$user->hasRight('user', 'user', 'write')"]
        Check2["$user->hasRight('adherent', 'creer')"]
    end
    
    HasRight --> Check1
    HasRight --> Check2
```

The `hasRight()` method handles complex logic including backward compatibility aliases (e.g., mapping `member` to `adherent`) and specific restrictions for external users.

**Sources:** [htdocs/user/class/user.class.php:895-1040](), [htdocs/user/class/user.class.php:1756-2001]()

---

## Member (Adherent) System

The Member system tracks membership in a foundation or association, including member types, subscriptions, and validity periods.

### Adherent Class Architecture

The `Adherent` class manages members and their lifecycle (Draft, Validated, Resiliated, Excluded).

```mermaid
graph TB
    subgraph "Adherent Class Structure"
        Adherent["Adherent<br/>(adherent.class.php)"]
        CommonObject["CommonObject"]
        
        Adherent --> |"extends"| CommonObject
    end
    
    subgraph "Core Properties"
        AProps["id (rowid)<br/>ref<br/>typeid (fk_adherent_type)<br/>morphy (phy/mor)<br/>socid (fk_soc)<br/>user_id<br/>status (statut)<br/>datefin (end date)"]
    end
    
    subgraph "Key Methods"
        AMethods["fetch()<br/>create()<br/>validate()<br/>resiliate()<br/>subscription()<br/>fetch_subscriptions()"]
    end
    
    Adherent --> AProps
    Adherent --> AMethods
    
    subgraph "Database Tables"
        ATables["llx_adherent<br/>llx_adherent_type<br/>llx_subscription"]
    end
    
    Adherent -.-> ATables
```

**Sources:** [htdocs/adherents/class/adherent.class.php:48-440]()

### Member Types and Subscriptions

Membership behavior is defined by the `AdherentType` class, which dictates if a subscription is required, the default amount, and the duration.

- **AdherentType**: Defines rules (duration, amount, voting rights). [htdocs/adherents/class/adherent_type.class.php:37-119]()
- **Subscription**: Records individual membership payments and calculates the `datefin` (expiry date). [htdocs/adherents/class/subscription.class.php:35-95]()

The `Adherent::subscription()` method is the core function for recording a new payment and extending the membership period. It calculates the end date based on the `duration_value` and `duration_unit` defined in the member's type.

**Sources:** [htdocs/adherents/class/adherent.class.php:1476-1733](), [htdocs/adherents/subscription.php:207-294]()

---

## Authentication and Security

### TOTP Two-Factor Authentication

Dolibarr supports TOTP (Time-based One-Time Password) for enhanced login security. This is managed within the security libraries and user settings.

### API Token Management

API access is controlled via:
1. **User API Key**: A static key stored on the `User` object. [htdocs/user/class/user.class.php:189-190]()
2. **OAuth2 Tokens**: Managed in the `llx_oauth_token` table, allowing for more granular and temporary access. [htdocs/user/api_token/list.php:1-200]()

---

## Key Data Flows

### Creating a User from a Contact or Member

Users can be generated from existing business entities to provide them with system access.

| Operation | Function/File | Logic |
|-----------|---------------|-------|
| **Contact to User** | `User::create_from_contact()` | Copies names, email, and sets `socid` if the contact belongs to a third party. [htdocs/contact/card.php:161-190]() |
| **Member to User** | `User::create_from_member()` | Links the member's `rowid` to `fk_member` in the user table. [htdocs/adherents/card.php:234-257]() |

### Subscription Tracking Flow

```mermaid
sequenceDiagram
    participant Admin
    participant Adherent as Adherent Instance
    participant Sub as Subscription Instance
    participant DB as Database (llx_subscription)
    
    Admin->>Adherent: subscription($dateh, $amount, ...)
    Adherent->>Adherent: Calculate datef (end date) based on Type
    Adherent->>Sub: create()
    Sub->>DB: INSERT subscription record
    Adherent->>DB: UPDATE llx_adherent SET datefin = datef
    Adherent->>Adherent: call_trigger('MEMBER_SUBSCRIPTION')
```

**Sources:** [htdocs/adherents/class/adherent.class.php:1476-1733](), [htdocs/adherents/subscription.php:1-100]()

---

## Technical Summary of Tables

| Code Entity | Database Table | Description |
|-------------|----------------|-------------|
| `User` | `llx_user` | Core user accounts and credentials. |
| `UserGroup` | `llx_usergroup` | Logical grouping of users for permissions. |
| `Adherent` | `llx_adherent` | Membership records and status. |
| `AdherentType` | `llx_adherent_type` | Configuration for membership categories. |
| `Subscription` | `llx_subscription` | History of membership payments and validity. |

**Sources:** [htdocs/user/class/user.class.php:61](), [htdocs/adherents/class/adherent.class.php:60](), [htdocs/adherents/class/subscription.class.php:45]()

---

# Page: Commercial Workflow

# Commercial Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/list.php](htdocs/comm/propal/list.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/list.php](htdocs/commande/list.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/facture/list.php](htdocs/compta/facture/list.php)
- [htdocs/contact/list.php](htdocs/contact/list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/contrat/list.php](htdocs/contrat/list.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/list.php](htdocs/expedition/list.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fichinter/list.php](htdocs/fichinter/list.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/commande/list.php](htdocs/fourn/commande/list.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/facture/list.php](htdocs/fourn/facture/list.php)
- [htdocs/product/list.php](htdocs/product/list.php)
- [htdocs/projet/list.php](htdocs/projet/list.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/societe/list.php](htdocs/societe/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
- [htdocs/supplier_proposal/list.php](htdocs/supplier_proposal/list.php)

</details>



The Commercial Workflow in Dolibarr represents the end-to-end process for managing business transactions from initial customer/supplier contact through proposal, order, delivery, invoicing, and payment. This document outlines the structure, core classes, and interactions within this workflow.

For information about business object fundamentals, see [CommonObject Architecture](#3.1).

## Overview of the Commercial Document Flow

The commercial workflow in Dolibarr centers around document transformations using `createFrom*()` methods that copy data from source documents. Each document stores its origin via `origin` and `origin_id` properties.

**Sales Workflow (Main Path)**

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> PropalDraft: Propal::create
    PropalDraft --> PropalValidated: valid
    PropalValidated --> PropalSigned: closeProposal
    PropalSigned --> OrderDraft: Commande::createFromProposal
    OrderDraft --> OrderValidated: valid
    OrderValidated --> ShipmentDraft: Expedition::create
    OrderValidated --> InvoiceDraft: Facture::createFromOrder
    ShipmentDraft --> ShipmentValidated: valid
    ShipmentValidated --> InvoiceDraft: Facture::createFromExpedition
    InvoiceDraft --> InvoiceValidated: validate
    InvoiceValidated --> Paid: setPaid
    Paid --> [*]
```

**Purchase Workflow (Supplier Path)**

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> SupplierPropalDraft: SupplierProposal::create
    SupplierPropalDraft --> SupplierPropalValidated: validate
    SupplierPropalValidated --> SupplierOrderDraft: CommandeFournisseur::create
    SupplierOrderDraft --> SupplierOrderValidated: valid
    SupplierOrderValidated --> SupplierOrderApproved: approve
    SupplierOrderApproved --> ReceptionDraft: Reception::create
    SupplierOrderApproved --> SupplierInvoiceDraft: FactureFournisseur::create
    ReceptionDraft --> ReceptionValidated: valid
    SupplierInvoiceDraft --> SupplierInvoiceValidated: validate
    SupplierInvoiceValidated --> SupplierPaid: setPaid
    SupplierPaid --> [*]
```

Documents are linked through the `CommonObject::add_object_linked()` method and retrieved via `CommonObject::fetchObjectLinked()`.

Sources: [htdocs/compta/facture/class/facture.class.php:1268-1546](), [htdocs/commande/class/commande.class.php:528-786](), [htdocs/comm/propal/class/propal.class.php:950-1186](), [htdocs/fourn/class/fournisseur.commande.class.php:1020-1285](), [htdocs/core/class/commonobject.class.php:43-55]()

## Document Types and Object Classes

All commercial documents extend `CommonObject` and follow standardized patterns for lifecycle management. Documents store `element`, `table_element`, `fk_element`, and `ref` for identification.

| Document Type | Main Class | Table | Status Constants (value) | Key Methods |
|---------------|------------|-------|--------------------------|-------------|
| Commercial Proposal | `Propal` | `propal` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_SIGNED (2)`, `STATUS_NOTSIGNED (3)`, `STATUS_BILLED (4)` | `valid()`, `closeProposal()`, `reopen()` |
| Customer Order | `Commande` | `commande` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_SHIPMENTONPROCESS (2)`, `STATUS_CLOSED (3)`, `STATUS_CANCELED (-1)` | `valid()`, `cloture()`, `cancel()`, `setDraft()` |
| Supplier Order | `CommandeFournisseur` | `commande_fournisseur` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_ACCEPTED (2)`, `STATUS_ORDERED (3)`, `STATUS_RECEIVED_PARTIALLY (4)`, `STATUS_RECEIVED_COMPLETELY (5)` | `valid()`, `approve()`, `commande()`, `refuse()` |
| Customer Invoice | `Facture` | `facture` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_CLOSED (2)`, `STATUS_ABANDONED (3)` | `validate()`, `setPaid()`, `setUnpaid()` |
| Supplier Invoice | `FactureFournisseur` | `facture_fourn` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_PAID (2)`, `STATUS_ABANDONED (3)` | `validate()`, `setPaid()`, `setAbandoned()` |
| Shipment | `Expedition` | `expedition` | `STATUS_DRAFT (0)`, `STATUS_VALIDATED (1)`, `STATUS_CLOSED (2)`, `STATUS_CANCELED (-1)` | `valid()`, `setStatut()`, `setClosed()` |
| Contract | `Contrat` | `contrat` | Line-level: `STATUS_INITIAL (0)`, `STATUS_OPEN (4)`, `STATUS_CLOSED (5)` | `active_line()`, `close_line()` |

All status changes trigger events via `call_trigger()` with context strings like `ORDER_VALIDATE`, `BILL_VALIDATE`, etc.

Sources: [htdocs/compta/facture/class/facture.class.php:66-98](), [htdocs/commande/class/commande.class.php:51-100](), [htdocs/fourn/class/fournisseur.commande.class.php:54-98](), [htdocs/comm/propal/class/propal.class.php:55-110](), [htdocs/fourn/class/fournisseur.facture.class.php:54-85](), [htdocs/core/class/commonobject.class.php:124-138]()

## Customer Workflow

### Commercial Proposals
The workflow typically begins with a proposal (`Propal` class). It tracks the negotiation phase before a formal commitment is made. For implementation details, see [Proposals](#4.1).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : validate()
    "Validated (1)" --> "Signed (2)" : closeAsAccepted()
    "Validated (1)" --> "Not Signed (3)" : closeAsRefused()
    "Validated (1)" --> "Billed (4)" : closeAsBilled()
    "Signed (2)" --> "Billed (4)" : closeAsBilled()
```
Sources: [htdocs/comm/propal/class/propal.class.php:134-147](), [htdocs/comm/propal/card.php:111-130]()

### Customer Orders
After a proposal is accepted, a customer order (`Commande` class) is created. This represents the internal commitment to provide goods or services. For implementation details, see [Orders](#4.2).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : valid()
    "Validated (1)" --> "Shipment in Process (2)" : setInProcess()
    "Shipment in Process (2)" --> "Closed/Delivered (3)" : cloture()
    "Validated (1)" --> "Canceled (-1)" : cancel()
```
Sources: [htdocs/commande/class/commande.class.php:128-145](), [htdocs/commande/card.php:143-165]()

### Customer Invoices
Customer invoices (`Facture` class) are financial documents extending `CommonInvoice`. They handle standard, replacement, and credit note types. For implementation details, see [Invoices](#4.4).

```mermaid
stateDiagram-v2
    [*] --> Draft0: create
    Draft0 --> Validated1: validate
    Validated1 --> Closed2: setPaid
    Validated1 --> Abandoned3: setAbandoned
```
Sources: [htdocs/compta/facture/class/facture.class.php:66-88](), [htdocs/compta/facture/card.php:122-152]()

## Supplier Workflow

### Supplier Orders
Supplier orders (`CommandeFournisseur` class) manage the procurement process, including multi-step approval if configured. For implementation details, see [Orders](#4.2).

```mermaid
stateDiagram-v2
    [*] --> "Draft (0)" : create()
    "Draft (0)" --> "Validated (1)" : valid()
    "Validated (1)" --> "Approved (2)" : approve()
    "Approved (2)" --> "Ordered (3)" : commande()
    "Ordered (3)" --> "Received (5)" : dispatch()
```
Sources: [htdocs/fourn/class/fournisseur.commande.class.php:122-131](), [htdocs/fourn/commande/card.php:105-135]()

### Supplier Invoices
Supplier invoices (`FactureFournisseur` class) record financial obligations to vendors. For implementation details, see [Invoices](#4.4).

Sources: [htdocs/fourn/class/fournisseur.facture.class.php:54-75](), [htdocs/fourn/facture/card.php:105-121]()

## Document Creation and Transformation Methods

Documents are created from other documents using specialized `createFrom*()` methods that copy line items, customer info, and other properties while maintaining traceability via the `llx_element_element` table.

| Source → Target | Method | Notes |
|-----------------|--------|-------|
| `Propal` → `Commande` | `Commande::createFromProposal()` | Copies lines, dates, and contacts. |
| `Commande` → `Expedition` | `Expedition::create()` | Ships ordered quantities; tracks `fk_origin_line`. |
| `Commande` → `Facture` | `Facture::createFromOrder()` | Sets invoice date; `origin='commande'`. |
| `Expedition` → `Facture` | `Facture::createFromExpedition()` | Invoices shipped quantities only. |

Sources: [htdocs/commande/class/commande.class.php:528-786](), [htdocs/compta/facture/class/facture.class.php:1268-1546](), [htdocs/expedition/class/expedition.class.php:222-445]()

## Contract and Intervention Management

Contracts (`Contrat` class) manage recurring service agreements, while interventions (`Fichinter` class) track on-site technical work. For implementation details, see [Contracts](#4.5).

```mermaid
flowchart TD
    Contract["Contract\nContrat Class"] -->|"manages"| ContractLine["Contract Line\nContratLigne Class"]
    ContractLine -->|"tracks"| Service["Service\nProduct Class"]
    Intervention["Intervention\nFichinter Class"] -->|"bills to"| CustomerInvoice["Customer Invoice\nFacture Class"]
```
Sources: [htdocs/contrat/class/contrat.class.php:41-60](), [htdocs/fichinter/class/fichinter.class.php:41-60]()

## Product and Stock Impact

The commercial workflow triggers stock movements based on module configuration (e.g., `STOCK_CALCULATE_ON_SHIPMENT`).

```mermaid
flowchart TD
    Shipment["Shipment\nExpedition Class"] -->|"decrease stock"| Warehouse["Warehouse\nEntrepot Class"]
    Reception["Reception\nReception Class"] -->|"increase stock"| Warehouse
```
Sources: [htdocs/expedition/class/expedition.class.php:48-60](), [htdocs/reception/class/reception.class.php:41-60]()

## Common Base Classes

The commercial document objects inherit from common base classes providing shared logic for lines, totals, and document generation.

```mermaid
classDiagram
    CommonObject <|-- CommonInvoice
    CommonObject <|-- CommonOrder
    CommonInvoice <|-- Facture
    CommonInvoice <|-- FactureFournisseur
    CommonOrder <|-- Commande
    CommonOrder <|-- CommandeFournisseur
    
    class CommonObject {
        +id: int
        +element: string
        +table_element: string
        +fetch()
        +create()
    }
```
Sources: [htdocs/core/class/commonobject.class.php:54-138](), [htdocs/compta/facture/class/facture.class.php:66-78](), [htdocs/commande/class/commande.class.php:51-75]()

---

# Page: Proposals

# Proposals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/card.php](htdocs/comm/card.php)
- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/list.php](htdocs/comm/propal/list.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/customer.php](htdocs/commande/customer.php)
- [htdocs/commande/list.php](htdocs/commande/list.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/facture/list.php](htdocs/compta/facture/list.php)
- [htdocs/contact/list.php](htdocs/contact/list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/contrat/list.php](htdocs/contrat/list.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/list.php](htdocs/expedition/list.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fichinter/list.php](htdocs/fichinter/list.php)
- [htdocs/fourn/card.php](htdocs/fourn/card.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/commande/list.php](htdocs/fourn/commande/list.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/facture/list.php](htdocs/fourn/facture/list.php)
- [htdocs/product/list.php](htdocs/product/list.php)
- [htdocs/projet/list.php](htdocs/projet/list.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/societe/list.php](htdocs/societe/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
- [htdocs/supplier_proposal/list.php](htdocs/supplier_proposal/list.php)

</details>



## Purpose and Scope

This document describes the **commercial proposal** (quote) system in Dolibarr, implemented primarily by the `Propal` class. A proposal is a formal offer sent to a prospective customer outlining products or services, pricing, and terms. Proposals represent the first step in the standard commercial workflow: **Proposal → Order → Shipment → Invoice**.

For information about converting proposals to orders, see [Orders](#4.2). For the overall commercial workflow context, see [Commercial Workflow](#4).

---

## Overview

The proposal module manages the complete lifecycle of customer quotes, from initial draft through validation, customer response (signed/not signed), and eventual conversion to sales orders. The system supports complex pricing scenarios, multiple currencies, discounts, and electronic signature workflows.

**Key entities:**
- `Propal` - Main proposal object for customers [htdocs/comm/propal/class/propal.class.php:55]().
- `SupplierProposal` - Equivalent object for supplier quotes [htdocs/supplier_proposal/class/supplier_proposal.class.php:54]().
- `PropaleLigne` - Individual proposal line items [htdocs/comm/propal/class/propaleligne.class.php:40]().
- `llx_propal` - Database table storing proposal headers.
- `llx_propaldet` - Database table storing proposal lines.

**Sources:** 
- [htdocs/comm/propal/class/propal.class.php:39-55]()
- [htdocs/comm/propal/card.php:40-53]()
- [htdocs/supplier_proposal/class/supplier_proposal.class.php:38-54]()

---

## Class Architecture

### Propal Class

The `Propal` class extends `CommonObject` and uses traits for common functionality like Incoterms and Subtotals.

```mermaid
classDiagram
    class CommonObject {
        +create()
        +fetch()
        +update()
        +delete()
        +call_trigger()
    }
    
    class CommonIncoterm {
        +fk_incoterms
        +location_incoterms
        +setIncoterms()
    }
    
    class CommonSubtotal {
        +addSubtotalLine()
    }
    
    class Propal {
        +string element = "propal"
        +string table_element = "propal"
        +string TRIGGER_PREFIX = "PROPAL"
        +int socid
        +string ref
        +int status
        +int date
        +int fin_validite
        +PropaleLigne[] lines
        +valid()
        +closeProposal()
        +setCancel()
        +createFromClone()
    }
    
    CommonObject <|-- Propal
    Propal ..|> CommonIncoterm
    Propal ..|> CommonSubtotal
```

**Key properties and database mapping:**

| Property | Database Field | Purpose |
|-------|------|---------|
| `ref` | `ref` | Proposal reference [htdocs/comm/propal/class/propal.class.php:105]() |
| `socid` | `fk_soc` | Link to Third Party [htdocs/comm/propal/class/propal.class.php:111]() |
| `status` | `fk_statut` | Current lifecycle state [htdocs/comm/propal/class/propal.class.php:146]() |
| `date` | `datep` | Date of the proposal [htdocs/comm/propal/class/propal.class.php:180]() |
| `fin_validite` | `fin_validite` | Expiration date of the offer [htdocs/comm/propal/class/propal.class.php:198]() |
| `total_ht` | `total_ht` | Total amount excl. tax [htdocs/comm/propal/class/propal.class.php:213]() |

**Sources:**
- [htdocs/comm/propal/class/propal.class.php:55-260]()
- [htdocs/core/class/commonobject.class.php:54-150]()

---

## Status Lifecycle

### Status Constants

Proposals use specific integers to track their progress through the commercial funnel:

```php
// From htdocs/comm/propal/class/propal.class.php
const STATUS_DRAFT = 0;        // Draft
const STATUS_VALIDATED = 1;    // Validated (Sent to customer)
const STATUS_SIGNED = 2;       // Signed/Accepted
const STATUS_NOTSIGNED = 3;    // Not signed/Refused
const STATUS_BILLED = 4;       // Classified as billed
const STATUS_CANCELED = 9;     // Canceled
```

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Draft: Propal->create()
    Draft --> Validated: Propal->valid()
    Validated --> Draft: Propal->setDraft()
    
    Validated --> Signed: Propal->closeProposal(STATUS_SIGNED)
    Validated --> NotSigned: Propal->closeProposal(STATUS_NOTSIGNED)
    
    Signed --> Order: card.php (Convert to Order)
    
    Draft --> Canceled: Propal->setCancel()
    Validated --> Canceled: Propal->setCancel()
    
    note right of Validated
        Reference is finalized.
        Triggers PROPAL_VALIDATE.
    end note
```

**Sources:**
- [htdocs/comm/propal/class/propal.class.php:137-146]()
- [htdocs/comm/propal/card.php:139-150]()

---

## Creation and Initialization

### Creating a New Proposal

The `create()` method handles the initial database persistence. It initializes multicurrency settings and handles links to origin documents (e.g., creating a proposal from a Project).

```mermaid
sequenceDiagram
    participant UI as card.php
    participant Obj as Propal.class.php
    participant DB as llx_propal
    
    UI->>Obj: new Propal($db)
    UI->>Obj: create($user)
    Obj->>Obj: Set multicurrency_code
    Obj->>DB: INSERT INTO llx_propal
    DB-->>Obj: rowid
    Obj->>Obj: call_trigger("PROPAL_CREATE")
    Obj-->>UI: ID of new proposal
```

**Sources:**
- [htdocs/comm/propal/card.php:111-130]()
- [htdocs/comm/propal/class/propal.class.php:55-94]()

### Creating from Clone

The `createFromClone()` method duplicates an existing proposal. It copies header information, lines, and extrafields while resetting the status to `STATUS_DRAFT` and assigning a temporary `(PROV)` reference.

**Sources:**
- [htdocs/comm/propal/class/propal.class.php:55]()

---

## Conversion to Orders

Once a proposal is in `STATUS_SIGNED`, it can be converted into a Sales Order (`Commande`).

### Data Flow: Proposal to Order

```mermaid
graph LR
    subgraph "Proposal Space"
        P["Propal (llx_propal)"]
        PL["PropaleLigne (llx_propaldet)"]
    end
    
    subgraph "Order Space"
        O["Commande (llx_commande)"]
        OL["OrderLine (llx_commandedet)"]
    end
    
    P -->|Header Copy| O
    PL -->|Line Copy| OL
    P -.->|Link| O
```

The conversion is handled in `htdocs/commande/card.php` when `origin=propal` is passed. The `Commande` object fetches the `Propal` source, copies properties, and then iterates through `$proposal->lines` to create new `OrderLine` entries.

**Sources:**
- [htdocs/commande/card.php:105-151]()
- [htdocs/commande/class/commande.class.php:51-89]()

---

## Supplier Proposals

While `Propal` handles customer quotes, the `SupplierProposal` class manages quotes received from vendors. It follows a similar logic but interacts with the supplier module.

**Key differences:**
- Class: `SupplierProposal` [htdocs/supplier_proposal/class/supplier_proposal.class.php:54]().
- Table: `llx_supplier_proposal`.
- Conversion: Converts to `CommandeFournisseur` (Supplier Order) [htdocs/fourn/class/fournisseur.commande.class.php:54]().

**Sources:**
- [htdocs/supplier_proposal/class/supplier_proposal.class.php:54-100]()
- [htdocs/fourn/class/fournisseur.commande.class.php:54-86]()

---

## PDF Generation

PDF generation is handled by the `CommonDocGenerator` infrastructure. For proposals, the default model is usually `azur`.

1. **Model Loading**: The system loads a template from `htdocs/core/modules/propale/doc/`.
2. **Data Fetching**: The `Propal` object is passed to the model's `write_file()` method.
3. **Rendering**: The model uses TCPDF to render the header, lines (including subtotals), and footer.
4. **Storage**: The file is stored in `documents/propale/REF/REF.pdf`.

**Sources:**
- [htdocs/comm/propal/card.php:107-116]()
- [htdocs/comm/propal/class/propal.class.php:88]()

---

## Key Functions

### `valid()`
Finalizes the proposal. It changes the reference from a temporary `(PROV)` number to the final sequence defined by the numbering module and sets the status to `STATUS_VALIDATED`.

### `closeProposal()`
Used to record the customer's decision.
- If accepted: Status becomes `STATUS_SIGNED`.
- If refused: Status becomes `STATUS_NOTSIGNED`.

### `classifyBilled()`
Sets the status to `STATUS_BILLED`. This is typically called after the proposal has been converted to an order and subsequently invoiced.

**Sources:**
- [htdocs/comm/propal/class/propal.class.php:137-146]()
- [htdocs/comm/propal/card.php:139-150]()

---

# Page: Orders

# Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/contact.php](htdocs/comm/propal/contact.php)
- [htdocs/comm/propal/document.php](htdocs/comm/propal/document.php)
- [htdocs/comm/propal/list.php](htdocs/comm/propal/list.php)
- [htdocs/comm/propal/note.php](htdocs/comm/propal/note.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/contact.php](htdocs/commande/contact.php)
- [htdocs/commande/document.php](htdocs/commande/document.php)
- [htdocs/commande/list.php](htdocs/commande/list.php)
- [htdocs/commande/note.php](htdocs/commande/note.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/contact.php](htdocs/compta/facture/contact.php)
- [htdocs/compta/facture/document.php](htdocs/compta/facture/document.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/facture/list.php](htdocs/compta/facture/list.php)
- [htdocs/compta/facture/note.php](htdocs/compta/facture/note.php)
- [htdocs/contact/list.php](htdocs/contact/list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/contrat/list.php](htdocs/contrat/list.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/list.php](htdocs/expedition/list.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fichinter/list.php](htdocs/fichinter/list.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/commande/contact.php](htdocs/fourn/commande/contact.php)
- [htdocs/fourn/commande/dispatch.php](htdocs/fourn/commande/dispatch.php)
- [htdocs/fourn/commande/document.php](htdocs/fourn/commande/document.php)
- [htdocs/fourn/commande/info.php](htdocs/fourn/commande/info.php)
- [htdocs/fourn/commande/list.php](htdocs/fourn/commande/list.php)
- [htdocs/fourn/commande/note.php](htdocs/fourn/commande/note.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/contact.php](htdocs/fourn/facture/contact.php)
- [htdocs/fourn/facture/document.php](htdocs/fourn/facture/document.php)
- [htdocs/fourn/facture/info.php](htdocs/fourn/facture/info.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/facture/list.php](htdocs/fourn/facture/list.php)
- [htdocs/fourn/facture/note.php](htdocs/fourn/facture/note.php)
- [htdocs/product/list.php](htdocs/product/list.php)
- [htdocs/projet/list.php](htdocs/projet/list.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/societe/list.php](htdocs/societe/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
- [htdocs/supplier_proposal/contact.php](htdocs/supplier_proposal/contact.php)
- [htdocs/supplier_proposal/document.php](htdocs/supplier_proposal/document.php)
- [htdocs/supplier_proposal/info.php](htdocs/supplier_proposal/info.php)
- [htdocs/supplier_proposal/list.php](htdocs/supplier_proposal/list.php)
- [htdocs/supplier_proposal/note.php](htdocs/supplier_proposal/note.php)

</details>



## Purpose and Scope

This document covers the order management system in Dolibarr, which handles both **customer orders** (sales orders) and **supplier orders** (purchase orders). Orders represent confirmed commitments to buy or sell products/services and serve as the central link in the commercial workflow between proposals and invoicing/shipping.

For information about:
- Commercial proposals that precede orders, see [Proposals](4.1)
- Invoices generated from orders, see [Invoices](4.4)
- Shipments and deliveries, see [Shipments and Receptions](4.3)
- Third party management, see [Third Parties](3.2)

---

## Architecture Overview

Dolibarr implements two parallel order systems that share common architecture but serve different purposes. Both inherit from `CommonOrder` (which inherits from `CommonObject`) and utilize the `CommonSubtotal` trait for line management.

| Aspect | Customer Orders | Supplier Orders |
|--------|----------------|-----------------|
| **Class** | `Commande` | `CommandeFournisseur` |
| **Table** | `llx_commande` | `llx_commande_fournisseur` |
| **Lines Table** | `llx_commandedet` | `llx_commande_fournisseurdet` |
| **Line Class** | `OrderLine` | `CommandeFournisseurLigne` |
| **Element** | `commande` | `order_supplier` |
| **Base Class** | `CommonOrder` | `CommonOrder` |

### Code Entity Relationship Diagram

This diagram maps the natural language concepts of "Customer Order" and "Supplier Order" to their respective class definitions and line handlers in the codebase.

```mermaid
graph TB
    CommonOrder["CommonOrder<br/>htdocs/core/class/commonorder.class.php"]
    CommonObject["CommonObject<br/>htdocs/core/class/commonobject.class.php"]
    
    subgraph "Customer Orders System"
        Commande["Commande<br/>htdocs/commande/class/commande.class.php"]
        OrderLine["OrderLine<br/>htdocs/commande/class/orderline.class.php"]
    end
    
    subgraph "Supplier Orders System"
        CommandeFournisseur["CommandeFournisseur<br/>htdocs/fourn/class/fournisseur.commande.class.php"]
        CommandeFournisseurLigne["CommandeFournisseurLigne<br/>htdocs/fourn/class/fournisseur.orderline.class.php"]
    end
    
    CommonObject -- "Inherits" --> CommonOrder
    CommonOrder -- "Extends" --> Commande
    CommonOrder -- "Extends" --> CommandeFournisseur
    
    Commande -- "Contains $lines[]" --> OrderLine
    CommandeFournisseur -- "Contains $lines[]" --> CommandeFournisseurLigne
    
    CommonSubtotal["CommonSubtotal (Trait)<br/>htdocs/subtotals/class/commonsubtotal.class.php"]
    CommonSubtotal -. "Used by" .-> Commande
    CommonSubtotal -. "Used by" .-> CommandeFournisseur
```

**Sources:** [htdocs/commande/class/commande.class.php:51-54](), [htdocs/fourn/class/fournisseur.commande.class.php:54-56](), [htdocs/core/class/commonobject.class.php:54-55]()

---

## Customer Orders (Commande)

### Class Structure

The `Commande` class manages sales orders from customers. Key properties track the commercial status, linked third party, and financial totals.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `$id` | int | Order ID |
| `$ref` | string | Order reference (assigned via `COMMANDE_ADDON` module) |
| `$socid` | int | Third party ID (customer) |
| `$status` | int | Current order status (see state diagram) |
| `$billed` | int | Binary flag (0 or 1) indicating if fully invoiced |
| `$date` | int | Order date |
| `$delivery_date` | int | Expected shipment date |
| `$warehouse_id` | int | Default warehouse for stock decrement |
| `$lines` | `OrderLine[]` | Collection of lines belonging to the order |

**Sources:** [htdocs/commande/class/commande.class.php:105-276]()

### Order Lifecycle and Status Constants

The lifecycle is governed by status constants. A draft order (status 0) uses a provisional reference (PROV) until `valid()` is called.

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> STATUS_DRAFT : create()
    STATUS_DRAFT --> STATUS_VALIDATED : valid()
    STATUS_VALIDATED --> STATUS_SHIPMENTONPROCESS : First shipment created
    STATUS_SHIPMENTONPROCESS --> STATUS_CLOSED : cloture()
    STATUS_VALIDATED --> STATUS_CLOSED : cloture()
    
    STATUS_VALIDATED --> STATUS_CANCELED : cancel()
    STATUS_SHIPMENTONPROCESS --> STATUS_CANCELED : cancel()
    
    STATUS_CANCELED --> STATUS_DRAFT : setDraft()
    STATUS_CLOSED --> STATUS_VALIDATED : set_reopen()
    
    state "STATUS_DRAFT (0)" as STATUS_DRAFT
    state "STATUS_VALIDATED (1)" as STATUS_VALIDATED
    state "STATUS_SHIPMENTONPROCESS (2)" as STATUS_SHIPMENTONPROCESS
    state "STATUS_CLOSED (3)" as STATUS_CLOSED
    state "STATUS_CANCELED (-1)" as STATUS_CANCELED
```

**Status Transitions:**
- **`valid()`**: Transitions from Draft to Validated. Triggers reference generation and calls `ORDER_VALIDATE` [htdocs/commande/class/commande.class.php:1500-1700]().
- **`setDraft()`**: Reverts to Draft. Resets the reference to PROV and calls `ORDER_UNVALIDATE` [htdocs/commande/class/commande.class.php:1700-1850]().
- **`cloture()`**: Sets status to 3 (Closed). Used when all shipments and invoices are completed [htdocs/commande/class/commande.class.php:2300-2400]().

---

## Supplier Orders (CommandeFournisseur)

### Class Structure

The `CommandeFournisseur` class handles procurement. It introduces an approval workflow (potentially multi-step) before the order is officially sent to the supplier.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `$ref_supplier` | string | Supplier's own reference for this order |
| `$status` | int | Status (0=Draft, 1=Validated, 2=Approved, 3=Ordered, etc.) |
| `$date_approve` | int | Timestamp of the first approval |
| `$date_approve2` | int | Timestamp of second approval (if 3-step enabled) |
| `$date_commande` | int | Timestamp when order was sent to supplier |

**Sources:** [htdocs/fourn/class/fournisseur.commande.class.php:100-270]()

### Approval Workflow

Supplier orders support complex approval logic governed by `SUPPLIER_ORDER_NO_DIRECT_APPROVE` and `SUPPLIER_ORDER_3_STEPS_TO_BE_APPROVED`.

```mermaid
sequenceDiagram
    participant UI as card.php
    participant SO as CommandeFournisseur
    participant DB as Database
    
    UI->>SO: valid()
    Note over SO: Status: 1 (Validated)
    SO->>DB: update status
    
    UI->>SO: approve($user)
    Note over SO: If 3-step enabled, remains status 1<br/>else status 2 (Approved)
    SO->>DB: update date_approve
    
    UI->>SO: approve2($user)
    Note over SO: Status: 2 (Approved)
    
    UI->>SO: commande($user)
    Note over SO: Status: 3 (Ordered/Sent)
    SO->>DB: update date_commande
```

**Sources:** [htdocs/fourn/class/fournisseur.commande.class.php:1600-2200](), [htdocs/fourn/commande/card.php:130-250]()

---

## Order-to-Invoice Conversion

Orders can be converted into invoices either fully or partially. This logic is primarily handled by the `Facture` class via the `createFromOrder()` method.

### Data Flow: Order to Invoice

This diagram illustrates how the `Facture` class consumes a `Commande` object to generate a new billing document.

```mermaid
graph LR
    subgraph "Source: Order"
        CMD["Commande Object<br/>htdocs/commande/class/commande.class.php"]
        CMDL["OrderLine Object<br/>htdocs/commande/class/orderline.class.php"]
    end
    
    subgraph "Process: Conversion"
        CFO["Facture::createFromOrder()<br/>htdocs/compta/facture/class/facture.class.php"]
    end
    
    subgraph "Target: Invoice"
        FAC["Facture Object<br/>htdocs/compta/facture/class/facture.class.php"]
        FACL["FactureLigne Object<br/>htdocs/compta/facture/class/factureligne.class.php"]
    end
    
    CMD -- "Passed to" --> CFO
    CFO -- "Maps Header" --> FAC
    CMDL -- "Maps Lines" --> FACL
    FACL -- "Updates billed qty" --> CMDL
```

**Key Implementation Details:**
- **`createFromOrder()`**: Maps properties like `socid`, `cond_reglement_id`, and `mode_reglement_id` from the order to the invoice [htdocs/compta/facture/class/facture.class.php:2500-2800]().
- **Billed Status**: The `billed` property in `llx_commande` is updated when the total quantity invoiced matches the total quantity ordered [htdocs/commande/class/commande.class.php:143-145]().

---

## Warehouse Dispatch (Supplier Orders)

When products are received from a supplier, they must be dispatched to warehouses. This is managed by the `dispatchProduct()` method in `CommandeFournisseur`.

**Implementation Logic:**
1. **Reception Recording**: The system records the quantity received against the quantity ordered [htdocs/fourn/class/fournisseur.commande.class.php:4500-4600]().
2. **Stock Movement**: If stock management is enabled, `dispatchProduct()` calls the `MouvementStock` class to increase stock in the target `fk_warehouse` [htdocs/fourn/class/fournisseur.commande.class.php:4650-4750]().
3. **Status Update**: If all lines are received, the order status transitions to `STATUS_RECEIVED_COMPLETELY` (5).

**Sources:** [htdocs/fourn/class/fournisseur.commande.class.php:126-130](), [htdocs/fourn/class/fournisseur.commande.class.php:4500-5000]()

---

## Key Class Operations Reference

### Commande (Customer)
- **`create()`**: Persists the order and its lines to `llx_commande` and `llx_commandedet` [htdocs/commande/class/commande.class.php:500-1000]().
- **`createFromProposal()`**: Specialized constructor that clones a `Propal` into a `Commande` [htdocs/commande/class/commande.class.php:700-900]().
- **`addline()`**: Adds a new line, calculating `total_ht`, `total_tva`, and `total_ttc` based on `qty` and `subprice` [htdocs/commande/class/commande.class.php:3000-3500]().

### CommandeFournisseur (Supplier)
- **`approve()`**: Sets the approval date and user. If 3-step approval is off, it also sets status to 2 [htdocs/fourn/class/fournisseur.commande.class.php:1600-1750]().
- **`commande()`**: Marks the order as "Sent to supplier" (Status 3) [htdocs/fourn/class/fournisseur.commande.class.php:2200-2400]().
- **`dispatchProduct()`**: Handles the reception of goods into warehouses and updates received quantities [htdocs/fourn/class/fournisseur.commande.class.php:4500-4700]().

**Sources:** [htdocs/commande/class/commande.class.php:1-100](), [htdocs/fourn/class/fournisseur.commande.class.php:1-100](), [htdocs/compta/facture/class/facture.class.php:1-100]()

---

# Page: Shipments and Receptions

# Shipments and Receptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/ajax/row.php](htdocs/core/ajax/row.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/reception.lib.php](htdocs/core/lib/reception.lib.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/core/tpl/ajaxrow.tpl.php](htdocs/core/tpl/ajaxrow.tpl.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/contact.php](htdocs/expedition/contact.php)
- [htdocs/expedition/dispatch.php](htdocs/expedition/dispatch.php)
- [htdocs/expedition/document.php](htdocs/expedition/document.php)
- [htdocs/expedition/js/lib_dispatch.js.php](htdocs/expedition/js/lib_dispatch.js.php)
- [htdocs/expedition/note.php](htdocs/expedition/note.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/js/lib_dispatch.js.php](htdocs/fourn/js/lib_dispatch.js.php)
- [htdocs/langs/en_US/receptions.lang](htdocs/langs/en_US/receptions.lang)
- [htdocs/langs/en_US/sendings.lang](htdocs/langs/en_US/sendings.lang)
- [htdocs/langs/fr_FR/receptions.lang](htdocs/langs/fr_FR/receptions.lang)
- [htdocs/langs/fr_FR/sendings.lang](htdocs/langs/fr_FR/sendings.lang)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/contact.php](htdocs/reception/contact.php)
- [htdocs/reception/dispatch.php](htdocs/reception/dispatch.php)
- [htdocs/reception/document.php](htdocs/reception/document.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/reception/note.php](htdocs/reception/note.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

This document describes the **Shipment (Expedition)** and **Reception** subsystems in Dolibarr, which handle the physical delivery of goods. Shipments track outbound deliveries to customers (linked to sales orders), while Receptions track inbound deliveries from suppliers (linked to purchase orders). Both modules manage warehouse operations, stock movements, batch/lot tracking, and the transition from order fulfillment to invoicing.

For information about the orders that precede these operations, see [Orders](#4.2). For invoice generation after delivery, see [Invoices](#4.4). For stock management concepts, see the warehouse and stock documentation.

---

## System Overview

The shipment and reception workflow sits between order confirmation and invoice generation in the commercial cycle. Both systems follow a similar three-stage lifecycle but operate in opposite directions:

Title: Commercial Delivery Workflow
```mermaid
graph LR
    subgraph "Customer Sales Flow"
        ORDER1["Order<br/>(Commande)"]
        SHIPMENT["Shipment<br/>(Expedition)"]
        INVOICE1["Customer Invoice<br/>(Facture)"]
        ORDER1 -->|"createFromOrder"| SHIPMENT
        SHIPMENT -->|"createFromExpedition"| INVOICE1
    end
    
    subgraph "Supplier Purchase Flow"
        ORDER2["Supplier Order<br/>(CommandeFournisseur)"]
        RECEPTION["Reception"]
        INVOICE2["Supplier Invoice<br/>(FactureFournisseur)"]
        ORDER2 -->|"createFromOrder"| RECEPTION
        RECEPTION -->|"link to invoice"| INVOICE2
    end
    
    subgraph "Stock Impact"
        STOCK["Stock Levels<br/>(llx_product_stock)"]
        SHIPMENT -.->|"decrease"| STOCK
        RECEPTION -.->|"increase"| STOCK
    end
```

**Key architectural characteristics:**
- Both classes extend `CommonObject` [htdocs/core/class/commonobject.class.php:54-55]() and follow the standard CRUD pattern.
- Origin tracking via `origin` (element type) and `origin_id` (record ID) [htdocs/expedition/card.php:88-89]().
- Stock movements triggered on validation if `STOCK_CALCULATE_ON_SHIPMENT` or `STOCK_CALCULATE_ON_RECEPTION` is enabled [htdocs/expedition/class/expedition.class.php:580-600]().
- Partial delivery support via line-by-line quantity tracking against ordered amounts [htdocs/commande/class/commande.class.php:280-295]().
- Batch/lot tracking integration when `productbatch` module is enabled [htdocs/expedition/class/expedition.class.php:1550-1560]().
- Multi-warehouse support with line-level warehouse assignment [htdocs/expedition/class/expedition.class.php:286-300]().

**Sources:** [htdocs/expedition/class/expedition.class.php:1-100](), [htdocs/reception/class/reception.class.php:1-100](), [htdocs/commande/class/commande.class.php:280-295](), [htdocs/core/class/commonobject.class.php:54-55]()

---

## Shipment (Expedition) Architecture

### Class Definition and Data Model

The `Expedition` class manages outbound shipments to customers. It inherits from `CommonObject` to leverage standard metadata and database persistence.

Title: Expedition Class Relationships
```mermaid
classDiagram
    class CommonObject {
        +int id
        +object db
        +string element
        +string table_element
        +fetch()
        +create()
        +update()
        +delete()
    }
    
    class Expedition {
        +string element = "shipping"
        +string table_element = "expedition"
        +string table_element_line = "expeditiondet"
        +string fk_element = "fk_expedition"
        +string picto = "shipment"
        +int socid
        +string ref
        +string ref_customer
        +int date_delivery
        +int status
        +int billed
        +string origin
        +int origin_id
        +ExpeditionLigne[] lines
        +create(user)
        +valid(user, notrigger)
        +setClosed()
        +deleteLine(lineid)
    }
    
    class ExpeditionLigne {
        +int fk_expedition
        +int fk_origin_line
        +int fk_product
        +float qty
        +int fk_entrepot
        +array detail_batch
        +insert()
    }
    
    CommonObject <|-- Expedition
    Expedition "1" *-- "0..*" ExpeditionLigne
```

**Database tables:**
- `llx_expedition`: Main shipment header (ref, date_delivery, socid, origin, status).
- `llx_expeditiondet`: Shipment lines (fk_expedition, fk_origin_line, qty, fk_entrepot).
- `llx_expeditiondet_batch`: Optional batch/lot details for specific lines.

**Sources:** [htdocs/expedition/class/expedition.class.php:50-150](), [htdocs/expedition/class/expedition.class.php:286-350]()

### Shipment Status Workflow

The shipment lifecycle is governed by the `status` property, defining what operations are permitted.

Title: Shipment Status State Machine
```mermaid
stateDiagram-v2
    [*] --> Draft: create()
    
    Draft --> Validated: valid(user)
    Draft --> [*]: delete()
    
    Validated --> Closed: setClosed()
    Validated --> Draft: setDraft()
    
    Closed --> Validated: reOpen()
    
    note right of Validated
        STATUS_VALIDATED = 1
        - Stock decreased
        - Cannot modify lines
    end note
    
    note right of Closed
        STATUS_CLOSED = 2
        - Delivery completed
    end note
```

Status constants are defined as follows:
- `STATUS_DRAFT = 0`: Draft shipment, lines can be modified [htdocs/expedition/class/expedition.class.php:119]().
- `STATUS_VALIDATED = 1`: Validated and sent, stock decreased [htdocs/expedition/class/expedition.class.php:124]().
- `STATUS_CLOSED = 2`: Delivery completed [htdocs/expedition/class/expedition.class.php:129]().

**Sources:** [htdocs/expedition/class/expedition.class.php:119-135](), [htdocs/expedition/class/expedition.class.php:580-650]()

### Key Operations

#### Creating a Shipment from Order

Title: Shipment Creation Sequence
```mermaid
sequenceDiagram
    participant UI as expedition/card.php
    participant Exp as Expedition
    participant Order as Commande
    participant DB as Database
    
    UI->>Order: fetch(origin_id)
    UI->>Exp: new Expedition(db)
    UI->>Exp: addline(fk_origin_line, qty, warehouse)
    UI->>Exp: create(user)
    Exp->>DB: INSERT INTO llx_expedition
    Exp->>DB: INSERT INTO llx_expeditiondet
    UI->>Exp: valid(user)
    Exp->>DB: UPDATE status = 1
    Note over Exp,DB: Triggers MouvementStock
```

The creation process is initiated in `expedition/card.php` by selecting order lines and specifying quantities to ship [htdocs/expedition/card.php:88-110](). The `create()` method in the `Expedition` class handles the persistence of the header and lines [htdocs/expedition/class/expedition.class.php:195-395]().

**Sources:** [htdocs/expedition/class/expedition.class.php:195-395](), [htdocs/expedition/card.php:200-450]()

#### Stock Movement on Validation

When `STOCK_CALCULATE_ON_SHIPMENT` is enabled, the `valid()` method triggers stock reduction [htdocs/expedition/class/expedition.class.php:580-600](). It iterates through shipment lines and calls `MouvementStock::livraison()` to decrease inventory in the specified warehouse (`fk_entrepot`) [htdocs/expedition/class/expedition.class.php:620-650]().

**Sources:** [htdocs/expedition/class/expedition.class.php:580-700](), [htdocs/expedition/class/expedition.class.php:1100-1250]()

---

## Reception Architecture

### Class Definition and Data Model

The `Reception` class manages inbound deliveries from suppliers. It integrates tightly with the supplier order dispatch system.

Title: Reception and Dispatch Model
```mermaid
classDiagram
    class Reception {
        +string element = "reception"
        +string table_element = "reception"
        +string table_element_line = "receptiondet_batch"
        +int status
        +string origin = "order_supplier"
        +valid(user)
        +addline_batch(batch_array)
    }
    
    class CommandeFournisseurDispatch {
        +int fk_reception
        +int fk_commandefourndet
        +float qty
        +int fk_entrepot
        +string batch
        +create(user)
    }
    
    Reception "1" *-- "0..*" CommandeFournisseurDispatch
```

**Database tables:**
- `llx_reception`: Reception header.
- `llx_receptiondet_batch`: Reception lines, inherently supporting batch/lot data.
- `llx_commande_fournisseur_dispatch`: Link between reception lines and supplier order lines [htdocs/fourn/class/fournisseur.commande.dispatch.class.php:1-50]().

**Sources:** [htdocs/reception/class/reception.class.php:50-150](), [htdocs/fourn/class/fournisseur.commande.dispatch.class.php:1-50]()

### Reception Operations

Receptions are typically created from a `CommandeFournisseur` (Supplier Order) [htdocs/fourn/commande/card.php:125-130](). Validation of a reception increases stock levels in the destination warehouse [htdocs/reception/class/reception.class.php:550-600](). If batch tracking is enabled, it also updates or creates entries in `llx_product_batch` [htdocs/reception/class/reception.class.php:620-650]().

**Sources:** [htdocs/reception/class/reception.class.php:550-750](), [htdocs/fourn/commande/card.php:70-73]()

---

## Partial Delivery Tracking

Both systems track progress by comparing delivered quantities against ordered quantities.

- **Sales Orders**: The `Commande` class uses a JSON field `expedition` to track shipped quantities per line [htdocs/commande/class/commande.class.php:280-295]().
- **Supplier Orders**: The `CommandeFournisseur` class relies on the `llx_commande_fournisseur_dispatch` table to sum received quantities [htdocs/fourn/class/fournisseur.commande.class.php:320-330]().

**Sources:** [htdocs/commande/class/commande.class.php:280-295](), [htdocs/fourn/class/fournisseur.commande.class.php:320-330](), [htdocs/expedition/class/expedition.class.php:680-720]()

---

## Warehouse and Stock Integration

Shipments and receptions require a warehouse (`fk_entrepot`) to be specified for every line item to ensure accurate stock tracking.

Title: Stock Impact Logic
```mermaid
graph TD
    SHIP["Expedition.valid()"] -->|Decrease| WH["Warehouse Stock"]
    RECP["Reception.valid()"] -->|Increase| WH
    WH -->|"llx_product_stock"| DB["DoliDB"]
```

The `MouvementStock` class is the primary interface for these updates [htdocs/fourn/commande/card.php:72](). For shipments, it records a "livraison" (delivery) movement, while for receptions, it records a "reception" movement [htdocs/expedition/class/expedition.class.php:620-650]().

**Sources:** [htdocs/expedition/class/expedition.class.php:580-700](), [htdocs/reception/class/reception.class.php:550-750](), [htdocs/fourn/commande/card.php:70-73]()

---

## Relationship to Invoicing

Shipments and receptions are intermediate steps that can trigger or be linked to invoices.

- **Customer Invoices**: The `Facture` class provides `createFromExpedition()` to generate an invoice based on actual shipped quantities [htdocs/compta/facture/class/facture.class.php:2500-2700]().
- **Supplier Invoices**: The `FactureFournisseur` class can be linked to receptions to verify that billed amounts match received goods [htdocs/fourn/class/fournisseur.facture.class.php:1500-1600]().

**Sources:** [htdocs/compta/facture/class/facture.class.php:2500-2700](), [htdocs/fourn/class/fournisseur.facture.class.php:1500-1600]()

---

## Summary of Key Classes

| Class | File Path | Purpose |
|-------|-----------|---------|
| `Expedition` | `htdocs/expedition/class/expedition.class.php` | Manages customer shipments and delivery notes. |
| `Reception` | `htdocs/reception/class/reception.class.php` | Manages supplier deliveries and stock intake. |
| `Commande` | `htdocs/commande/class/commande.class.php` | Source for customer shipments. |
| `CommandeFournisseur` | `htdocs/fourn/class/fournisseur.commande.class.php` | Source for supplier receptions. |
| `MouvementStock` | `htdocs/product/stock/class/mouvementstock.class.php` | Handles inventory updates triggered by deliveries. |

**Sources:** [htdocs/expedition/class/expedition.class.php:1-50](), [htdocs/reception/class/reception.class.php:1-50](), [htdocs/commande/class/commande.class.php:51-52](), [htdocs/fourn/class/fournisseur.commande.class.php:54-55]()

---

# Page: Invoices

# Invoices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/bank/card.php](htdocs/compta/bank/card.php)
- [htdocs/compta/bank/class/account.class.php](htdocs/compta/bank/class/account.class.php)
- [htdocs/compta/charges/index.php](htdocs/compta/charges/index.php)
- [htdocs/compta/deplacement/index.php](htdocs/compta/deplacement/index.php)
- [htdocs/compta/deplacement/list.php](htdocs/compta/deplacement/list.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/facture/prelevement.php](htdocs/compta/facture/prelevement.php)
- [htdocs/compta/localtax/card.php](htdocs/compta/localtax/card.php)
- [htdocs/compta/paiement.php](htdocs/compta/paiement.php)
- [htdocs/compta/paiement/card.php](htdocs/compta/paiement/card.php)
- [htdocs/compta/paiement/cheque/card.php](htdocs/compta/paiement/cheque/card.php)
- [htdocs/compta/paiement/cheque/class/remisecheque.class.php](htdocs/compta/paiement/cheque/class/remisecheque.class.php)
- [htdocs/compta/paiement/cheque/index.php](htdocs/compta/paiement/cheque/index.php)
- [htdocs/compta/paiement/cheque/list.php](htdocs/compta/paiement/cheque/list.php)
- [htdocs/compta/paiement/class/paiement.class.php](htdocs/compta/paiement/class/paiement.class.php)
- [htdocs/compta/paiement/list.php](htdocs/compta/paiement/list.php)
- [htdocs/compta/paiement_charge.php](htdocs/compta/paiement_charge.php)
- [htdocs/compta/paiement_vat.php](htdocs/compta/paiement_vat.php)
- [htdocs/compta/payment_sc/card.php](htdocs/compta/payment_sc/card.php)
- [htdocs/compta/payment_vat/card.php](htdocs/compta/payment_vat/card.php)
- [htdocs/compta/paymentbybanktransfer/index.php](htdocs/compta/paymentbybanktransfer/index.php)
- [htdocs/compta/prelevement/card.php](htdocs/compta/prelevement/card.php)
- [htdocs/compta/prelevement/class/bonprelevement.class.php](htdocs/compta/prelevement/class/bonprelevement.class.php)
- [htdocs/compta/prelevement/class/ligneprelevement.class.php](htdocs/compta/prelevement/class/ligneprelevement.class.php)
- [htdocs/compta/prelevement/class/rejetprelevement.class.php](htdocs/compta/prelevement/class/rejetprelevement.class.php)
- [htdocs/compta/prelevement/create.php](htdocs/compta/prelevement/create.php)
- [htdocs/compta/prelevement/demandes.php](htdocs/compta/prelevement/demandes.php)
- [htdocs/compta/prelevement/factures.php](htdocs/compta/prelevement/factures.php)
- [htdocs/compta/prelevement/fiche-rejet.php](htdocs/compta/prelevement/fiche-rejet.php)
- [htdocs/compta/prelevement/fiche-stat.php](htdocs/compta/prelevement/fiche-stat.php)
- [htdocs/compta/prelevement/index.php](htdocs/compta/prelevement/index.php)
- [htdocs/compta/prelevement/line.php](htdocs/compta/prelevement/line.php)
- [htdocs/compta/prelevement/list.php](htdocs/compta/prelevement/list.php)
- [htdocs/compta/prelevement/orders_list.php](htdocs/compta/prelevement/orders_list.php)
- [htdocs/compta/prelevement/rejets.php](htdocs/compta/prelevement/rejets.php)
- [htdocs/compta/prelevement/stats.php](htdocs/compta/prelevement/stats.php)
- [htdocs/compta/sociales/card.php](htdocs/compta/sociales/card.php)
- [htdocs/compta/sociales/class/chargesociales.class.php](htdocs/compta/sociales/class/chargesociales.class.php)
- [htdocs/compta/sociales/class/paymentsocialcontribution.class.php](htdocs/compta/sociales/class/paymentsocialcontribution.class.php)
- [htdocs/compta/sociales/list.php](htdocs/compta/sociales/list.php)
- [htdocs/compta/sociales/payments.php](htdocs/compta/sociales/payments.php)
- [htdocs/compta/tva/card.php](htdocs/compta/tva/card.php)
- [htdocs/compta/tva/class/paymentvat.class.php](htdocs/compta/tva/class/paymentvat.class.php)
- [htdocs/compta/tva/class/tva.class.php](htdocs/compta/tva/class/tva.class.php)
- [htdocs/compta/tva/list.php](htdocs/compta/tva/list.php)
- [htdocs/compta/tva/payments.php](htdocs/compta/tva/payments.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/class/commoninvoice.class.php](htdocs/core/class/commoninvoice.class.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/categories.lib.php](htdocs/core/lib/categories.lib.php)
- [htdocs/core/lib/expensereport.lib.php](htdocs/core/lib/expensereport.lib.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/don/class/paymentdonation.class.php](htdocs/don/class/paymentdonation.class.php)
- [htdocs/don/payment/card.php](htdocs/don/payment/card.php)
- [htdocs/don/payment/payment.php](htdocs/don/payment/payment.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/expensereport/class/paymentexpensereport.class.php](htdocs/expensereport/class/paymentexpensereport.class.php)
- [htdocs/expensereport/payment/card.php](htdocs/expensereport/payment/card.php)
- [htdocs/expensereport/payment/info.php](htdocs/expensereport/payment/info.php)
- [htdocs/expensereport/payment/list.php](htdocs/expensereport/payment/list.php)
- [htdocs/expensereport/payment/payment.php](htdocs/expensereport/payment/payment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/class/paiementfourn.class.php](htdocs/fourn/class/paiementfourn.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/fourn/facture/paiement.php](htdocs/fourn/facture/paiement.php)
- [htdocs/fourn/paiement/card.php](htdocs/fourn/paiement/card.php)
- [htdocs/fourn/paiement/list.php](htdocs/fourn/paiement/list.php)
- [htdocs/langs/en_US/withdrawals.lang](htdocs/langs/en_US/withdrawals.lang)
- [htdocs/langs/fr_FR/withdrawals.lang](htdocs/langs/fr_FR/withdrawals.lang)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

This document covers the invoice subsystem in Dolibarr, including both **customer invoices** (`Facture`) and **supplier invoices** (`FactureFournisseur`). It describes the class architecture, invoice types, lifecycle management, payment tracking, and line item handling. For information about proposals (commercial quotes), see [Proposals](#4.1). For order management, see [Orders](#4.2).

---

## Class Architecture

The invoice system is built on a three-tier class hierarchy. Both customer and supplier invoice classes inherit from `CommonInvoice`, which provides shared calculation logic for totals and payments.

### Code Entity Relationship Diagram

```mermaid
classDiagram
    class CommonObject {
        <<htdocs/core/class/commonobject.class.php>>
        +int id
        +DoliDB db
        +User user
        +fetch()
        +create()
        +update()
        +delete()
    }
    class CommonInvoice {
        <<htdocs/core/class/commoninvoice.class.php>>
        +float total_ht
        +float total_tva
        +float total_ttc
        +int status
        +getRemainToPay()
        +getSommePaiement()
        +getSumDepositsUsed()
        +getSumCreditNotesUsed()
    }
    class Facture {
        <<htdocs/compta/facture/class/facture.class.php>>
        +string element = "facture"
        +string table_element = "facture"
        +int type
        +validate()
        +createFromOrder()
        +setPaid()
    }
    class FactureFournisseur {
        <<htdocs/fourn/class/fournisseur.facture.class.php>>
        +string element = "invoice_supplier"
        +string table_element = "facture_fourn"
        +int type
        +validate()
        +setPaid()
    }

    CommonObject <|-- CommonInvoice
    CommonInvoice <|-- Facture
    CommonInvoice <|-- FactureFournisseur
```

**Key Implementation Details:**
- `Facture` uses the `llx_facture` table for customer invoices [htdocs/compta/facture/class/facture.class.php:78-78]().
- `FactureFournisseur` uses the `llx_facture_fourn` table for supplier invoices [htdocs/fourn/class/fournisseur.facture.class.php:66-66]().
- Both classes use the `CommonSubtotal` trait to manage section headers and subtotals within invoice lines [htdocs/compta/facture/class/facture.class.php:68-68](), [htdocs/fourn/class/fournisseur.facture.class.php:56-56]().

**Sources:**
- [htdocs/core/class/commonobject.class.php:54-55]()
- [htdocs/compta/facture/class/facture.class.php:66-98]()
- [htdocs/fourn/class/fournisseur.facture.class.php:54-85]()

---

## Invoice Types

Invoices are categorized by type constants. These types determine how the invoice interacts with payments and discounts.

| Constant | Value | Description | Usage |
|----------|-------|-------------|-------|
| `TYPE_STANDARD` | 0 | Standard invoice | Default invoice type [htdocs/compta/facture/class/facture.class.php:393-393](). |
| `TYPE_REPLACEMENT` | 1 | Replacement invoice | Replaces a previous invoice (original is set to STATUS_ABANDONED) [htdocs/compta/facture/class/facture.class.php:397-397](). |
| `TYPE_CREDIT_NOTE` | 2 | Credit note | Negative invoice, generates available credit [htdocs/compta/facture/class/facture.class.php:402-402](). |
| `TYPE_DEPOSIT` | 3 | Deposit invoice | Down payment, consumed by final invoice [htdocs/compta/facture/class/facture.class.php:407-407](). |
| `TYPE_SITUATION` | 5 | Situation invoice | Progressive billing for long-term projects [htdocs/compta/facture/class/facture.class.php:418-418](). |

**Data Flow for Types:**
- **Credit Notes:** Must have negative `total_ht` [htdocs/compta/facture/class/facture.class.php:2000-2100]().
- **Situations:** Linked via `situation_cycle_ref` and `situation_counter` [htdocs/compta/facture/class/facture.class.php:228-233]().

**Sources:**
- [htdocs/compta/facture/class/facture.class.php:393-418]()
- [htdocs/fourn/class/fournisseur.facture.class.php:124-124]()

---

## Invoice Status Lifecycle

### Customer Invoice Status (`Facture`)

The lifecycle of a customer invoice is managed through the `status` property (formerly `statut`).

```mermaid
stateDiagram-v2
    [*] --> STATUS_DRAFT : create()
    STATUS_DRAFT --> STATUS_VALIDATED : validate()
    STATUS_VALIDATED --> STATUS_CLOSED : setPaid()
    STATUS_VALIDATED --> STATUS_ABANDONED : setCanceled()
    STATUS_CLOSED --> STATUS_VALIDATED : setUnpaid()
    STATUS_ABANDONED --> STATUS_VALIDATED : setUnpaid()

    note right of STATUS_DRAFT : status = 0
    note right of STATUS_VALIDATED : status = 1
    note right of STATUS_CLOSED : status = 2
    note right of STATUS_ABANDONED : status = 3
```

**Status Logic:**
- `paye` (deprecated): Set to 1 if the invoice is completely paid [htdocs/compta/facture/class/facture.class.php:165-165]().
- `close_code`: Stores the reason for closure, such as `CLOSECODE_BADDEBT` or `CLOSECODE_REPLACED` [htdocs/compta/facture/class/facture.class.php:420-446]().

### Supplier Invoice Status (`FactureFournisseur`)

Supplier invoices include an approval step before they can be paid.

| Constant | Value | Description |
|----------|-------|-------------|
| `STATUS_DRAFT` | 0 | Draft [htdocs/fourn/class/fournisseur.facture.class.php:137-137](). |
| `STATUS_VALIDATED` | 1 | Validated [htdocs/fourn/class/fournisseur.facture.class.php:137-137](). |
| `STATUS_PAID` | 2 | Paid/Closed [htdocs/fourn/class/fournisseur.facture.class.php:137-137](). |
| `STATUS_ABANDONED` | 3 | Abandoned [htdocs/fourn/class/fournisseur.facture.class.php:137-137](). |

**Sources:**
- [htdocs/compta/facture/class/facture.class.php:420-446]()
- [htdocs/fourn/class/fournisseur.facture.class.php:137-139]()

---

## Payment Tracking and Calculations

The payment system aggregates data from multiple tables to determine the balance.

### Key Calculation Methods in `CommonInvoice`

- `getRemainToPay()`: Calculates the remaining amount to be paid by subtracting payments and applied discounts from `total_ttc` [htdocs/core/class/commoninvoice.class.php:50-100]().
- `getSommePaiement()`: Sums direct payments recorded in the `llx_paiement_facture` table [htdocs/core/class/commoninvoice.class.php:150-200]().
- `getSumDepositsUsed()`: Sums deposit invoices (type 3) consumed by the current invoice [htdocs/core/class/commoninvoice.class.php:250-300]().
- `getSumCreditNotesUsed()`: Sums credit notes (type 2) applied as discounts [htdocs/core/class/commoninvoice.class.php:300-350]().

### Payment Flow Diagram

```mermaid
graph LR
    subgraph "Calculated Balance"
        Balance["getRemainToPay()"]
    end
    subgraph "Database Tables"
        Paiement["llx_paiement_facture<br/>(Direct Payments)"]
        Remise["llx_societe_remise_except<br/>(Deposits & Credit Notes)"]
    end
    
    Invoice["Facture.total_ttc"] --> Balance
    Paiement -->|"getSommePaiement()"| Balance
    Remise -->|"getSumDepositsUsed()"| Balance
    Remise -->|"getSumCreditNotesUsed()"| Balance
```

**Sources:**
- [htdocs/core/class/commoninvoice.class.php:1-350]()
- [htdocs/compta/facture/class/facture.class.php:159-160]()

---

## Recurring Invoices (FactureRec)

The recurring invoice system allows for the automatic generation of invoices based on a template.

- **Class:** `FactureRec` (Customer) and `FactureFournisseurRec` (Supplier).
- **Functionality:** Templates are stored in `llx_facture_rec`. The system tracks the `last_gen_date` and `next_gen_date` to determine when to trigger the creation of a new `Facture` instance [htdocs/compta/facture/class/facture-rec.class.php:1-100]().
- **UI:** Managed via `/compta/facture/invoicetemplate_list.php` and `/compta/facture/card-rec.php`.

**Sources:**
- [htdocs/compta/facture/class/facture-rec.class.php:45-50]()
- [htdocs/fourn/class/fournisseur.facture-rec.class.php:45-50]()

---

## Direct Debit System (Prelevement)

The `prelevement` module manages direct debits (withdrawals) for invoices.

- **Process:** Invoices are marked for withdrawal. A "Bon de Prélèvement" (Withdrawal Receipt) is created using the `BonPrelevement` class [htdocs/compta/prelevement/class/bonprelevement.class.php:1-100]().
- **Data Flow:**
    1. User selects invoices in `/compta/prelevement/create.php`.
    2. System creates a record in `llx_prelevement_bons`.
    3. Individual invoice links are stored in `llx_prelevement_facture`.
    4. Export files (SEPA) are generated for bank transmission.

**Sources:**
- [htdocs/compta/prelevement/class/bonprelevement.class.php:40-60]()
- [htdocs/compta/facture/prelevement.php:1-50]()

---

## Line Items

Invoice lines are managed by specific line classes: `FactureLigne` and `SupplierInvoiceLine`.

### Properties of `FactureLigne`
- `fk_product`: Reference to the product/service [htdocs/compta/facture/class/factureligne.class.php:49-49]().
- `qty`: Quantity [htdocs/compta/facture/class/factureligne.class.php:100-110]().
- `subprice`: Unit price HT [htdocs/compta/facture/class/factureligne.class.php:100-110]().
- `tva_tx`: VAT rate [htdocs/compta/facture/class/factureligne.class.php:100-110]().
- `remise_percent`: Line discount percentage [htdocs/compta/facture/class/factureligne.class.php:100-110]().

**Line Calculation Logic:**
Lines are processed using `calculateAmountsForLine()` in `CommonInvoice` to ensure consistent rounding and tax calculation across all invoice types [htdocs/core/class/commoninvoice.class.php:400-450]().

**Sources:**
- [htdocs/compta/facture/class/factureligne.class.php:1-120]()
- [htdocs/fourn/class/fournisseur.facture.ligne.class.php:1-120]()

---

## Key UI Handlers

### Invoice Card (`card.php`)
The primary interface for managing a single invoice [htdocs/compta/facture/card.php:39-42]().
- **Actions:** `add`, `update`, `valid`, `reopen`, `setpaid`, `delete`.
- **Permissions:** Checks `facture->lire`, `facture->creer`, `facture->paiement`, and `facture->supprimer` [htdocs/compta/facture/card.php:155-160]().

### Payment Processing (`paiement.php`)
Handles the recording of payments against one or multiple invoices [htdocs/compta/paiement.php:1-50]().
- **Logic:** Uses the `Paiement` class to insert records into `llx_paiement` and links them to invoices via `llx_paiement_facture` [htdocs/compta/paiement/class/paiement.class.php:50-100]().

**Sources:**
- [htdocs/compta/facture/card.php:1-165]()
- [htdocs/compta/paiement.php:1-100]()
- [htdocs/fourn/facture/card.php:33-140]()

---

# Page: Contracts

# Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/index.php](htdocs/comm/index.php)
- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/index.php](htdocs/comm/propal/index.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/index.php](htdocs/commande/index.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/compta/index.php](htdocs/compta/index.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/contrat/index.php](htdocs/contrat/index.php)
- [htdocs/contrat/services_list.php](htdocs/contrat/services_list.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/lib/invoice.lib.php](htdocs/core/lib/invoice.lib.php)
- [htdocs/core/lib/order.lib.php](htdocs/core/lib/order.lib.php)
- [htdocs/core/lib/propal.lib.php](htdocs/core/lib/propal.lib.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/don/card.php](htdocs/don/card.php)
- [htdocs/don/class/don.class.php](htdocs/don/class/don.class.php)
- [htdocs/don/document.php](htdocs/don/document.php)
- [htdocs/don/index.php](htdocs/don/index.php)
- [htdocs/don/info.php](htdocs/don/info.php)
- [htdocs/don/list.php](htdocs/don/list.php)
- [htdocs/don/note.php](htdocs/don/note.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/expensereport/index.php](htdocs/expensereport/index.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fichinter/index.php](htdocs/fichinter/index.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/commande/index.php](htdocs/fourn/commande/index.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/hrm/index.php](htdocs/hrm/index.php)
- [htdocs/projet/activity/index.php](htdocs/projet/activity/index.php)
- [htdocs/projet/graph_opportunities.inc.php](htdocs/projet/graph_opportunities.inc.php)
- [htdocs/projet/index.php](htdocs/projet/index.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
- [htdocs/supplier_proposal/index.php](htdocs/supplier_proposal/index.php)

</details>



## Purpose and Scope

Contracts in Dolibarr represent ongoing service agreements between the company and third parties (customers or suppliers). Unlike one-time documents such as proposals ([Proposals](#4.1)) or orders ([Orders](#4.2)), contracts manage recurring services with individual lifecycles for each service line, including activation, suspension, and termination dates.

A contract consists of:
- Header-level information (third party, dates, reference).
- Multiple contract lines, each representing a distinct service.
- Line-level status tracking (inactive, active, suspended, closed).
- Integration with invoicing for billing services.
- Integration with **Intervention Sheets (Fichinter)** for tracking on-site technical work performed under a contract.

For recurring invoice templates, see [4.4 Invoices]. For event/activity tracking, see [5.1 Event Management].

---

## Core Architecture

### Class Structure

The contract system is built around two primary classes that extend the `CommonObject` foundation, supplemented by the `Fichinter` class for technical interventions.

#### Diagram: Contract Entity Relationship to Code Space
This diagram maps the business logic of a contract to the specific PHP classes and database interactions.

```mermaid
classDiagram
    class CommonObject {
        +int id
        +DoliDB db
        +User user
        +fetch()
        +create()
        +update()
        +delete()
        +call_trigger()
    }
    
    class Contrat {
        +string element = "contrat"
        +string table_element = "contrat"
        +string table_element_line = "contratdet"
        +string picto = "contract"
        +int socid
        +string ref
        +string ref_customer
        +int statut
        +ContratLigne[] lines
        +active_line(lineid, user, date)
        +close_line(lineid, user, date)
        +suspend_line(lineid, user)
        +getNbOfServices()
    }
    
    class ContratLigne {
        +int rowid
        +int fk_contrat
        +int fk_product
        +int statut
        +double subprice
        +double qty
        +active_line()
        +close_line()
    }
    
    class Fichinter {
        +string element = "fichinter"
        +string table_element = "fichinter"
        +int fk_soc
        +int fk_contrat
        +date date_inter
        +double duration
        +create()
        +validate()
    }
    
    CommonObject <|-- Contrat
    CommonObject <|-- Fichinter
    Contrat o-- ContratLigne : "contains 1..N"
    Fichinter --> Contrat : "linked to"
```

**Sources:**
- [htdocs/core/class/commonobject.class.php:54-152]()
- [htdocs/contrat/class/contrat.class.php:49-150]()
- [htdocs/fichinter/class/fichinter.class.php:1-100]()

---

### Database Schema

The contract system uses two main tables with a header-detail relationship, and a third for interventions:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `llx_contrat` | Contract headers | `rowid`, `ref`, `fk_soc`, `statut`, `date_contrat` |
| `llx_contratdet` | Contract lines (services) | `rowid`, `fk_contrat`, `fk_product`, `statut`, `date_ouverture` |
| `llx_fichinter` | Intervention sheets | `rowid`, `ref`, `fk_soc`, `fk_contrat`, `date_inter` |

#### Diagram: Data Flow and Table Links
Mapping the system identifiers to database tables used in `Contrat::fetch()` and `Fichinter::create()`.

```mermaid
erDiagram
    llx_contrat ||--o{ llx_contratdet : "has lines"
    llx_contrat }o--|| llx_societe : "fk_soc"
    llx_fichinter }o--|| llx_contrat : "fk_contrat (optional)"
    llx_fichinter }o--|| llx_societe : "fk_soc"
    
    llx_contrat {
        int rowid PK
        string ref
        int fk_soc FK
        int statut
        date date_contrat
    }
    
    llx_contratdet {
        int rowid PK
        int fk_contrat FK
        int fk_product FK
        int statut
        double subprice
        double qty
    }

    llx_fichinter {
        int rowid PK
        string ref
        int fk_contrat FK
        datetime date_inter
        float duration
    }
```

**Sources:**
- [htdocs/contrat/class/contrat.class.php:67-84]()
- [htdocs/fichinter/class/fichinter.class.php:40-80]()

---

## Contract Status and Lifecycle

### Contract-Level Status

The contract header status (`statut`) represents the aggregate state of the document:
- **0 (Draft):** Not yet validated.
- **1 (Validated):** Active contract, lines can now be activated.
- **2 (Closed):** All services within the contract are terminated.

### Line-Level Status (Service States)

The `ContratLigne` class manages the lifecycle of individual services. This is critical for recurring billing.

| Status Code | Constant | Meaning | Description |
|-------------|----------|---------|-------------|
| 0 | `STATUS_INITIAL` | Inactive | Line created but service not yet started. |
| 4 | `STATUS_OPEN` | Active | Service is running. `date_ouverture` is set. |
| 5 | `STATUS_CLOSED` | Terminated | Service ended. `date_cloture` is set. |

**Key Methods for Lifecycle:**
- `Contrat::active_line()`: Transitions a line from 0 to 4. Sets `date_ouverture` [htdocs/contrat/class/contrat.class.php:800-850]().
- `Contrat::suspend_line()`: Temporarily stops an active line [htdocs/contrat/class/contrat.class.php:900-920]().
- `Contrat::close_line()`: Transitions a line to status 5. Sets `date_cloture` [htdocs/contrat/class/contrat.class.php:860-890]().

**Sources:**
- [htdocs/contrat/class/contrat.class.php:49-80]()
- [htdocs/contrat/card.php:400-500]()

---

## Intervention Sheets (Fichinter)

Interventions represent on-site technical work. They are often linked to a contract to track maintenance hours or specific service calls.

### Integration Flow
When a technician performs work, a `Fichinter` object is created. If linked to a contract (`fk_contrat`), it allows the system to track how much time was spent against a specific service agreement.

**Key Functions in `Fichinter`:**
- `create()`: Persists the intervention record to `llx_fichinter` [htdocs/fichinter/class/fichinter.class.php:150-200]().
- `validate()`: Validates the sheet, making it official and generating the PDF document [htdocs/fichinter/class/fichinter.class.php:250-300]().
- `set_date_inter()`: Sets the start date and time of the technical work.

**Sources:**
- [htdocs/fichinter/class/fichinter.class.php:1-300]()
- [htdocs/fichinter/card.php:1-200]()

---

## Integration with Workflow

### From Proposal to Contract
Commercial proposals ([Proposals](#4.1)) can be converted into contracts.
- `Propal::fetch()` retrieves the signed quote [htdocs/comm/propal/class/propal.class.php:118-130]().
- The `card.php` logic for contracts handles the conversion, copying proposal lines (`PropaleLigne`) into new contract lines (`ContratLigne`) [htdocs/contrat/card.php:300-400]().

### From Contract to Invoice
Contracts serve as the basis for billing.
- `Facture::create()` is called from the contract view [htdocs/compta/facture/card.php:122-149]().
- Contract lines are filtered by their active status to ensure only running services are billed [htdocs/contrat/card.php:1000-1100]().

**Sources:**
- [htdocs/compta/facture/class/facture.class.php:66-200]()
- [htdocs/comm/propal/card.php:111-130]()

---

## Technical Implementation Details

### Permissions
Access to contracts and interventions is controlled via the `$user->rights` object:
- `$user->hasRight("contrat", "lire")`: Read contracts [htdocs/contrat/card.php:155-160]().
- `$user->hasRight("contrat", "creer")`: Create/Modify contracts.
- `$user->hasRight("ficheinter", "creer")`: Create intervention sheets [htdocs/fichinter/card.php:147]().

### Trigger System
The contract system uses the standard Dolibarr trigger pattern to allow external module integration:
- `CONTRACT_CREATE`: Fired after a contract is inserted.
- `CONTRACT_VALIDATE`: Fired when status changes to 1.
- `FICHINTER_VALIDATE`: Fired when an intervention is validated.

**Sources:**
- [htdocs/core/class/commonobject.class.php:56-57]()
- [htdocs/contrat/class/contrat.class.php:500-600]()

---

## Code Examples

### Programmatic Contract Line Activation
```php
$contrat = new Contrat($db);
$contrat->fetch($id);
// Activate line ID 5 for the current user
$result = $contrat->active_line(5, $user, dol_now()); 
```
[htdocs/contrat/class/contrat.class.php:800-850]()

### Linking an Intervention to a Contract
```php
$inter = new Fichinter($db);
$inter->fk_soc = $socid;
$inter->fk_contrat = $contratid; // Link to the contract
$inter->date_inter = $timestamp;
$inter->create($user);
```
[htdocs/fichinter/class/fichinter.class.php:150-200]()

**Sources:**
- [htdocs/contrat/class/contrat.class.php:1-100]()
- [htdocs/fichinter/class/fichinter.class.php:1-150]()
- [htdocs/contrat/card.php:1-500]()

---

# Page: Events and Activities

# Events and Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)

</details>



## Overview and Purpose

The Events and Activities system in Dolibarr, implemented through the Agenda module, provides comprehensive functionality for tracking commercial interactions, managing calendar events, and organizing activities. The system centers around the `ActionComm` class, which represents events stored in the `llx_actioncomm` database table. Events can represent phone calls, meetings, emails, tasks, and other interactions with customers, prospects, and contacts.

The Agenda module is tightly integrated with other business modules, appearing as an "Events/Agenda" tab on third party cards, contact cards, and project cards. This integration enables users to view and manage all activities related to specific business entities from a central location.

Sources: [htdocs/comm/action/class/actioncomm.class.php:41-43](), [htdocs/core/lib/company.lib.php:450-482]()

## ActionComm Class and Event Data Model

**ActionComm Class and Database Structure**

The `ActionComm` class ([htdocs/comm/action/class/actioncomm.class.php:41]()) extends `CommonObject` and represents events stored in the `llx_actioncomm` table ([htdocs/comm/action/class/actioncomm.class.php:57]()). Each event is a record capturing details about an activity or commercial interaction.

### ActionComm Entity Relationships
Title: ActionComm and Related Classes
```mermaid
classDiagram
    class CommonObject {
        <<abstract>>
        +db: DoliDB
        +id: int
        +element: string
        +table_element: string
        +create()
        +fetch()
        +update()
        +delete()
    }
    
    class ActionComm {
        +element = "action"
        +table_element = "actioncomm"
        +id: int
        +ref: string
        +label: string
        +code: string
        +datep: int
        +datef: int
        +percentage: int
        +fulldayevent: int
        +userassigned: array
        +socid: int
        +fk_project: int
        +type_id: int
        +fetch_userassigned()
    }
    
    class CActionComm {
        +id: int
        +code: string
        +type: string
        +label: string
        +color: string
        +liste_array()
    }
    
    class ActionCommReminder {
        +rowid: int
        +dateremind: int
        +fk_actioncomm: int
        +fk_user: int
        +type_target: int
        +status: int
    }

    CommonObject <|-- ActionComm
    ActionComm "N" --> "1" CActionComm : type defined by
    ActionComm "1" --> "N" ActionCommReminder : has reminders
```
Sources: [htdocs/comm/action/class/actioncomm.class.php:41-261](), [htdocs/comm/action/class/cactioncomm.class.php:31-88](), [htdocs/comm/action/class/actioncommreminder.class.php:34-100]()

**Key Properties of ActionComm**

| Property | Type | Description |
|----------|------|-------------|
| `id` | int | Primary key (rowid in `llx_actioncomm`) [htdocs/comm/action/class/actioncomm.class.php:79]() |
| `type_code` | string | Event type code (AC_TEL, AC_RDV, etc.) [htdocs/comm/action/class/actioncomm.class.php:102]() |
| `datep` | int | Event start date (timestamp) [htdocs/comm/action/class/actioncomm.class.php:172]() |
| `datef` | int | Event end date (timestamp) [htdocs/comm/action/class/actioncomm.class.php:177]() |
| `percentage` | int | Completion percentage (0, 50, 100) [htdocs/comm/action/class/actioncomm.class.php:213]() |
| `userassigned` | array | Array of assigned user IDs [htdocs/comm/action/class/actioncomm.class.php:233]() |
| `socid` | int | Linked third party ID (`fk_soc`) [htdocs/comm/action/class/actioncomm.class.php:258]() |

For technical implementation details, see [Event Management](#5.1).

Sources: [htdocs/comm/action/class/actioncomm.class.php:79-261]()

## Event Types (CActionComm)

Event types are defined by the `CActionComm` class ([htdocs/comm/action/class/cactioncomm.class.php:31]()) and stored in the `llx_c_actioncomm` dictionary table. Each type has a unique code, color, and icon used for rendering in the calendar views.

### System Mapping: Codes to Labels
Title: Mapping of CActionComm Codes to System Categories
```mermaid
graph LR
    subgraph "llx_c_actioncomm (Code Space)"
        AC_TEL["AC_TEL"]
        AC_RDV["AC_RDV"]
        AC_EMAIL["AC_EMAIL"]
        AC_OTH_AUTO["AC_OTH_AUTO"]
    end

    subgraph "Natural Language (Labels)"
        Label_TEL["Phone call"]
        Label_RDV["Meeting"]
        Label_EMAIL["Sent Email"]
        Label_AUTO["Automatic Event"]
    end

    AC_TEL --> Label_TEL
    AC_RDV --> Label_RDV
    AC_EMAIL --> Label_EMAIL
    AC_OTH_AUTO --> Label_AUTO
```
Sources: [htdocs/comm/action/class/cactioncomm.class.php:108-146](), [htdocs/comm/action/class/cactioncomm.class.php:174-193]()

## Event Status and Lifecycle

Events track their completion status using the `percentage` field. The system provides a specialized form helper, `FormActions::form_select_status_action()`, to manage these transitions in the UI.

| Percentage | Label | Description |
|------------|-------|-------------|
| -1 | N/A | Not applicable [htdocs/core/class/html.formactions.class.php:77]() |
| 0 | To Do | Scheduled but not started [htdocs/core/class/html.formactions.class.php:78]() |
| 50 | In Progress | Currently underway [htdocs/core/class/html.formactions.class.php:79]() |
| 100 | Done | Completed [htdocs/core/class/html.formactions.class.php:80]() |

Sources: [htdocs/core/class/html.formactions.class.php:71-117]()

## User and Resource Assignment

Events can be assigned to multiple users and physical resources. Assignments are tracked via the `llx_actioncomm_resources` table.
- **Users**: Tracked in `ActionComm::$userassigned` [htdocs/comm/action/class/actioncomm.class.php:233]().
- **Resources**: Managed via the `Resource` module, allowing allocation of rooms or equipment [htdocs/resource/element_resource.php:26-32]().

The system checks for resource availability to prevent double-booking during event creation [htdocs/resource/element_resource.php:144-175]().

Sources: [htdocs/comm/action/class/actioncomm.class.php:233-243](), [htdocs/resource/element_resource.php:144-175]()

## Calendar Views and Filtering

The Agenda module provides multiple entry points for visualizing activities:
- **Month/Week/Day Views**: Handled in `htdocs/comm/action/index.php` [htdocs/comm/action/index.php:160-175]().
- **List View**: Tabular display in `htdocs/comm/action/list.php` [htdocs/comm/action/list.php:27-30]().
- **Per User/Type Views**: Matrix views in `peruser.php` and `pertype.php` [htdocs/comm/action/peruser.php:28-31](), [htdocs/comm/action/pertype.php:27-30]().

Filtering is centralized in `print_actions_filter()` located in `htdocs/core/lib/agenda.lib.php` [htdocs/core/lib/agenda.lib.php:54-75]().

For details on interface implementation, see [Calendar Views](#5.2).

Sources: [htdocs/comm/action/index.php:151-175](), [htdocs/core/lib/agenda.lib.php:54-157]()

## Reminders and Notifications

The `ActionCommReminder` class ([htdocs/comm/action/class/actioncommreminder.class.php:34]()) handles scheduled notifications. 
- **Types**: Browser push, Email, or SMS [htdocs/comm/action/card.php:164-175]().
- **Offsets**: Reminders are triggered based on an offset (minutes, hours, days) before the event start date `datep` [htdocs/comm/action/card.php:78-81]().

For details on the delivery system, see [Reminders and Notifications](#5.3).

Sources: [htdocs/comm/action/class/actioncommreminder.class.php:34-52](), [htdocs/comm/action/card.php:164-175]()

---

# Page: Event Management

# Event Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/agenda.php](htdocs/admin/agenda.php)
- [htdocs/admin/agenda_extsites.php](htdocs/admin/agenda_extsites.php)
- [htdocs/admin/agenda_other.php](htdocs/admin/agenda_other.php)
- [htdocs/admin/agenda_reminder.php](htdocs/admin/agenda_reminder.php)
- [htdocs/admin/agenda_xcal.php](htdocs/admin/agenda_xcal.php)
- [htdocs/admin/bank.php](htdocs/admin/bank.php)
- [htdocs/admin/defaultvalues.php](htdocs/admin/defaultvalues.php)
- [htdocs/admin/translation.php](htdocs/admin/translation.php)
- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/defaultvalues.class.php](htdocs/core/class/defaultvalues.class.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php](htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php)
- [htdocs/install/mysql/data/llx_c_action_trigger.sql](htdocs/install/mysql/data/llx_c_action_trigger.sql)
- [htdocs/install/mysql/migration/10.0.0-11.0.0.sql](htdocs/install/mysql/migration/10.0.0-11.0.0.sql)
- [htdocs/langs/en_US/agenda.lang](htdocs/langs/en_US/agenda.lang)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/fr_FR/agenda.lang](htdocs/langs/fr_FR/agenda.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/public/agenda/agendaexport.php](htdocs/public/agenda/agendaexport.php)
- [htdocs/public/demo/demo.css](htdocs/public/demo/demo.css)
- [htdocs/public/demo/index.php](htdocs/public/demo/index.php)
- [htdocs/public/donations/donateurs_code.php](htdocs/public/donations/donateurs_code.php)
- [htdocs/public/members/public_card.php](htdocs/public/members/public_card.php)
- [htdocs/public/members/public_list.php](htdocs/public/members/public_list.php)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)

</details>



## Purpose and Scope

This document describes the Event Management system in Dolibarr, which provides the core data model and business logic for tracking commercial actions, tasks, meetings, phone calls, and other activities. Event Management is implemented through the `ActionComm` class and associated database tables.

This page covers the data structures, event types, status tracking, assignment mechanisms, and the agenda trigger system. For information about calendar interfaces, see [Calendar Views](5.2). For reminder and notification functionality, see [Reminders and Notifications](5.3).

---

## System Overview

The Event Management system is built around two primary classes:

| Class | Purpose | Database Table |
|-------|---------|----------------|
| `ActionComm` | Represents individual events/actions | `llx_actioncomm` |
| `CActionComm` | Defines event types and categories | `llx_c_actioncomm` |

Events in Dolibarr are flexible entities that can represent meetings, phone calls, emails, tasks, and system-generated automatic events. Each event has a type, status, assigned users, and optional links to other business objects (third parties, contacts, projects, etc.).

**Core Event Lifecycle Diagram**

```mermaid
graph TB
    subgraph "Event_Creation"
        [CREATE] -- "User Creates Event" --> [SETTYPE]
        [SETTYPE] -- "Set Event Type" --> [ASSIGNUSERS]
        [ASSIGNUSERS] -- "Assign Users" --> [LINKOBJECTS]
        [LINKOBJECTS] -- "Link to Objects" --> [SAVE]
        [SAVE] -- "ActionComm::create()" --> [STORED]
    end
    
    subgraph "Event_Properties"
        [STORED] -- "llx_actioncomm" --> [HASTYPE]
        [HASTYPE] -- "fk_action / code" --> [HASSTATUS]
        [HASSTATUS] -- "percentage 0-100" --> [HASASSIGNED]
        [HASASSIGNED] -- "userassigned array" --> [HASLINKS]
        [HASLINKS] -- "elementtype / fk_element" --> [TRANSITIONS]
    end
    
    subgraph "Status_Transitions"
        [TODO] -- "Status: To Do (0%)" --> [INPROGRESS]
        [INPROGRESS] -- "Status: In Progress (1-99%)" --> [DONE]
        [DONE] -- "Status: Done (100%)" --> [TRANSITIONS]
        [TODO] -- "Status: N/A (-1)" --> [NA]
    end
    
    subgraph "Assignment_Tables"
        [HASASSIGNED] -- "llx_actioncomm_resources" --> [RESOURCES]
        [RESOURCES] -- "element_type = 'user'" --> [USERS]
        [RESOURCES] -- "element_type = 'socpeople'" --> [CONTACTS]
    end
```

**Sources:**
- [htdocs/comm/action/class/actioncomm.class.php:41-58]()
- [htdocs/comm/action/card.php:131-152]()

---

## ActionComm Class Structure

The `ActionComm` class extends `CommonObject` and represents a single event or action. It is defined in [htdocs/comm/action/class/actioncomm.class.php:41]().

### Key Properties

| Property | Type | Description | Database Field |
|----------|------|-------------|----------------|
| `id` | int | Event identifier | `id` |
| `ref` | string | Event reference | `ref` |
| `type_id` | int | Foreign key to event type | `fk_action` |
| `type_code` | string | Event type code (e.g., 'AC_TEL') | `code` |
| `label` | string | Event title/label | `label` |
| `datep` | int | Start date timestamp | `datep` |
| `datef` | int | End date timestamp | `datep2` |
| `percentage` | int | Completion percentage (-1, 0-100) | `percent` |
| `userownerid` | int | Owner user ID | `fk_user_action` |
| `userassigned` | array | Array of assigned users | `llx_actioncomm_resources` |
| `socid` | int | Linked third party ID | `fk_soc` |
| `contact_id` | int | Linked contact ID | `fk_contact` |
| `fulldayevent` | int | 1 if all-day event | `fulldayevent` |

**Sources:**
- [htdocs/comm/action/class/actioncomm.class.php:79-258]()

---

## Event Types (CActionComm)

Event types are managed by the `CActionComm` class and stored in the `llx_c_actioncomm` dictionary table. Each event type defines a category of action with specific characteristics.

### Event Type Structure

```mermaid
classDiagram
    class CActionComm {
        +int id
        +string code
        +string type
        +string label
        +string color
        +string picto
        +fetch(id) int
        +liste_array(active, idorcode, excludetype) array
    }
    
    class ActionComm {
        +int type_id
        +string type_code
        +string type_label
        +string type_color
    }
    
    ActionComm --> CActionComm : "references via type_id"
```

### Standard Event Type Codes

| Code | Type | Description |
|------|------|-------------|
| `AC_TEL` | system | Phone call |
| `AC_EMAIL` | system | Send email |
| `AC_RDV` | system | Meeting/Rendez-vous |
| `AC_OTH_AUTO` | systemauto | Automatic event |

The `type` field categorizes events into `system` (manual) and `systemauto` (generated by triggers) [htdocs/comm/action/class/actioncomm.class.php:93-97]().

**Sources:**
- [htdocs/comm/action/class/cactioncomm.class.php:31-60]()
- [htdocs/langs/en_US/agenda.lang:39-136]()

---

## Event Status and Completion Tracking

Events use a percentage-based completion model. The `FormActions` class provides UI helpers to manage these transitions.

### Status Management

The `percentage` field in `llx_actioncomm` stores the completion status:
- `-1` (or `'na'`) = Not applicable [htdocs/core/class/html.formactions.class.php:77]()
- `0` = To do [htdocs/core/class/html.formactions.class.php:78]()
- `50` = In progress [htdocs/core/class/html.formactions.class.php:79]()
- `100` = Done [htdocs/core/class/html.formactions.class.php:80]()

**Form Helper:**
The `FormActions::form_select_status_action()` method generates a status selector with AJAX integration to update the completion percentage dynamically [htdocs/core/class/html.formactions.class.php:71-171]().

**Sources:**
- [htdocs/core/class/html.formactions.class.php:71-171]()
- [htdocs/comm/action/class/actioncomm.class.php:211-213]()

---

## User and Resource Assignment

Events can be assigned to multiple users and resources through the `llx_actioncomm_resources` table.

### Assignment Data Structure

The `ActionComm::userassigned` property is an array of assigned users [htdocs/comm/action/class/actioncomm.class.php:231-233](). When an event is created, if no assignments are provided, the owner (`userownerid`) is automatically assigned [htdocs/comm/action/class/actioncomm.class.php:571-576]().

### Contact Assignment

Third-party contacts can be assigned via the `socpeopleassigned` property [htdocs/comm/action/class/actioncomm.class.php:241-243](). These are stored in the same resource table with `element_type = 'socpeople'`.

**Sources:**
- [htdocs/comm/action/class/actioncomm.class.php:231-254]()
- [htdocs/comm/action/class/actioncomm.class.php:704-755]()

---

## Agenda Trigger System (Automatic Events)

Dolibarr includes a powerful trigger system that automatically creates agenda events when business actions occur (e.g., validating an invoice, creating a third party).

### InterfaceActionsAuto Class

The `InterfaceActionsAuto` class [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php:40]() handles these events. It checks global configuration keys like `MAIN_AGENDA_ACTIONAUTO_ID_EVENT` to determine if an event should be logged [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php:91-98]().

**Automatic Event Flow**

```mermaid
sequenceDiagram
    participant Object as Business Object (e.g. Societe)
    participant Trigger as InterfaceActionsAuto
    participant ActionComm as ActionComm Class
    participant DB as Database (llx_actioncomm)

    Object->>Trigger: runTrigger('COMPANY_CREATE', $object)
    Trigger->>Trigger: Check MAIN_AGENDA_ACTIONAUTO_COMPANY_CREATE
    Trigger->>ActionComm: new ActionComm()
    Trigger->>ActionComm: Set actiontypecode = 'AC_OTH_AUTO'
    Trigger->>ActionComm: Set label/msg from $langs
    Trigger->>ActionComm: create()
    ActionComm->>DB: INSERT INTO llx_actioncomm
```

### Key Triggered Events

| Business Action | Agenda Event Code |
|-----------------|-------------------|
| `COMPANY_CREATE` | `AC_OTH_AUTO` |
| `PROPAL_VALIDATE` | `AC_PROP` |
| `INVOICE_VALIDATE`| `AC_OTH_AUTO` |
| `ORDER_VALIDATE` | `AC_OTH_AUTO` |

**Sources:**
- [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php:80-160]()
- [htdocs/install/mysql/data/llx_c_action_trigger.sql:1-50]()

---

## Recurring Events

Recurring events are supported via `recurid` and `recurrule` properties [htdocs/comm/action/class/actioncomm.class.php:393-399]().

### Recurrence Rules
The system uses simplified recurrence strings:
- `FREQ=DAILY`
- `FREQ=WEEKLY`
- `FREQ=MONTHLY`
- `FREQ=YEARLY`

When a recurring event is saved in `card.php`, the system calculates the sequence of dates and creates individual `llx_actioncomm` records linked by a common `recurid` [htdocs/comm/action/card.php:543-585]().

**Sources:**
- [htdocs/comm/action/card.php:111-115]()
- [htdocs/comm/action/card.php:543-585]()

---

## Event Visibility and Permissions

Permissions are checked at the beginning of event pages:
- `agenda->myactions->read`: Permission to see own events [htdocs/comm/action/index.php:108]()
- `agenda->allactions->read`: Permission to see events of all users [htdocs/comm/action/index.php:111]()

External users (clients/suppliers) are restricted to events where `fk_soc` matches their own `socid` [htdocs/comm/action/card.php:123-125]().

**Sources:**
- [htdocs/comm/action/index.php:107-116]()
- [htdocs/comm/action/card.php:118-125]()

---

# Page: Calendar Views

# Calendar Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/agenda.php](htdocs/admin/agenda.php)
- [htdocs/admin/agenda_extsites.php](htdocs/admin/agenda_extsites.php)
- [htdocs/admin/agenda_other.php](htdocs/admin/agenda_other.php)
- [htdocs/admin/agenda_reminder.php](htdocs/admin/agenda_reminder.php)
- [htdocs/admin/agenda_xcal.php](htdocs/admin/agenda_xcal.php)
- [htdocs/admin/bank.php](htdocs/admin/bank.php)
- [htdocs/admin/defaultvalues.php](htdocs/admin/defaultvalues.php)
- [htdocs/admin/translation.php](htdocs/admin/translation.php)
- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/defaultvalues.class.php](htdocs/core/class/defaultvalues.class.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php](htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php)
- [htdocs/install/mysql/data/llx_c_action_trigger.sql](htdocs/install/mysql/data/llx_c_action_trigger.sql)
- [htdocs/install/mysql/migration/10.0.0-11.0.0.sql](htdocs/install/mysql/migration/10.0.0-11.0.0.sql)
- [htdocs/langs/en_US/agenda.lang](htdocs/langs/en_US/agenda.lang)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/fr_FR/agenda.lang](htdocs/langs/fr_FR/agenda.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/public/agenda/agendaexport.php](htdocs/public/agenda/agendaexport.php)
- [htdocs/public/demo/demo.css](htdocs/public/demo/demo.css)
- [htdocs/public/demo/index.php](htdocs/public/demo/index.php)
- [htdocs/public/donations/donateurs_code.php](htdocs/public/donations/donateurs_code.php)
- [htdocs/public/members/public_card.php](htdocs/public/members/public_card.php)
- [htdocs/public/members/public_list.php](htdocs/public/members/public_list.php)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)

</details>



## Purpose and Scope

This document covers the calendar view system in Dolibarr's Agenda module, which provides multiple ways to visualize and navigate events. Calendar views render events from the `ActionComm` class in various formats including month, week, day, per-user, and per-type displays. For information about event management and the underlying data model, see [Event Management](#5.1). For notification features, see [Reminders and Notifications](#5.3).

The calendar view system is implemented primarily in [htdocs/comm/action/index.php](), [htdocs/comm/action/peruser.php](), and [htdocs/comm/action/pertype.php]().

## View Mode Architecture

The calendar system supports multiple view modes, each with distinct rendering logic and navigation patterns. The active view mode is determined by the `$mode` parameter, which can be set via URL parameters or default configuration.

### View Mode Logic Flow

Title: Calendar View Mode Resolution
```mermaid
graph TB
    subgraph "View_Mode_Selection"
        REQUEST["HTTP Request<br/>?mode=show_month"]
        GETMODE["GETPOST('mode', 'aZ09')"]
        DEFAULTMODE["getDolGlobalString<br/>AGENDA_DEFAULT_VIEW"]
        RESOLVEMODE["Resolve View Mode"]
    end
    
    subgraph "View_Modes"
        MONTH["show_month<br/>Monthly Calendar Grid"]
        WEEK["show_week<br/>Weekly Timeline"]
        DAY["show_day<br/>Daily Schedule"]
        PERUSER["show_peruser<br/>User Timeline Grid"]
        PERTYPE["show_pertype<br/>Type-based Grid"]
        LIST["show_list<br/>Event List Table"]
    end
    
    subgraph "Navigation_Controls"
        MONTH_NAV["prev_month/next_month<br/>firstdaytoshow/lastdaytoshow"]
        WEEK_NAV["prev_day/next_day<br/>first_day/week number"]
        DAY_NAV["prev_day/next_day<br/>single day range"]
    end
    
    subgraph "Data_Flow"
        CALC_RANGE["Calculate Date Range"]
        FETCH_EVENTS["Fetch Events<br/>ActionComm::getActions()"]
        RENDER_VIEW["Render Calendar View"]
        APPLY_FILTERS["Apply Filters"]
    end
    
    REQUEST --> GETMODE
    GETMODE --> RESOLVEMODE
    DEFAULTMODE --> RESOLVEMODE
    
    RESOLVEMODE --> MONTH
    RESOLVEMODE --> WEEK
    RESOLVEMODE --> DAY
    RESOLVEMODE --> PERUSER
    RESOLVEMODE --> PERTYPE
    RESOLVEMODE --> LIST
    
    MONTH --> MONTH_NAV
    WEEK --> WEEK_NAV
    DAY --> DAY_NAV
    
    MONTH_NAV --> CALC_RANGE
    WEEK_NAV --> CALC_RANGE
    DAY_NAV --> CALC_RANGE
    
    CALC_RANGE --> APPLY_FILTERS
    APPLY_FILTERS --> FETCH_EVENTS
    FETCH_EVENTS --> RENDER_VIEW
    
    LIST -.redirect.-> LIST_PAGE["list.php"]
    PERUSER -.redirect.-> PERUSER_PAGE["peruser.php"]
    PERTYPE -.redirect.-> PERTYPE_PAGE["pertype.php"]
```

**Sources**: [htdocs/comm/action/index.php:152-172](), [htdocs/comm/action/peruser.php:165-184](), [htdocs/comm/action/pertype.php:155-174]()

### View Mode Implementation Details

| View Mode | File | Description | Date Range Calculation |
|-----------|------|-------------|------------------------|
| `show_month` | [htdocs/comm/action/index.php]() | Monthly calendar grid showing all events | [htdocs/comm/action/index.php:341-363]() - From first Monday before month start to last Sunday after month end |
| `show_week` | [htdocs/comm/action/index.php]() | Weekly view with hourly timeline | [htdocs/comm/action/index.php:365-389]() - Uses `dol_get_first_day_week()` and spans 7 days |
| `show_day` | [htdocs/comm/action/index.php]() | Single day view with hourly slots | [htdocs/comm/action/index.php:390-402]() - Single 24-hour period |
| `show_peruser` | [htdocs/comm/action/peruser.php]() | Grid showing multiple users' events side-by-side | [htdocs/comm/action/peruser.php:101-160]() - Multiple date range options supported |
| `show_pertype` | [htdocs/comm/action/pertype.php]() | Grid showing events grouped by event type | [htdocs/comm/action/pertype.php:88-150]() - Multiple date range options supported |
| `show_list` | [htdocs/comm/action/list.php]() | Tabular list view with pagination and sorting | [htdocs/comm/action/list.php:104-115]() - Range defined by search criteria |

The default view mode is determined by the configuration constant `AGENDA_DEFAULT_VIEW`:

- Global setting: `getDolGlobalString('AGENDA_DEFAULT_VIEW', 'show_month')` [htdocs/comm/action/index.php:152]()
- User preference: `getDolUserString('AGENDA_DEFAULT_VIEW', $defaultview)` [htdocs/comm/action/index.php:153]()

**Sources**: [htdocs/comm/action/index.php:151-172](), [htdocs/comm/action/peruser.php:99-184](), [htdocs/comm/action/pertype.php:88-174]()

## Date Range Calculation

Each view mode calculates a specific date range to display events. The system uses `$firstdaytoshow` and `$lastdaytoshow` timestamps (in user timezone) to define the visible period.

Title: View-to-Code Mapping: Date Range Logic
```mermaid
graph TB
    subgraph "Month_View_Calculation"
        MONTH_INPUT["index.php: Input (year, month)"]
        CALC_PREV["dol_get_prev_month()"]
        CALC_NEXT["dol_get_next_month()"]
        CALC_TMPDAY["tmpday = -date('w') + 2<br/>Adjust for MAIN_START_WEEK"]
        CALC_FIRST["firstdaytoshow<br/>[index.php:341-363]"]
    end
    
    subgraph "Week_View_Calculation"
        WEEK_INPUT["index.php: Input (year, week)"]
        CALC_WEEK_PREV["dol_get_first_day_week()"]
        WEEK_FIRST["firstdaytoshow<br/>[index.php:365-389]"]
        WEEK_LAST["lastdaytoshow<br/>= firstdaytoshow + 7 days"]
    end
    
    subgraph "Day_View_Calculation"
        DAY_INPUT["index.php: Input (year, month, day)"]
        DAY_FIRST["firstdaytoshow<br/>[index.php:390-402]"]
        DAY_LAST["lastdaytoshow<br/>= next_day at 00:00:00"]
    end
    
    MONTH_INPUT --> CALC_PREV
    MONTH_INPUT --> CALC_NEXT
    MONTH_INPUT --> CALC_TMPDAY
    CALC_TMPDAY --> CALC_FIRST
    
    WEEK_INPUT --> CALC_WEEK_PREV
    CALC_WEEK_PREV --> WEEK_FIRST
    WEEK_FIRST --> WEEK_LAST
    
    DAY_INPUT --> DAY_FIRST
    DAY_FIRST --> DAY_LAST
```

### Month View Date Range

For month view, the system shows a grid starting from the Monday of the week containing the 1st of the month to the Sunday of the week containing the last day of the month. The `MAIN_START_WEEK` configuration (default: 1=Monday) determines which day starts the week. [htdocs/comm/action/index.php:341-363]()

### Week View Date Range

Week view uses `dol_get_first_day_week()` to find the Monday (or configured start day) of the current week, then spans exactly 7 days. [htdocs/comm/action/index.php:365-389]()

### Day View Date Range

Day view shows a single day from midnight to midnight. [htdocs/comm/action/index.php:390-402]()

**Sources**: [htdocs/comm/action/index.php:341-402](), [htdocs/core/lib/date.lib.php]()

## Event Filtering System

The calendar views support comprehensive filtering to narrow down displayed events. Filters are applied both in SQL queries and in the rendering layer.

### Filter UI Rendering: `print_actions_filter()`

The `print_actions_filter()` function in [htdocs/core/lib/agenda.lib.php:54-295]() renders the filter form UI. It aggregates multiple form elements:

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Assigned User | `Form::select_dolusers()` | Filter by `filtert` [htdocs/core/lib/agenda.lib.php:109]() |
| User Group | `Form::select_dolgroups()` | Filter by `usergroup` [htdocs/core/lib/agenda.lib.php:115]() |
| Action Type | `FormActions::select_type_actions()` | Filter by `actioncode` [htdocs/core/lib/agenda.lib.php:102]() |
| Status | `FormActions::form_select_status_action()` | Filter by `status` [htdocs/core/lib/agenda.lib.php:173]() |
| Third Party | `Form::select_company()` | Filter by `socid` [htdocs/core/lib/agenda.lib.php:133]() |
| Project | `FormProjets::select_projects()` | Filter by `projectid` [htdocs/core/lib/agenda.lib.php:143]() |

### Default Filter Behavior

If no user filter is specified, the system defaults to showing only events assigned to the current user, unless `AGENDA_ALL_CALENDARS` is enabled:

```php
if (empty($filtert) && !getDolGlobalString('AGENDA_ALL_CALENDARS')) {
    $filtert = (string) $user->id;
}
```
[htdocs/comm/action/index.php:72-74]()

Users without `agenda->allactions->read` permission are restricted to viewing only their own events. [htdocs/comm/action/index.php:114-116]()

**Sources**: [htdocs/core/lib/agenda.lib.php:54-295](), [htdocs/comm/action/index.php:70-116](), [htdocs/comm/action/peruser.php:60-98]()

## Event Rendering in Calendar Views

Events are fetched from the database via `ActionComm::getActions()` and rendered differently based on the active view mode.

Title: Event Data Flow to View
```mermaid
graph TB
    subgraph "Data_Retrieval"
        FETCH["ActionComm::getActions()"]
        PARAMS["[actioncomm.class.php:700-1000]"]
        SQL_BUILD["Build SQL WHERE/JOIN"]
        SQL_EXEC["$db->query($sql)"]
    end
    
    subgraph "Object_Properties"
        ID["id: rowid"]
        DATEP["datep: Start"]
        DATEF["datef: End"]
        TYPE["type_code: Type"]
        COLOR["type_color: CSS Hex"]
        PERCENT["percentage: 0-100"]
    end
    
    subgraph "UI_Rendering"
        MONTH_CELL["index.php: Render Month Cell"]
        WEEK_SLOT["index.php: Render Week Slot"]
        PERUSER_GRID["peruser.php: Render User Grid"]
    end
    
    FETCH --> SQL_BUILD
    SQL_BUILD --> SQL_EXEC
    SQL_EXEC --> ID
    SQL_EXEC --> DATEP
    SQL_EXEC --> DATEF
    SQL_EXEC --> TYPE
    SQL_EXEC --> COLOR
    SQL_EXEC --> PERCENT
    
    ID --> MONTH_CELL
    DATEP --> MONTH_CELL
    COLOR --> MONTH_CELL
    
    ID --> WEEK_SLOT
    DATEP --> WEEK_SLOT
    DATEF --> WEEK_SLOT
    
    ID --> PERUSER_GRID
    PERCENT --> PERUSER_GRID
```

### Event Data Structure

The `ActionComm` class defines the event structure. Key properties used for rendering include:
- `type_color`: Used for color-coding the event in the grid. [htdocs/comm/action/class/actioncomm.class.php:112]()
- `fulldayevent`: Determines if the event is rendered at the top of the day or in a time slot. [htdocs/comm/action/class/actioncomm.class.php:203]()
- `percentage`: Used to render progress bars or status icons. [htdocs/comm/action/class/actioncomm.class.php:213]()

### Maximum Events Per Day
Calendar views limit the number of events displayed per day cell using the `$maxprint` parameter, configurable via `AGENDA_MAX_EVENTS_DAY_VIEW` (default: 3). [htdocs/comm/action/index.php:126]()

**Sources**: [htdocs/comm/action/class/actioncomm.class.php:41-260](), [htdocs/comm/action/index.php:126]()

## Per-User and Per-Type Views

### Per-User View (`show_peruser`)
Displays events for multiple users side-by-side. It respects working hours configured in `MAIN_DEFAULT_WORKING_HOURS` (default: 9-18) and working days in `MAIN_DEFAULT_WORKING_DAYS` (default: 1-5). [htdocs/comm/action/peruser.php:131-157]()

### Per-Type View (`show_pertype`)
Groups events by their action type code. It fetches all available action types from `CActionComm::liste_array()`. [htdocs/comm/action/pertype.php:240-244]()

**Sources**: [htdocs/comm/action/peruser.php:131-157](), [htdocs/comm/action/pertype.php:240-244](), [htdocs/comm/action/class/cactioncomm.class.php:144-274]()

## External Calendar Integration

Dolibarr supports integration with external iCal/ICS sources. External calendars are defined globally or per user.

### Configuration
The system supports up to `AGENDA_EXT_NB` external calendars (default: 6). [htdocs/comm/action/index.php:52]()
- Global URLs: `AGENDA_EXT_SRC1`, `AGENDA_EXT_SRC2`, etc. [htdocs/comm/action/index.php:273]()
- User URLs: `AGENDA_EXT_SRC_{userid}_{n}`. [htdocs/comm/action/index.php:300]()

### Processing
External feeds are cached for 300 seconds (`$DELAYFORCACHE`). [htdocs/comm/action/index.php:53]()
1. The system downloads the ICS file from the configured URL.
2. It parses the iCal format and converts events to a compatible structure.
3. Timezone offsets are applied based on `AGENDA_EXT_OFFSETTZ`. [htdocs/comm/action/index.php:275]()

**Sources**: [htdocs/comm/action/index.php:52-324](), [htdocs/comm/action/peruser.php:249-324]()

## iCal Export

Dolibarr provides a public interface for exporting internal events to external calendars via iCal. This is handled by `htdocs/public/agenda/agendaexport.php`.

The export supports several URL parameters to filter the output:
- `logina`: Restrict to actions owned by a user. [htdocs/langs/en_US/agenda.lang:141]()
- `logint`: Restrict to actions assigned to a user. [htdocs/langs/en_US/agenda.lang:142]()
- `project`: Restrict to actions linked to a specific project. [htdocs/langs/en_US/agenda.lang:143]()
- `actiontype`: Filter between automatic or manual events. [htdocs/langs/en_US/agenda.lang:144]()

**Sources**: [htdocs/langs/en_US/agenda.lang:140-146](), [htdocs/admin/agenda_other.php]()

## Summary

The calendar view system provides a robust interface for visualizing Dolibarr events:
- **Architecture**: Multiple view modes (`index.php`, `peruser.php`, `pertype.php`) with shared filtering logic in `agenda.lib.php`.
- **Data Flow**: Events are fetched via `ActionComm::getActions()` and rendered using metadata like `type_color` and `percentage`.
- **Integration**: Bi-directional iCal support allows viewing external feeds in Dolibarr and exporting Dolibarr events to external tools.
- **Customization**: Respects global configuration for working hours, week starts, and event visibility limits.

**Sources**: [htdocs/comm/action/index.php](), [htdocs/comm/action/peruser.php](), [htdocs/comm/action/pertype.php](), [htdocs/core/lib/agenda.lib.php](), [htdocs/comm/action/class/actioncomm.class.php]()

---

# Page: Reminders and Notifications

# Reminders and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/agenda.php](htdocs/admin/agenda.php)
- [htdocs/admin/agenda_extsites.php](htdocs/admin/agenda_extsites.php)
- [htdocs/admin/agenda_other.php](htdocs/admin/agenda_other.php)
- [htdocs/admin/agenda_reminder.php](htdocs/admin/agenda_reminder.php)
- [htdocs/admin/agenda_xcal.php](htdocs/admin/agenda_xcal.php)
- [htdocs/admin/bank.php](htdocs/admin/bank.php)
- [htdocs/admin/defaultvalues.php](htdocs/admin/defaultvalues.php)
- [htdocs/admin/notification.php](htdocs/admin/notification.php)
- [htdocs/admin/translation.php](htdocs/admin/translation.php)
- [htdocs/core/class/defaultvalues.class.php](htdocs/core/class/defaultvalues.class.php)
- [htdocs/core/class/notify.class.php](htdocs/core/class/notify.class.php)
- [htdocs/core/lib/functionsnumtoword.lib.php](htdocs/core/lib/functionsnumtoword.lib.php)
- [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php](htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php)
- [htdocs/install/mysql/data/llx_c_action_trigger.sql](htdocs/install/mysql/data/llx_c_action_trigger.sql)
- [htdocs/install/mysql/migration/10.0.0-11.0.0.sql](htdocs/install/mysql/migration/10.0.0-11.0.0.sql)
- [htdocs/langs/en_US/admin.lang](htdocs/langs/en_US/admin.lang)
- [htdocs/langs/en_US/agenda.lang](htdocs/langs/en_US/agenda.lang)
- [htdocs/langs/en_US/bills.lang](htdocs/langs/en_US/bills.lang)
- [htdocs/langs/en_US/companies.lang](htdocs/langs/en_US/companies.lang)
- [htdocs/langs/en_US/errors.lang](htdocs/langs/en_US/errors.lang)
- [htdocs/langs/en_US/main.lang](htdocs/langs/en_US/main.lang)
- [htdocs/langs/en_US/members.lang](htdocs/langs/en_US/members.lang)
- [htdocs/langs/en_US/other.lang](htdocs/langs/en_US/other.lang)
- [htdocs/langs/fr_FR/accountancy.lang](htdocs/langs/fr_FR/accountancy.lang)
- [htdocs/langs/fr_FR/admin.lang](htdocs/langs/fr_FR/admin.lang)
- [htdocs/langs/fr_FR/agenda.lang](htdocs/langs/fr_FR/agenda.lang)
- [htdocs/langs/fr_FR/banks.lang](htdocs/langs/fr_FR/banks.lang)
- [htdocs/langs/fr_FR/bills.lang](htdocs/langs/fr_FR/bills.lang)
- [htdocs/langs/fr_FR/blockedlog.lang](htdocs/langs/fr_FR/blockedlog.lang)
- [htdocs/langs/fr_FR/cashdesk.lang](htdocs/langs/fr_FR/cashdesk.lang)
- [htdocs/langs/fr_FR/companies.lang](htdocs/langs/fr_FR/companies.lang)
- [htdocs/langs/fr_FR/compta.lang](htdocs/langs/fr_FR/compta.lang)
- [htdocs/langs/fr_FR/errors.lang](htdocs/langs/fr_FR/errors.lang)
- [htdocs/langs/fr_FR/mails.lang](htdocs/langs/fr_FR/mails.lang)
- [htdocs/langs/fr_FR/main.lang](htdocs/langs/fr_FR/main.lang)
- [htdocs/langs/fr_FR/members.lang](htdocs/langs/fr_FR/members.lang)
- [htdocs/langs/fr_FR/modulebuilder.lang](htdocs/langs/fr_FR/modulebuilder.lang)
- [htdocs/langs/fr_FR/other.lang](htdocs/langs/fr_FR/other.lang)
- [htdocs/langs/fr_FR/website.lang](htdocs/langs/fr_FR/website.lang)
- [htdocs/public/agenda/agendaexport.php](htdocs/public/agenda/agendaexport.php)
- [htdocs/public/demo/demo.css](htdocs/public/demo/demo.css)
- [htdocs/public/demo/index.php](htdocs/public/demo/index.php)
- [htdocs/public/donations/donateurs_code.php](htdocs/public/donations/donateurs_code.php)
- [htdocs/public/members/public_card.php](htdocs/public/members/public_card.php)
- [htdocs/public/members/public_list.php](htdocs/public/members/public_list.php)

</details>



## Purpose and Scope

This document covers two distinct but related notification mechanisms in Dolibarr:

1.  **Reminders**: Time-based alerts for agenda events (meetings, tasks, calls) that notify assigned users before the event occurs. These are managed by the `ActionCommReminder` class.
2.  **Notifications**: Event-driven alerts triggered by business actions (invoice validation, order approval, etc.) sent to configured recipients. These are managed by the `Notify` class.

For information about creating and managing the underlying agenda events, see [Event Management](#5.1). For calendar display functionality, see [Calendar Views](#5.2).

---

## System Architecture

### Class Structure

The following diagram illustrates the relationship between business events, reminder definitions, and the notification delivery system.

**Natural Language to Code Entity Space: Notification Flow**

```mermaid
graph TB
    subgraph "Reminders (Agenda Events)"
        ActionComm["ActionComm Class<br/>(htdocs/comm/action/class/actioncomm.class.php)"]
        ActionCommReminder["ActionCommReminder Class<br/>(htdocs/comm/action/class/actioncommreminder.class.php)"]
        ActionComm -->|"has array of"| ActionCommReminder
        ActionCommReminder -->|"fk_actioncomm"| ActionComm
    end
    
    subgraph "Notifications (Business Events)"
        Notify["Notify Class<br/>(htdocs/core/class/notify.class.php)"]
        NotifyDef["Table: llx_notify_def<br/>(Notification Rules)"]
        CActionTrigger["Table: llx_c_action_trigger<br/>(Event Types)"]
        Notify -->|"reads rules from"| NotifyDef
        NotifyDef -->|"fk_action"| CActionTrigger
    end
    
    subgraph "Delivery Mechanisms"
        CMailFile["CMailFile Class<br/>(htdocs/core/class/CMailFile.class.php)"]
        CSMSFile["CSMSFile Class"]
        BrowserNotif["Browser Push API"]
    end
    
    ActionCommReminder -.->|"sends via"| CMailFile
    ActionCommReminder -.->|"sends via"| CSMSFile
    ActionCommReminder -.->|"triggers"| BrowserNotif
    
    Notify -.->|"sends via"| CMailFile
    
    subgraph "Recipients"
        User["User Table (llx_user)"]
        Contact["Contact Table (llx_socpeople)"]
        FixedEmail["Fixed Email String"]
    end
    
    ActionCommReminder -->|"TYPE_USER"| User
    ActionCommReminder -->|"TYPE_USER"| Contact
    ActionCommReminder -->|"TYPE_FIXED"| FixedEmail
    
    NotifyDef -->|"notiftouser"| User
    NotifyDef -->|"notiftouser"| Contact
    NotifyDef -->|"notiftofixedemail"| FixedEmail
```

**Sources:** [htdocs/core/class/notify.class.php:33-40](), [htdocs/comm/action/class/actioncomm.class.php:31-36]()

---

## Reminders System

### Overview
Reminders are scheduling alerts associated with `ActionComm` (agenda event) objects. They notify users at a specified time before an event starts via email, browser push, or SMS.

### ActionCommReminder Class
The `ActionCommReminder` class defines when and how to remind users about an event.

**Key Properties:**
*   `fk_actioncomm`: ID of the parent `ActionComm` event.
*   `dateremind`: Calculated timestamp when the reminder should be sent.
*   `offsetvalue`: The integer value of the time offset (e.g., 15).
*   `offsetunit`: Unit of offset: 'i' (minutes), 'h' (hours), 'd' (days), 'w' (weeks).
*   `typeremind`: Delivery method: 'email', 'browser', 'sms'.
*   `status`: Reminder status (0=todo, 1=done).

**Sources:** [htdocs/comm/action/class/actioncommreminder.class.php]()

### Configuration
Reminders are enabled through global configuration constants checked during event creation in the UI.

| Constant | Description | File Reference |
| :--- | :--- | :--- |
| `AGENDA_REMINDER_EMAIL` | Enable email reminders | [htdocs/comm/action/card.php:171-171]() |
| `AGENDA_REMINDER_BROWSER` | Enable browser push reminders | [htdocs/comm/action/card.php:162-162]() |
| `AGENDA_REMINDER_SMS` | Enable SMS reminders | [htdocs/comm/action/card.php:178-178]() |

### Reminder Execution Flow
Reminders are processed by scheduled jobs that check for pending reminders where `dateremind <= NOW()`.

**Sources:** [htdocs/comm/action/class/actioncommreminder.class.php](), [htdocs/comm/action/card.php:162-196]()

---

## Notifications System

### Overview
The Notifications system sends alerts when specific business events occur (e.g., invoice validation, order approval). This is an event-driven system managed by the `Notify` class and the `llx_c_action_trigger` table.

### Notify Class
The `Notify` class handles the logic for fetching subscribers and dispatching emails.

**Key Static Properties:**
*   `$arrayofnotifsupported`: A hardcoded list of supported business events including `BILL_VALIDATE`, `ORDER_VALIDATE`, `PROPAL_VALIDATE`, and `ACTION_CREATE`.

**Sources:** [htdocs/core/class/notify.class.php:143-171]()

**Key Methods:**
*   `confirmMessage($action, $socid, $object)`: Returns a localized string informing the user how many notifications will be sent before they confirm a business action. [htdocs/core/class/notify.class.php:193-262]()
*   `getNotificationsArray($action, $socid, $object)`: Fetches the list of recipients from `llx_notify_def` for a given action and third party. [htdocs/core/class/notify.class.php:199-199]()

### Event-Driven Flow
The system relies on the Dolibarr trigger system. When a business object performs an action, it calls `call_trigger()`, which eventually invokes the `Notify` logic.

**Natural Language to Code Entity Space: Business Event Notification**

```mermaid
sequenceDiagram
    participant Object as "Business Object<br/>(Facture, Commande, etc)"
    participant Trigger as "interface_50_modAgenda_ActionsAuto.class.php"
    participant Notify as "Notify Class<br/>(htdocs/core/class/notify.class.php)"
    participant DB as "Database (llx_notify_def)"
    participant Email as "CMailFile Class"
    
    Note over Object: User validates Invoice
    Object->>Trigger: runTrigger('BILL_VALIDATE')
    
    Note over Trigger: Check if notification enabled
    Trigger->>Notify: confirmMessage() / send()
    
    Notify->>DB: SELECT recipients WHERE fk_action='BILL_VALIDATE'
    DB-->>Notify: List of Users/Emails
    
    loop For each recipient
        Notify->>Email: new CMailFile()
        Email->>Email: sendfile()
    end
    
    Notify-->>Trigger: Result
    Trigger-->>Object: Execution continues
```

**Sources:** [htdocs/core/class/notify.class.php:193-262](), [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php:80-100]()

### Supported Notification Triggers
Common triggers defined in the system and their corresponding language keys:

| Action Code | Language Key (other.lang) | Description |
| :--- | :--- | :--- |
| `BILL_VALIDATE` | `Notify_BILL_VALIDATE` | Customer invoice validated [htdocs/langs/en_US/other.lang:63-63]() |
| `ORDER_VALIDATE` | `Notify_ORDER_VALIDATE` | Sales order validated [htdocs/langs/en_US/other.lang:44-44]() |
| `PROPAL_VALIDATE` | `Notify_PROPAL_VALIDATE` | Customer proposal validated [htdocs/langs/en_US/other.lang:54-54]() |
| `ACTION_CREATE` | `Notify_ACTION_CREATE` | Added action to Agenda [htdocs/langs/en_US/other.lang:96-96]() |
| `COMPANY_CREATE` | `Notify_COMPANY_CREATE` | Third party created [htdocs/langs/en_US/other.lang:61-61]() |

---

## Integration and Implementation Details

### Agenda Auto-Actions
The file `interface_50_modAgenda_ActionsAuto.class.php` acts as a bridge. It listens for business events and can automatically create agenda entries or trigger notifications based on the `$conf->global->MAIN_AGENDA_ACTIONAUTO_...` settings.

**Sources:** [htdocs/core/triggers/interface_50_modAgenda_ActionsAuto.class.php:91-98]()

### UI Integration
In the user interface, notifications are often configured at the Third Party level. The `Notify::confirmMessage` function is used in confirmation dialogs to show text like "Some notifications will be sent (email@example.com)".

**Sources:** [htdocs/core/class/notify.class.php:231-255]()

### Email Templates
Notifications use predefined email content found in language files. For example:
*   `PredefinedMailContentSendInvoice`: Used when sending an invoice. [htdocs/langs/en_US/other.lang:107-107]()
*   `PredefinedMailContentSendInvoiceReminder`: Used for payment reminders. [htdocs/langs/en_US/other.lang:108-108]()

---

## Database Schema Summary

| Table | Purpose | Key Fields |
| :--- | :--- | :--- |
| `llx_actioncomm_reminder` | Stores pending and sent reminders | `dateremind`, `typeremind`, `fk_actioncomm` |
| `llx_notify_def` | Configuration of notification recipients | `fk_action`, `fk_soc`, `email`, `type` |
| `llx_c_action_trigger` | Dictionary of available trigger codes | `code`, `elementtype`, `label` |

**Sources:** [htdocs/core/class/notify.class.php:142-143](), [htdocs/install/mysql/migration/10.0.0-11.0.0.sql:72-72]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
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



This page documents Dolibarr's user interface generation system, including form rendering, field types, templates, theming, and client-side JavaScript architecture. The UI system is designed to automatically generate forms and inputs based on metadata arrays (`$fields`), provide consistent styling through a dynamic theming system, and enable interactive features through jQuery and AJAX.

For information about page structure and navigation, see [Menu and Navigation](#2.4). For business object definitions that use these UI components, see [CommonObject Architecture](#3.1).

---

## Overview

Dolibarr's UI components are built around several core subsystems:

1.  **Form Generation System**: The `Form` class provides methods to render input fields, select boxes, date pickers, and other HTML controls.
2.  **Metadata-Driven Fields**: The `$fields` array in `CommonObject` serves as a schema that defines both database structure and UI rendering.
3.  **Template System**: Reusable `.tpl.php` files render standardized layouts for object lines (create, edit, view, title).
4.  **Dynamic Theming**: CSS is generated dynamically via PHP based on user/global configuration, supporting multiple themes like Eldy and MD (Material Design).
5.  **JavaScript/AJAX Layer**: jQuery-based interactions including autocomplete, date pickers, and UI blocking.

### UI Architecture Flow

The following diagram bridges the natural language concepts of "Request" and "Theming" to the actual code entities that handle them.

```mermaid
graph TB
    subgraph "Metadata & Rendering"
        FIELDS["CommonObject::\$fields array<br/>(Metadata Schema)"]
        FORM_CLASS["Form class<br/>htdocs/core/class/html.form.class.php"]
        EDITKEY["Form::editfieldkey()"]
        EDITVAL["Form::editfieldval()"]
    end
    
    subgraph "Theming Engine"
        STYLE_PHP["style.css.php<br/>(Entry Point)"]
        THEME_VARS["theme_vars.inc.php<br/>(Color Constants)"]
        GLOBAL_INC["global.inc.php<br/>(CSS Rules)"]
        DROPDOWN_INC["dropdown.inc.php<br/>(Component CSS)"]
    end
    
    subgraph "Client Side"
        LIB_HEAD["lib_head.js.php<br/>(jQuery Initialization)"]
        AJAX_LIB["ajax.lib.php<br/>(ajax_autocompleter)"]
        BOOKMARK_LIB["bookmarks.lib.php<br/>(printDropdownBookmarksList)"]
    end

    FIELDS --> EDITVAL
    EDITVAL --> FORM_CLASS
    STYLE_PHP --> THEME_VARS
    STYLE_PHP --> GLOBAL_INC
    GLOBAL_INC --> DROPDOWN_INC
    LIB_HEAD --> AJAX_LIB
    BOOKMARK_LIB --> DROPDOWN_INC
```

**Sources:**
*   [htdocs/core/class/html.form.class.php:51-110]()
*   [htdocs/theme/eldy/style.css.php:58-102]()
*   [htdocs/theme/eldy/global.inc.php:21-28]()
*   [htdocs/bookmarks/bookmarks.lib.php:31-37]()

---

## Form Class and Field Rendering

The `Form` class ([htdocs/core/class/html.form.class.php:57-110]()) is the central component for generating HTML form elements. It provides methods for rendering various input types and handles internal caching for common lookup tables like payment types or VAT rates ([htdocs/core/class/html.form.class.php:82-100]()).

### Core Rendering Methods

*   **`editfieldkey()`**: Renders field labels with optional edit icons and translation support ([htdocs/core/class/html.form.class.php:166-166]()).
*   **`editfieldval()`**: Renders input fields or display values based on the `$typeofdata` parameter. It supports complex types like `datepicker`, `ckeditor`, and `select` ([htdocs/core/class/html.form.class.php:158-158]()).
*   **`getDurationTypes()`**: A helper to return localized duration units (Years, Months, etc.) in singular or plural forms ([htdocs/core/class/html.form.class.php:119-148]()).

For details on specialized form classes (e.g., `FormCompany`, `FormProject`), see [Form Generation](#6.1).

**Sources:**
*   [htdocs/core/class/html.form.class.php:57-166]()
*   [htdocs/core/class/html.form.class.php:119-148]()

---

## Theming System

Dolibarr uses a dynamic CSS generation system where PHP scripts serve CSS files. This allows real-time color customization and dark mode support.

### Theme Components

*   **`theme_vars.inc.php`**: Defines the base RGB color arrays and hex codes for a theme (e.g., `$colorbackhmenu1` for top menus) ([htdocs/theme/eldy/theme_vars.inc.php:52-78]()).
*   **`global.inc.php`**: Maps these PHP variables to CSS `:root` custom properties and defines core layout rules ([htdocs/theme/eldy/global.inc.php:168-185]()).
*   **`btn.inc.php`**: Handles button styling, including special logic for `butActionDelete` and dark mode overrides ([htdocs/theme/eldy/btn.inc.php:51-82]()).
*   **`dropdown.inc.php`**: Manages complex UI components like the top-menu search and bookmark dropdowns ([htdocs/theme/eldy/dropdown.inc.php:38-57]()).

### Dark Mode
Dark mode is handled via the `THEME_DARKMODEENABLED` global and `@media (prefers-color-scheme: dark)` blocks in the CSS generation scripts ([htdocs/theme/eldy/btn.inc.php:62-82]()).

For details on customization, see [Theming System](#6.4).

**Sources:**
*   [htdocs/theme/eldy/theme_vars.inc.php:52-123]()
*   [htdocs/theme/eldy/global.inc.php:168-185]()
*   [htdocs/theme/eldy/btn.inc.php:51-82]()

---

## Client-Side Architecture

The client-side layer is powered by jQuery and specialized libraries for notifications and AJAX interactions.

### Component Interaction Diagram

This diagram shows how PHP libraries interact with client-side components to produce the UI.

```mermaid
graph LR
    subgraph "PHP Backend"
        MAIN["main.inc.php<br/>(Session & Security)"]
        AJAX_LIB_PHP["ajax.lib.php<br/>(JS Generator)"]
        BOOKMARK_PHP["bookmarks.lib.php<br/>(SQL Query)"]
    end
    
    subgraph "Client JS"
        JQUERY["jQuery 3.x"]
        AUTOCOMPLETE["jQuery UI Autocomplete"]
        DOL_BLOCK["dolBlockUI()"]
    end
    
    subgraph "DOM Elements"
        SEARCH_INPUT["#top-bookmark-search-input"]
        LIST_DIV["#dropdown-bookmarks-list"]
    end

    MAIN --> AJAX_LIB_PHP
    AJAX_LIB_PHP --> AUTOCOMPLETE
    BOOKMARK_PHP --> SEARCH_INPUT
    SEARCH_INPUT -- "Filters" --> LIST_DIV
    AUTOCOMPLETE -- "Overlay" --> DOL_BLOCK
```

### AJAX Patterns
The system uses `ajax_autocompleter()` to bind text inputs to server-side search endpoints. For example, the bookmark system uses a search input with `data-search-tool-target` to filter items in real-time ([htdocs/bookmarks/bookmarks.lib.php:125-134]()).

For details on jQuery integration and AJAX patterns, see [JavaScript Architecture](#6.5).

**Sources:**
*   [htdocs/main.inc.php:119-146]()
*   [htdocs/bookmarks/bookmarks.lib.php:112-134]()
*   [htdocs/theme/eldy/dropdown.inc.php:60-81]()

---

## Security in UI Components

UI components are protected by multiple layers:
1.  **Input Filtering**: `GETPOST()` is used to retrieve and sanitize all user input ([htdocs/main.inc.php:93-108]()).
2.  **CSRF Protection**: Forms include a `newToken()` hidden field ([htdocs/bookmarks/bookmarks.lib.php:88-88]()).
3.  **SQL/Script Injection Tests**: The `testSqlAndScriptInject()` function validates parameters against known attack patterns ([test/phpunit/SecurityTest.php:114-184]()).

**Sources:**
*   [htdocs/main.inc.php:93-108]()
*   [test/phpunit/SecurityTest.php:114-184]()

---

## Child Pages

*   [Form Generation](#6.1) — Detailed documentation of the `Form` class, specialized form helpers, and metadata field types.
*   [List Views](#6.2) — Architecture for listing records, including filtering, sorting, and mass actions.
*   [Card Views](#6.3) — Architecture for object cards (CRUD), action handlers, and the tab system.
*   [Theming System](#6.4) — In-depth look at CSS variables, theme inheritance, and dark mode implementation.
*   [JavaScript Architecture](#6.5) — Client-side libraries, jQuery usage, and AJAX communication patterns.

---

# Page: Form Generation

# Form Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/contact/ajax/contact.php](htdocs/contact/ajax/contact.php)
- [htdocs/core/ajax/check_notifications.php](htdocs/core/ajax/check_notifications.php)
- [htdocs/core/ajax/selectobject.php](htdocs/core/ajax/selectobject.php)
- [htdocs/core/ajax/ziptown.php](htdocs/core/ajax/ziptown.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/js/lib_foot.js.php](htdocs/core/js/lib_foot.js.php)
- [htdocs/core/js/lib_gravatar.js.php](htdocs/core/js/lib_gravatar.js.php)
- [htdocs/core/js/lib_head.js.php](htdocs/core/js/lib_head.js.php)
- [htdocs/core/js/lib_notification.js.php](htdocs/core/js/lib_notification.js.php)
- [htdocs/core/lib/ajax.lib.php](htdocs/core/lib/ajax.lib.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/tpl/objectline_create.tpl.php](htdocs/core/tpl/objectline_create.tpl.php)
- [htdocs/core/tpl/objectline_edit.tpl.php](htdocs/core/tpl/objectline_edit.tpl.php)
- [htdocs/core/tpl/objectline_title.tpl.php](htdocs/core/tpl/objectline_title.tpl.php)
- [htdocs/core/tpl/objectline_view.tpl.php](htdocs/core/tpl/objectline_view.tpl.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/product/ajax/products.php](htdocs/product/ajax/products.php)
- [htdocs/projet/ajax/projects.php](htdocs/projet/ajax/projects.php)
- [htdocs/salaries/ajax/ajaxsalaries.php](htdocs/salaries/ajax/ajaxsalaries.php)
- [htdocs/societe/ajax/ajaxcompanies.php](htdocs/societe/ajax/ajaxcompanies.php)
- [htdocs/societe/ajax/company.php](htdocs/societe/ajax/company.php)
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



## Purpose and Scope

Form Generation is Dolibarr's declarative UI system for rendering form inputs, field labels, and edit interfaces. It provides a unified API for generating HTML form elements from metadata definitions, supporting inline editing, AJAX autocomplete, date pickers, WYSIWYG editors, and automatic field type detection. The system is implemented primarily in the `Form` class and works in conjunction with the `$fields` metadata array defined in `CommonObject`.

For general UI components and theming, see [Theming System](#6.4). For complete page layouts including cards and lists, see [Card Views](#6.3) and [List Views](#6.2). For client-side behavior, see [JavaScript Architecture](#6.5).

---

## Architecture Overview

Form Generation Logic Flow
```mermaid
graph TB
    subgraph "Metadata Layer"
        FIELDS["$fields array<br/>(CommonObject property)<br/>defines: type, label, visible, enabled, etc."]
    end
    
    subgraph "Form Generation Core"
        FORM["Form class<br/>html.form.class.php"]
        EDITKEY["editfieldkey()<br/>Renders label + edit icon"]
        EDITVAL["editfieldval()<br/>Renders input or display value"]
        EDITINPLACE["editInPlace()<br/>Jeditable inline editing"]
    end
    
    subgraph "Field Type Handlers"
        STRING["string/varchar<br/>&lt;input type=text&gt;"]
        NUMERIC["integer/double/price<br/>&lt;input type=text&gt; + formatting"]
        TEXT["text/html<br/>&lt;textarea&gt;"]
        DATE["date/datetime<br/>selectDate()"]
        SELECT["select<br/>selectarray()"]
        CHECKBOX["checkbox<br/>&lt;input type=checkbox&gt;"]
        CKEDITOR["ckeditor<br/>DolEditor class"]
        LINK["link<br/>&lt;a href&gt;"]
    end
    
    subgraph "AJAX Enhancement"
        AUTOCOMPLETE["ajax_autocompleter()<br/>ajax.lib.php<br/>jQuery UI autocomplete"]
        ENDPOINTS["AJAX Endpoints<br/>product/ajax/products.php<br/>societe/ajax/company.php<br/>contact/ajax/contact.php"]
    end
    
    subgraph "Templates"
        LINETPL["objectline_*.tpl.php<br/>create/edit/view/title"]
        LINETPL --> CREATETPL["objectline_create.tpl.php<br/>Add new line form"]
        LINETPL --> EDITTPL["objectline_edit.tpl.php<br/>Edit existing line"]
        LINETPL --> VIEWTPL["objectline_view.tpl.php<br/>Display line read-only"]
        LINETPL --> TITLETPL["objectline_title.tpl.php<br/>Column headers"]
    end
    
    subgraph "Client-Side"
        LIBHEAD["lib_head.js.php<br/>jQuery, datepicker setup"]
        LIBFOOT["lib_foot.js.php<br/>Initialization scripts"]
        DOLBLOCKI["dolBlockUI()<br/>Loading indicators"]
    end
    
    FIELDS --> EDITKEY
    FIELDS --> EDITVAL
    
    EDITVAL --> STRING
    EDITVAL --> NUMERIC
    EDITVAL --> TEXT
    EDITVAL --> DATE
    EDITVAL --> SELECT
    EDITVAL --> CHECKBOX
    EDITVAL --> CKEDITOR
    EDITVAL --> LINK
    
    FORM --> AUTOCOMPLETE
    AUTOCOMPLETE --> ENDPOINTS
    
    EDITVAL --> EDITINPLACE
    
    FORM --> LINETPL
    
    LIBHEAD --> DATE
    LIBHEAD --> AUTOCOMPLETE
    LIBFOOT --> DOLBLOCKI
```

**Description**: The form generation system has three layers: (1) The **Metadata Layer** where `$fields` arrays define field properties, (2) The **Form Generation Core** with `editfieldkey()`/`editfieldval()` methods that read metadata and output HTML, and (3) **Field Type Handlers** that render specific input types. AJAX enhancement adds autocomplete functionality, while templates provide reusable line item forms for documents. Client-side libraries initialize jQuery components like date pickers.

**Sources**:
- [htdocs/core/class/html.form.class.php:57-110]()
- [htdocs/core/lib/ajax.lib.php:29-48]()
- [htdocs/core/tpl/objectline_create.tpl.php:32-51]()
- [htdocs/core/js/lib_head.js.php:158-172]()

---

## The Form Class

The `Form` class ([htdocs/core/class/html.form.class.php:57]()) is the central component for HTML form generation. It provides methods for rendering form elements, selection lists, date pickers, autocomplete fields, and editable field pairs.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `$db` | `DoliDB` | Database handler [htdocs/core/class/html.form.class.php:62]() |
| `$error` | `string` | Error message [htdocs/core/class/html.form.class.php:67]() |
| `$errors` | `array` | Array of error strings [htdocs/core/class/html.form.class.php:72]() |
| `$num` | `int` | Number of lines returned by combo generators [htdocs/core/class/html.form.class.php:79]() |
| `cache_vatrates` | `array` | Cached VAT rates [htdocs/core/class/html.form.class.php:95]() |

### Core Methods

The Form class provides several hundred methods. The most important for form generation are:

- **`editfieldkey()`** ([htdocs/core/class/html.form.class.php:166]()): Renders field labels with optional edit icons.
- **`editfieldval()`** ([htdocs/core/class/html.form.class.php:274]()): Renders field values (edit mode or view mode).
- **`editInPlace()`** ([htdocs/core/class/html.form.class.php:546]()): Enables jeditable-style inline editing.
- **`getDurationTypes()`** ([htdocs/core/class/html.form.class.php:120]()): Returns translation-ready duration types (years, months, etc.).

**Sources**:
- [htdocs/core/class/html.form.class.php:57-110]()
- [htdocs/core/class/html.form.class.php:166-249]()
- [htdocs/core/class/html.form.class.php:274-459]()

---

## editfieldkey() and editfieldval() Methods

These paired methods form the core of Dolibarr's form generation system.

### editfieldkey() - Label Rendering

**Method signature**: [htdocs/core/class/html.form.class.php:166-249]()

```php
public function editfieldkey(
    $text,              // Label text or translation key
    $htmlname,          // Name of field ('edit' prefix added for edit mode)
    $preselected,       // Current value (not used in this method)
    $object,            // Object being edited
    $perm,              // Permission to edit (0 = read-only)
    $typeofdata,        // Field type
    $moreparam = '',    // Additional URL parameters
    $fieldrequired = 0, // 1 to show "fieldrequired" CSS class
    $notabletag = 0,    // 1=no table tags, output ":", 2=no table/no ":", 3=no table/space
    $paramid = 'id',    // Parameter name for object ID
    $help = ''          // Tooltip help
)
```

### editfieldval() - Value Rendering

**Method signature**: [htdocs/core/class/html.form.class.php:274-459]()

It determines whether to show a read-only value or an input form based on the current `action` and the field's `htmlname`.

Field Value Rendering Logic
```mermaid
graph TD
    START["editfieldval() called"]
    
    START --> CHECK_EDITMODE{"action == 'edit' + htmlname?"}
    
    CHECK_EDITMODE -->|Yes| EDITMODE["Edit Mode"]
    CHECK_EDITMODE -->|No| VIEWMODE["View Mode"]
    
    EDITMODE --> FORM_START["Output &lt;form&gt; with<br/>action=set{htmlname}"]
    FORM_START --> PARSE_TYPE["Parse typeofdata"]
    
    PARSE_TYPE --> TYPE_STRING["'string'<br/>&lt;input type=text&gt;"]
    PARSE_TYPE --> TYPE_NUMERIC["'numeric/amount'<br/>&lt;input&gt; with price()"]
    PARSE_TYPE --> TYPE_TEXT["'text/textarea'<br/>&lt;textarea&gt;"]
    PARSE_TYPE --> TYPE_DATE["'date/dayhour'<br/>selectDate()"]
    
    TYPE_STRING --> BUTTONS
    TYPE_NUMERIC --> BUTTONS
    TYPE_TEXT --> BUTTONS
    TYPE_DATE --> BUTTONS
    
    BUTTONS["Add Save + Cancel buttons<br/>&lt;/form&gt;"]
    
    VIEWMODE --> VIEW_TYPE["Parse typeofdata"]
    VIEW_TYPE --> VIEW_EMAIL["'email'<br/>dol_print_email()"]
    VIEW_TYPE --> VIEW_AMOUNT["'amount/numeric'<br/>price()"]
    VIEW_TYPE --> VIEW_DATE_V["'date/dayhour'<br/>dol_print_date()"]
```

**Sources**:
- [htdocs/core/class/html.form.class.php:166-249]()
- [htdocs/core/class/html.form.class.php:274-459]()

---

## AJAX Autocomplete System

The AJAX autocomplete feature transforms standard text inputs into searchable selection fields using jQuery UI Autocomplete.

### ajax_autocompleter() Function

Defined in [htdocs/core/lib/ajax.lib.php:49-170](), this function generates JavaScript to initialize autocomplete. It handles key events to clear selection IDs if the search text is modified [htdocs/core/lib/ajax.lib.php:78-85]().

### Autocomplete Interaction

Autocomplete Sequence
```mermaid
sequenceDiagram
    participant User
    participant Input["Input Field<br/>(search_{htmlname})"]
    participant jQuery["jQuery UI<br/>Autocomplete"]
    participant Ajax["AJAX Endpoint<br/>(e.g. products.php)"]
    participant Hidden["Hidden Field<br/>({htmlname})"]
    
    User->>Input: Type 2+ characters
    Input->>jQuery: keyup event
    jQuery->>Ajax: GET request [htdocs/core/lib/ajax.lib.php:126]
    Ajax->>Ajax: Query database
    Ajax-->>jQuery: JSON response
    jQuery->>jQuery: Show dropdown
    User->>jQuery: Select item
    jQuery->>Hidden: Set key (ID) [htdocs/core/lib/ajax.lib.php:140]
    jQuery->>Input: Set value (text)
```

### Common AJAX Endpoints

| Endpoint | Purpose | File |
|----------|---------|------|
| Product search | `product/ajax/products.php` | [htdocs/product/ajax/products.php]() |
| Third party search | `societe/ajax/company.php` | [htdocs/societe/ajax/company.php]() |
| Project search | `projet/ajax/projects.php` | [htdocs/projet/ajax/projects.php]() |
| Contact search | `contact/ajax/contact.php` | [htdocs/contact/ajax/contact.php]() |

**Sources**:
- [htdocs/core/lib/ajax.lib.php:49-170]()
- [htdocs/product/ajax/products.php:1-20]()
- [htdocs/societe/ajax/company.php:1-20]()

---

## Document Line Templates

Dolibarr uses standard templates for rendering line items in commercial documents (Invoices, Orders, etc.).

### Template Files

- **`objectline_create.tpl.php`**: Form for adding new lines [htdocs/core/tpl/objectline_create.tpl.php:1](). It defines column spans for multicurrency support [htdocs/core/tpl/objectline_create.tpl.php:95]().
- **`objectline_view.tpl.php`**: Read-only view of a document line [htdocs/core/tpl/objectline_view.tpl.php:1](). It handles special codes like subtotals [htdocs/core/tpl/objectline_view.tpl.php:82]().
- **`objectline_edit.tpl.php`**: Edit form for an existing line [htdocs/core/tpl/objectline_edit.tpl.php:1](). It allows changing products if `$canchangeproduct` is enabled [htdocs/core/tpl/objectline_edit.tpl.php:150]().

### Template Data Flow

The templates expect the calling page to define specific objects and variables:
- `$object`: The parent document (e.g., `Facture`, `Commande`) [htdocs/core/tpl/objectline_create.tpl.php:54]().
- `$line`: The specific line item being processed [htdocs/core/tpl/objectline_view.tpl.php:51]().
- `$form`: An instance of the `Form` class for rendering inputs [htdocs/core/tpl/objectline_edit.tpl.php:152]().

**Sources**:
- [htdocs/core/tpl/objectline_create.tpl.php:32-128]()
- [htdocs/core/tpl/objectline_view.tpl.php:41-125]()
- [htdocs/core/tpl/objectline_edit.tpl.php:39-160]()

---

## Client-Side Integration

JavaScript libraries provide interactive enhancements to form fields, primarily through jQuery and jQuery UI.

### lib_head.js.php - UI Configuration

This file configures the global environment for forms:
- **Datepicker**: Sets defaults for jQuery UI datepicker, including localized month and day names [htdocs/core/js/lib_head.js.php:184-211]().
- **UI Blocking**: Provides `dolBlockUI()` and `dolUnblockUI()` to show loading indicators during form submissions or AJAX calls [htdocs/core/js/lib_head.js.php:158-171]().
- **Currency Cache**: Loads currency symbols into a client-side cache for dynamic pricing updates [htdocs/core/js/lib_head.js.php:180]().

### lib_foot.js.php - Post-Load Initialization

Executes after the DOM is ready to bind events, initialize tooltips, and handle focus management on form elements.

**Sources**:
- [htdocs/core/js/lib_head.js.php:1-211]()
- [htdocs/core/js/lib_foot.js.php:1-50]()

---

## Security and Validation

Form generation is integrated with Dolibarr's security layer to prevent common attacks:
- **CSRF Protection**: Form submissions are checked against a security token [htdocs/main.inc.php:40]().
- **Input Sanitization**: Functions like `testSqlAndScriptInject()` are used to detect XSS and SQL injection attempts in form parameters [test/phpunit/SecurityTest.php:109-185]().
- **WAF**: The Web Application Firewall is included in `main.inc.php` to filter incoming POST/GET data before it reaches the form processing logic [htdocs/main.inc.php:57]().

**Sources**:
- [htdocs/main.inc.php:38-150]()
- [test/phpunit/SecurityTest.php:109-185]()

---

# Page: List Views

# List Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/categories/card.php](htdocs/categories/card.php)
- [htdocs/categories/categorie_list.php](htdocs/categories/categorie_list.php)
- [htdocs/categories/class/categorie.class.php](htdocs/categories/class/categorie.class.php)
- [htdocs/categories/edit.php](htdocs/categories/edit.php)
- [htdocs/categories/index.php](htdocs/categories/index.php)
- [htdocs/categories/info.php](htdocs/categories/info.php)
- [htdocs/categories/photos.php](htdocs/categories/photos.php)
- [htdocs/categories/traduction.php](htdocs/categories/traduction.php)
- [htdocs/categories/viewcat.php](htdocs/categories/viewcat.php)
- [htdocs/comm/propal/list.php](htdocs/comm/propal/list.php)
- [htdocs/commande/list.php](htdocs/commande/list.php)
- [htdocs/compta/facture/list.php](htdocs/compta/facture/list.php)
- [htdocs/contact/list.php](htdocs/contact/list.php)
- [htdocs/contrat/list.php](htdocs/contrat/list.php)
- [htdocs/core/actions_extrafields.inc.php](htdocs/core/actions_extrafields.inc.php)
- [htdocs/core/class/extrafields.class.php](htdocs/core/class/extrafields.class.php)
- [htdocs/core/tpl/admin_extrafields_add.tpl.php](htdocs/core/tpl/admin_extrafields_add.tpl.php)
- [htdocs/core/tpl/admin_extrafields_edit.tpl.php](htdocs/core/tpl/admin_extrafields_edit.tpl.php)
- [htdocs/core/tpl/admin_extrafields_view.tpl.php](htdocs/core/tpl/admin_extrafields_view.tpl.php)
- [htdocs/core/tpl/extrafields_list_array_fields.tpl.php](htdocs/core/tpl/extrafields_list_array_fields.tpl.php)
- [htdocs/core/tpl/extrafields_list_print_fields.tpl.php](htdocs/core/tpl/extrafields_list_print_fields.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_input.tpl.php](htdocs/core/tpl/extrafields_list_search_input.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_param.tpl.php](htdocs/core/tpl/extrafields_list_search_param.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_sql.tpl.php](htdocs/core/tpl/extrafields_list_search_sql.tpl.php)
- [htdocs/core/tpl/extrafields_list_search_title.tpl.php](htdocs/core/tpl/extrafields_list_search_title.tpl.php)
- [htdocs/core/tpl/extrafields_view.tpl.php](htdocs/core/tpl/extrafields_view.tpl.php)
- [htdocs/core/tpl/resource_add.tpl.php](htdocs/core/tpl/resource_add.tpl.php)
- [htdocs/core/tpl/resource_view.tpl.php](htdocs/core/tpl/resource_view.tpl.php)
- [htdocs/expedition/list.php](htdocs/expedition/list.php)
- [htdocs/fichinter/list.php](htdocs/fichinter/list.php)
- [htdocs/fourn/commande/list.php](htdocs/fourn/commande/list.php)
- [htdocs/fourn/facture/list.php](htdocs/fourn/facture/list.php)
- [htdocs/install/mysql/tables/llx_extrafields.sql](htdocs/install/mysql/tables/llx_extrafields.sql)
- [htdocs/langs/en_US/categories.lang](htdocs/langs/en_US/categories.lang)
- [htdocs/langs/fr_FR/categories.lang](htdocs/langs/fr_FR/categories.lang)
- [htdocs/product/list.php](htdocs/product/list.php)
- [htdocs/projet/list.php](htdocs/projet/list.php)
- [htdocs/societe/list.php](htdocs/societe/list.php)
- [htdocs/supplier_proposal/list.php](htdocs/supplier_proposal/list.php)
- [htdocs/takepos/admin/orderprinters.php](htdocs/takepos/admin/orderprinters.php)

</details>



## Purpose and Scope

This document describes the architecture and implementation patterns for list views in Dolibarr. List views are tabular displays of business records (invoices, orders, products, contacts, etc.) with support for filtering, sorting, pagination, mass actions, and export. These pages provide the primary interface for browsing and managing collections of objects.

For information about:
- Form field generation and inline editing, see [Form Generation](6.1)
- Single record display and CRUD operations, see [Card Views](6.3)
- CSS styling and visual themes, see [Theming System](6.4)
- Client-side interactions and AJAX, see [JavaScript Architecture](6.5)

---

## Standard List Page Architecture

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Browser
    participant ListPage as "list.php (e.g. htdocs/compta/facture/list.php)"
    participant Session as "PHP Session ($_SESSION)"
    participant GETPOST as "GETPOST() / GETPOSTINT()"
    participant DB as "DoliDB ($db)"
    participant Template as "HTML Template / PHP Print"
    
    Browser->>ListPage: HTTP GET/POST
    
    Note over ListPage: Initialize Context
    ListPage->>ListPage: Define $contextpage (e.g. 'invoicelist')
    ListPage->>ListPage: Define $arrayfields
    ListPage->>ListPage: Set default $sortfield, $limit
    
    Note over ListPage: Load Search Parameters
    alt restore_lastsearch_values is set
        ListPage->>Session: Restore filters from lastsearch_values
        Session-->>ListPage: Previous filter values
    else Normal request
        ListPage->>GETPOST: Get search_* parameters
        GETPOST-->>ListPage: Filter values
    end
    
    Note over ListPage: Save to Session
    ListPage->>Session: Store lastsearch_values_<contextpage>
    
    Note over ListPage: Process Actions
    alt Mass action submitted
        ListPage->>ListPage: Process $massaction
        ListPage->>DB: UPDATE/DELETE records
    end
    
    Note over ListPage: Build Query
    ListPage->>ListPage: Build SQL SELECT
    ListPage->>ListPage: Add WHERE clauses for $search_*
    ListPage->>ListPage: Add ORDER BY $sortfield $sortorder
    
    ListPage->>DB: query() with LIMIT $limit OFFSET $offset
    DB-->>ListPage: Result rows ($resql)
    
    Note over ListPage: Render Output
    ListPage->>Template: Generate <form> with search filters
    ListPage->>Template: Generate <table> with results
    ListPage->>Template: print_barre_liste() (Pagination)
    
    Template-->>Browser: Complete HTML page
```

**Sources:**
- [htdocs/compta/facture/list.php:81-137]()
- [htdocs/societe/list.php:67-150]()
- [htdocs/product/list.php:77-150]()

---

## Core Components

### The `$arrayfields` Configuration

The `$arrayfields` array is the central configuration structure that defines columns in the list. It is used by `print_liste_field_titre` and the column selector.

```php
$arrayfields = array(
    't.ref' => array('label' => 'Ref', 'checked' => 1, 'position' => 10),
    't.datec' => array('label' => 'DateCreation', 'checked' => 1, 'position' => 20),
    's.nom' => array('label' => 'ThirdParty', 'checked' => 1, 'position' => 30),
    't.total_ht' => array('label' => 'AmountHT', 'checked' => 1, 'position' => 40, 'enabled' => $conf->global->MAIN_SHOW_HT),
);
```

**Sources:**
- [htdocs/compta/facture/list.php:150-200]()
- [htdocs/societe/list.php:155-220]()

### ExtraFields Integration

ExtraFields are dynamically injected into list views. The `ExtraFields` class fetches metadata from `llx_extrafields` [htdocs/install/mysql/tables/llx_extrafields.sql:1-20]().

```mermaid
graph TB
    subgraph "ExtraFields Logic"
        EF_CLASS["ExtraFields class"]
        EF_ATTR["$extrafields->attributes"]
        EF_FETCH["fetch_name_optionals_label()"]
    end

    subgraph "List Integration"
        SQL_INC["extrafields_list_search_sql.tpl.php"]
        INPUT_INC["extrafields_list_search_input.tpl.php"]
        PRINT_INC["extrafields_list_print_fields.tpl.php"]
    end

    EF_FETCH --> EF_ATTR
    EF_ATTR --> SQL_INC
    SQL_INC -->|Adds JOIN/WHERE| SQL["Final SQL Query"]
    EF_ATTR --> INPUT_INC
    INPUT_INC -->|Renders Inputs| FORM["Search Form Row"]
    EF_ATTR --> PRINT_INC
    PRINT_INC -->|Renders Cells| TABLE["Results Table Body"]
```

**Sources:**
- [htdocs/core/class/extrafields.class.php:42-138]()
- [htdocs/core/tpl/extrafields_list_search_sql.tpl.php:1-50]()
- [htdocs/core/tpl/extrafields_list_print_fields.tpl.php:1-50]()

---

## Search and Filter System

### Parameter Handling

Filters are captured using `GETPOST` with specific types for security (e.g., `alpha`, `intcomma`, `array:int`).

| Parameter | Code Entity | Usage |
|-----------|-------------|-------|
| `search_ref` | `$search_ref` | Filtering by reference [htdocs/compta/facture/list.php:102]() |
| `search_status` | `$search_status` | Status array filtering [htdocs/compta/facture/list.php:123]() |
| `search_all` | `$search_all` | Quick search across multiple fields [htdocs/societe/list.php:80]() |

### Category Filtering

Dolibarr supports filtering lists by categories (tags). This requires joining the `llx_categorie_...` link tables.

```php
if (!empty($searchCategoryCustomerList)) {
    $sql .= " AND EXISTS (SELECT 1 FROM ".MAIN_DB_PREFIX."categorie_societe as cs WHERE cs.fk_societe = s.rowid AND cs.fk_categorie IN (".$db->sanitize(implode(',', $searchCategoryCustomerList))."))";
}
```

**Sources:**
- [htdocs/societe/list.php:117-135]()
- [htdocs/categories/class/categorie.class.php:50-112]()

---

## SQL Query Building

### Dynamic WHERE Clauses

The query building process involves concatenating SQL based on the presence of `$search_*` variables.

```mermaid
graph LR
    subgraph "SQL Construction Space"
        BASE["SELECT t.rowid, t.ref..."]
        FROM["FROM llx_facture as t"]
        JOIN["LEFT JOIN llx_societe as s..."]
        WHERE["WHERE t.entity IN (...)"]
    end

    subgraph "Filter Application"
        F_REF["if($search_ref) AND t.ref LIKE..."]
        F_SOC["if($socid) AND t.fk_soc =..."]
        F_CAT["if($search_cat) AND EXISTS..."]
    end

    BASE --> FROM
    FROM --> JOIN
    JOIN --> WHERE
    WHERE --> F_REF
    F_REF --> F_SOC
    F_SOC --> F_CAT
    F_CAT --> FINAL["$db->query($sql)"]
```

**Sources:**
- [htdocs/compta/facture/list.php:451-797]()
- [htdocs/societe/list.php:402-650]()

---

## Sorting and Pagination

### Sorting

Sorting is handled via `sortfield` and `sortorder` parameters. Headers are rendered using `print_liste_field_titre()`.

```php
print_liste_field_titre($langs->trans("Ref"), $_SERVER["PHP_SELF"], "t.ref", "", $param, "", $sortfield, $sortorder);
```

### Pagination

Pagination uses the `$limit` and `$page` variables to calculate SQL `OFFSET`.

1.  **Count Query**: A `SELECT COUNT(*)` is often run first to get `$nbtotalofrecords` [htdocs/compta/facture/list.php:736]().
2.  **Data Query**: The main query is executed with `LIMIT $limit OFFSET $offset`.
3.  **UI**: `print_barre_liste()` renders the navigation links [htdocs/compta/facture/list.php:800]().

**Sources:**
- [htdocs/compta/facture/list.php:138-160]()
- [htdocs/societe/list.php:140-154]()

---

## Mass Actions

Mass actions allow users to perform operations on multiple selected records.

1.  **Selection**: Users select checkboxes named `toselect[]` [htdocs/compta/facture/list.php:88]().
2.  **Submission**: A `massaction` parameter defines the operation (e.g., `delete`, `validate`, `builddoc`).
3.  **Processing**: The page iterates through `$toselect` and executes the business logic [htdocs/compta/facture/list.php:314-449]().

```php
if ($massaction == 'validate' && $user->rights->facture->validate) {
    foreach($toselect as $id) {
        $object->fetch($id);
        $object->validate($user);
    }
}
```

**Sources:**
- [htdocs/compta/facture/list.php:314-449]()
- [htdocs/commande/list.php:250-380]()

---

## Theming and UI Components

### List Header Buttons

Buttons at the top of the list (like "Create") are rendered using `dolGetButtonTitle()`.

### Row Rendering

Rows alternate CSS classes (`oddeven`) for readability. Each cell is wrapped in an `if` check against `$arrayfields[$key]['checked']`.

```php
print '<tr class="oddeven">';
if ($arrayfields['t.ref']['checked']) {
    print '<td>' . $object->getNomUrl(1) . '</td>';
}
print '</tr>';
```

**Sources:**
- [htdocs/compta/facture/list.php:1084-1350]()
- [htdocs/societe/list.php:902-1150]()

---

# Page: Card Views

# Card Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bom/ajax/ajax.php](htdocs/bom/ajax/ajax.php)
- [htdocs/bom/bom_card.php](htdocs/bom/bom_card.php)
- [htdocs/bom/bom_list.php](htdocs/bom/bom_list.php)
- [htdocs/bom/class/bom.class.php](htdocs/bom/class/bom.class.php)
- [htdocs/bom/tpl/objectline_create.tpl.php](htdocs/bom/tpl/objectline_create.tpl.php)
- [htdocs/bom/tpl/objectline_edit.tpl.php](htdocs/bom/tpl/objectline_edit.tpl.php)
- [htdocs/bom/tpl/objectline_title.tpl.php](htdocs/bom/tpl/objectline_title.tpl.php)
- [htdocs/bom/tpl/objectline_view.tpl.php](htdocs/bom/tpl/objectline_view.tpl.php)
- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/actions_addupdatedelete.inc.php](htdocs/core/actions_addupdatedelete.inc.php)
- [htdocs/core/class/cgenericdic.class.php](htdocs/core/class/cgenericdic.class.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/class/cproductnature.class.php](htdocs/core/class/cproductnature.class.php)
- [htdocs/core/class/ctyperesource.class.php](htdocs/core/class/ctyperesource.class.php)
- [htdocs/core/class/cunits.class.php](htdocs/core/class/cunits.class.php)
- [htdocs/core/lib/modulebuilder.lib.php](htdocs/core/lib/modulebuilder.lib.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/core/tpl/originproductline.tpl.php](htdocs/core/tpl/originproductline.tpl.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/langs/en_US/modulebuilder.lang](htdocs/langs/en_US/modulebuilder.lang)
- [htdocs/langs/en_US/mrp.lang](htdocs/langs/en_US/mrp.lang)
- [htdocs/langs/fr_FR/mrp.lang](htdocs/langs/fr_FR/mrp.lang)
- [htdocs/modulebuilder/index.php](htdocs/modulebuilder/index.php)
- [htdocs/modulebuilder/template/class/myobject.class.php](htdocs/modulebuilder/template/class/myobject.class.php)
- [htdocs/modulebuilder/template/core/modules/modMyModule.class.php](htdocs/modulebuilder/template/core/modules/modMyModule.class.php)
- [htdocs/modulebuilder/template/mymoduleindex.php](htdocs/modulebuilder/template/mymoduleindex.php)
- [htdocs/modulebuilder/template/myobject_agenda.php](htdocs/modulebuilder/template/myobject_agenda.php)
- [htdocs/modulebuilder/template/myobject_card.php](htdocs/modulebuilder/template/myobject_card.php)
- [htdocs/modulebuilder/template/myobject_contact.php](htdocs/modulebuilder/template/myobject_contact.php)
- [htdocs/modulebuilder/template/myobject_document.php](htdocs/modulebuilder/template/myobject_document.php)
- [htdocs/modulebuilder/template/myobject_list.php](htdocs/modulebuilder/template/myobject_list.php)
- [htdocs/modulebuilder/template/myobject_note.php](htdocs/modulebuilder/template/myobject_note.php)
- [htdocs/mrp/ajax/interface.php](htdocs/mrp/ajax/interface.php)
- [htdocs/mrp/class/mo.class.php](htdocs/mrp/class/mo.class.php)
- [htdocs/mrp/class/moline.class.php](htdocs/mrp/class/moline.class.php)
- [htdocs/mrp/js/lib_dispatch.js.php](htdocs/mrp/js/lib_dispatch.js.php)
- [htdocs/mrp/lib/mrp_mo.lib.php](htdocs/mrp/lib/mrp_mo.lib.php)
- [htdocs/mrp/mo_agenda.php](htdocs/mrp/mo_agenda.php)
- [htdocs/mrp/mo_card.php](htdocs/mrp/mo_card.php)
- [htdocs/mrp/mo_document.php](htdocs/mrp/mo_document.php)
- [htdocs/mrp/mo_list.php](htdocs/mrp/mo_list.php)
- [htdocs/mrp/mo_movements.php](htdocs/mrp/mo_movements.php)
- [htdocs/mrp/mo_note.php](htdocs/mrp/mo_note.php)
- [htdocs/mrp/mo_production.php](htdocs/mrp/mo_production.php)
- [htdocs/mrp/tpl/originproductline.tpl.php](htdocs/mrp/tpl/originproductline.tpl.php)
- [htdocs/product/inventory/list.php](htdocs/product/inventory/list.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)

</details>



## Purpose and Scope

Card Views in Dolibarr are detail pages that display and allow editing of individual business objects such as customers, products, invoices, orders, and contacts. These pages follow a standardized architecture for handling CRUD operations, rendering forms, managing tabs, and processing user actions via the `actions_addupdatedelete.inc.php` pattern.

For information about displaying lists of objects, see [List Views](#6.2). For the underlying form field generation system, see [Form Generation](#6.1).

---

## Card Page Architecture

Card pages follow a consistent three-stage pattern: **action processing**, **data loading**, and **display rendering**.

### Technical Flow Diagram

```mermaid
graph TB
    Request["HTTP Request (GET/POST)"] --> Init["Include main.inc.php"]
    Init --> Params["GETPOST('action', 'id', 'ref', ...)"]
    
    subgraph "Action Processing Stage"
        Params --> Action{"$action?"}
        Action -->|add/create| Add["Object->create()"]
        Action -->|update/set*| Update["Object->update()"]
        Action -->|delete| Delete["Object->delete()"]
        Action -->|confirm_*| Confirm["Process Confirmation"]
        Action -->|None/View| View["Skip to Load"]
        
        Add --> PostAction["Set Event Messages / Redirect"]
        Update --> PostAction
        Delete --> PostAction
    end
    
    subgraph "Data Loading Stage"
        PostAction --> Load["Object->fetch($id, $ref)"]
        View --> Load
        Load --> Perms["restrictedArea($user, $module, $id)"]
    end
    
    subgraph "Display Rendering Stage"
        Perms --> Header["llxHeader()"]
        Header --> Tabs["dol_get_fiche_head($head, $active, ...)"]
        Tabs --> Form["Render Form (View/Edit/Create)"]
        Form --> ExtraFields["$object->showOptionals($extrafields)"]
        ExtraFields --> SubTabs["Include Documents/Notes/Contacts"]
        SubTabs --> Footer["llxFooter()"]
    end
```

**Sources:** [htdocs/compta/facture/card.php:94-153](), [htdocs/comm/propal/card.php:91-133](), [htdocs/commande/card.php:94-151]()

---

## Action Handler Patterns

### actions_addupdatedelete.inc.php Pattern
Dolibarr uses a common inclusion pattern for standard CRUD actions to reduce code duplication. This file handles the logic for adding, updating, and deleting objects based on the `$action` variable and `$object` instance.

[htdocs/core/actions_addupdatedelete.inc.php:1-500]()
- **add/create**: Validates `GETPOST` data against `$object->fields`, calls `$object->create($user)`.
- **update**: Updates object properties and calls `$object->update($user)`.
- **delete**: Calls `$object->delete($user)` and handles redirection to the list view.

### Standard Parameter Extraction
All card pages extract common parameters using `GETPOST()` to ensure security and type casting.

| Parameter | Function | Typical Source |
|-----------|----------|----------------|
| `$action` | Determines the operation | [htdocs/compta/facture/card.php:94]() |
| `$id` | Primary key (rowid) | [htdocs/compta/facture/card.php:100]() |
| `$ref` | Business reference | [htdocs/compta/facture/card.php:101]() |
| `$confirm`| Confirmation flag | [htdocs/compta/facture/card.php:95]() |

**Sources:** [htdocs/compta/facture/card.php:94-113](), [htdocs/commande/card.php:94-107](), [htdocs/fourn/commande/card.php:92-108]()

---

## Tab System Integration

The tab system provides navigation between different aspects of a business object (e.g., the main card, contacts, documents, and notes).

### Code-to-UI Entity Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        PrepFunc["xxx_prepare_head($object)"]
        HeadArray["$head[] Array"]
        GetFicheHead["dol_get_fiche_head()"]
    end

    subgraph "UI Elements"
        TabBar["Horizontal Tab Bar"]
        ActiveTab["Highlighted Tab"]
        Badge["Notification Count (e.g. Doc Count)"]
    end

    PrepFunc -->|defines| HeadArray
    HeadArray -->|input to| GetFicheHead
    GetFicheHead -->|renders| TabBar
    TabBar -->|contains| ActiveTab
    HeadArray -->|provides| Badge
```

**Tab Preparation Example:**
Tabs are typically defined in a library file (e.g., `invoice.lib.php`, `order.lib.php`).

[htdocs/compta/facture/card.php:736-737]()
```php
$head = invoice_prepare_head($object);
print dol_get_fiche_head($head, 'card', $langs->trans("Invoice"), -1, $object->picto);
```

**Sources:** [htdocs/compta/facture/card.php:736-737](), [htdocs/comm/propal/card.php:1310-1311](), [htdocs/fourn/commande/card.php:1348-1349]()

---

## Sub-Tab Components

Card views often include standard sub-tabs for secondary data. These are frequently handled by including specific files or calling specialized class methods.

### Documents, Notes, and Contacts
| Component | Implementation | Source Reference |
|-----------|----------------|------------------|
| **Documents** | `FormFile::showdocuments()` | [htdocs/compta/facture/card.php:4000-4100]() |
| **Notes** | `actions_setnotes.inc.php` | [htdocs/fourn/facture/card.php:145]() |
| **Contacts** | `contact.php` (linked via tab) | [htdocs/comm/propal/card.php:102]() |

### Linked Elements
The `CommonObject::show_linked_elements()` method is used to display a table of related objects (e.g., an order linked to an invoice).

**Sources:** [htdocs/core/class/commonobject.class.php:4544-4800](), [htdocs/compta/facture/card.php:3800-3900]()

---

## CRUD Implementation in CommonObject

The `CommonObject` class provides the base implementation for the data flow between the UI and the Database.

```mermaid
sequenceDiagram
    participant UI as Card View (PHP)
    participant OBJ as CommonObject (Class)
    participant DB as Database (SQL)
    participant TRG as Trigger System

    UI->>OBJ: fetch($id)
    OBJ->>DB: SELECT * FROM llx_table WHERE rowid = $id
    DB-->>OBJ: Result Set
    OBJ->>UI: Populate $object properties

    UI->>OBJ: update($user)
    OBJ->>TRG: call_trigger('OBJECT_MODIFY')
    OBJ->>DB: UPDATE llx_table SET fields...
    DB-->>OBJ: Success/Failure
    OBJ-->>UI: Return Code
```

**Key CRUD Methods:**
- **fetch()**: Loads data into the object instance. [htdocs/core/class/commonobject.class.php:1186]()
- **create()**: Inserts a new record. [htdocs/core/class/commonobject.class.php:1000]()
- **update()**: Persists changes to an existing record. [htdocs/core/class/commonobject.class.php:1500]()
- **delete()**: Removes the record, often checking for foreign key constraints. [htdocs/core/class/commonobject.class.php:1800]()

**Sources:** [htdocs/core/class/commonobject.class.php:1000-2000](), [htdocs/compta/facture/class/facture.class.php:66-240](), [htdocs/commande/class/commande.class.php:51-280]()

---

## Field Rendering with editfieldkey/editfieldval

Card views use the `Form` class to render labels and values consistently, supporting inline editing features.

[htdocs/compta/facture/card.php:1500-1600]()
```php
// Display a field with an edit icon
print '<tr><td>';
print $form->editfieldkey("Label", 'fieldname', $value, $object, $usercancreate);
print '</td><td>';
print $form->editfieldval("Label", 'fieldname', $value, $object, $usercancreate, 'string');
print '</td></tr>';
```

**Sources:** [htdocs/compta/facture/card.php:1500-1600](), [htdocs/comm/propal/card.php:1500-1600](), [htdocs/commande/card.php:1500-1600]()

---

## Sources Summary

- **Card Logic**: [htdocs/compta/facture/card.php](), [htdocs/comm/propal/card.php](), [htdocs/commande/card.php](), [htdocs/fourn/commande/card.php]()
- **Base Architecture**: [htdocs/core/class/commonobject.class.php]()
- **CRUD Helpers**: [htdocs/core/actions_addupdatedelete.inc.php](), [htdocs/core/actions_fetchobject.inc.php]()
- **Entity Classes**: [htdocs/compta/facture/class/facture.class.php](), [htdocs/commande/class/commande.class.php](), [htdocs/comm/propal/class/propal.class.php](), [htdocs/fourn/class/fournisseur.commande.class.php]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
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



**Purpose**: This document describes Dolibarr's dynamic theming system, which generates CSS stylesheets via PHP, supports multiple themes, enables user-level color customization, and provides automatic dark mode support. The system allows administrators and users to personalize the application's visual appearance without modifying static CSS files.

**Scope**: Covers theme structure, CSS generation pipeline, color customization, dark mode, and configuration hierarchy. For UI component rendering, see [Form Generation](#6.1). For JavaScript integration, see [JavaScript Architecture](#6.5).

## Architecture Overview

The theming system generates CSS dynamically by executing PHP files that output stylesheets. This approach enables runtime customization based on user preferences and global configuration.

Title: Theming System Data Flow
```mermaid
graph TB
    subgraph "Request Flow"
        Browser["Browser Request"]
        StyleCSS["style.css.php<br/>(Entry Point)"]
        ThemeVars["theme_vars.inc.php<br/>(Variable Definitions)"]
        GlobalInc["global.inc.php<br/>(CSS Rules)"]
        Output["Generated CSS<br/>(text/css)"]
    end
    
    subgraph "Configuration Sources"
        ConfFile["conf.php<br/>$dolibarr_main_*"]
        GlobalConf["llx_const<br/>$conf->global->THEME_*"]
        UserConf["llx_user<br/>$user->conf->THEME_*"]
    end
    
    subgraph "Customization Logic"
        PersonalizedCheck{"THEME_ELDY_ENABLE_<br/>PERSONALIZED?"}
        GlobalColors["Use Global Colors"]
        UserColors["Use User Colors"]
        DefaultColors["Use Theme Defaults"]
    end
    
    Browser -->|GET /theme/eldy/style.css.php| StyleCSS
    StyleCSS --> ThemeVars
    ThemeVars --> ConfFile
    ThemeVars --> GlobalConf
    ThemeVars --> UserConf
    
    ThemeVars --> PersonalizedCheck
    PersonalizedCheck -->|Yes| UserColors
    PersonalizedCheck -->|No| GlobalColors
    UserColors --> GlobalInc
    GlobalColors --> GlobalInc
    DefaultColors --> GlobalInc
    
    StyleCSS --> GlobalInc
    GlobalInc --> Output
    Output -->|Cache-Control: max-age=10800| Browser
    
    subgraph "Dark Mode"
        Output --> MediaQuery["@media (prefers-color-scheme: dark)"]
        MediaQuery --> DarkCSS["Dark Mode CSS Variables"]
    end
```

**Sources**: 
- [htdocs/theme/eldy/style.css.php:1-186]()
- [htdocs/theme/md/style.css.php:1-189]()
- [htdocs/theme/eldy/global.inc.php:1-160]()

## Theme Structure

Each theme is organized as a directory under `htdocs/theme/` with a standardized file structure. The system primarily supports two core themes: **Eldy** (Standard) and **MD** (Material Design).

Title: Theme File Hierarchy
```mermaid
graph LR
    ThemeDir["htdocs/theme/{theme}/"]
    
    ThemeDir --> StyleCSS["style.css.php<br/>(Entry point)"]
    ThemeDir --> ThemeVars["theme_vars.inc.php<br/>(Variables)"]
    ThemeDir --> GlobalInc["global.inc.php<br/>(CSS rules)"]
    ThemeDir --> ImgDir["img/<br/>(Icons, backgrounds)"]
    ThemeDir --> BadgesInc["badges.inc.php<br/>(Status colors)"]
    ThemeDir --> DropdownInc["dropdown.inc.php<br/>(Menu styles)"]
    
    StyleCSS --> |"includes"| ThemeVars
    StyleCSS --> |"includes"| MainInc["../../main.inc.php"]
    StyleCSS --> |"includes"| GlobalInc
    
    ThemeVars --> |"defines"| ColorVars["$colorbackbody<br/>$colorbackhmenu1<br/>$colortextlink<br/>..."]
    
    GlobalInc --> |"uses"| ColorVars
    GlobalInc --> |"outputs"| CSSRules[":root CSS variables<br/>Selector rules<br/>Media queries"]
```

**Key Files**:
- `style.css.php`: Entry point that sets HTTP headers via `top_httphead('text/css')`, loads configuration, and includes theme components [htdocs/theme/eldy/style.css.php:157-163]().
- `theme_vars.inc.php`: Defines default color/font variables using RGB triplets [htdocs/theme/eldy/theme_vars.inc.php:52-80]().
- `global.inc.php`: Contains the primary CSS rules, mapping PHP variables to CSS custom properties (variables) [htdocs/theme/eldy/global.inc.php:168-185]().
- `badges.inc.php`: Specialized file for the badge-status system, defining colors for different object states [htdocs/theme/eldy/badges.inc.php:1-100]().
- `btn.inc.php`: Contains button-specific styles and dark mode overrides for actions [htdocs/theme/eldy/btn.inc.php:51-82]().

**Sources**:
- [htdocs/theme/eldy/style.css.php:55-210]()
- [htdocs/theme/md/style.css.php:55-200]()
- [htdocs/theme/eldy/theme_vars.inc.php:1-129]()

## Dynamic CSS Generation Process

The CSS generation pipeline executes on every stylesheet request, utilizing the `ISLOADEDBYSTEELSHEET` constant to ensure security and proper inclusion order.

Title: CSS Generation Sequence
```mermaid
sequenceDiagram
    participant Browser
    participant StyleCSS as style.css.php
    participant ThemeVars as theme_vars.inc.php
    participant MasterInc as master.inc.php
    participant GlobalInc as global.inc.php
    
    Browser->>StyleCSS: GET /theme/eldy/style.css.php
    StyleCSS->>StyleCSS: Define ISLOADEDBYSTEELSHEET
    StyleCSS->>ThemeVars: require theme_vars.inc.php
    ThemeVars->>ThemeVars: Set default RGB variables
    
    StyleCSS->>MasterInc: require main.inc.php
    Note over MasterInc: Loads $conf and $user
    
    StyleCSS->>StyleCSS: top_httphead('text/css')
    StyleCSS->>StyleCSS: header('Cache-Control: max-age=10800')
    
    StyleCSS->>GlobalInc: require global.inc.php
    GlobalInc->>GlobalInc: Output CSS :root { --var: rgb(...) }
    
    StyleCSS-->>Browser: text/css response
```

**Caching Strategy**:
The system uses `session_cache_limiter('public')` and `Cache-Control: max-age=10800` to prevent redundant server-side processing [htdocs/theme/eldy/style.css.php:99-160]().

**Sources**:
- [htdocs/theme/eldy/style.css.php:156-210]()
- [htdocs/theme/md/style.css.php:99-283]()

## Color Customization and Variables

Dolibarr uses RGB triplets (e.g., `255,255,255`) in PHP variables which are then printed into CSS `rgb()` functions.

### Core Theme Variables
| PHP Variable | CSS Variable | Purpose |
| :--- | :--- | :--- |
| `$colorbackhmenu1` | `--colorbackhmenu1` | Top menu background [htdocs/theme/eldy/global.inc.php:169]() |
| `$colorbackvmenu1` | `--colorbackvmenu1` | Vertical menu background [htdocs/theme/eldy/global.inc.php:170]() |
| `$colorbackbody` | `--colorbackbody` | Main body background [htdocs/theme/eldy/global.inc.php:181]() |
| `$colortextlink` | `--btncolortext` | Link and button text color [htdocs/theme/eldy/btn.inc.php:52]() |
| `$butactionbg` | `--butactionbg` | Action button background [htdocs/theme/eldy/btn.inc.php:57]() |

**Sources**:
- [htdocs/theme/eldy/theme_vars.inc.php:51-80]()
- [htdocs/theme/eldy/global.inc.php:168-185]()
- [htdocs/theme/eldy/btn.inc.php:51-60]()

## Dark Mode Support

Dark mode is handled by detecting the `THEME_DARKMODEENABLED` global or user preference. It utilizes the `@media (prefers-color-scheme: dark)` query or a forced override.

Title: Dark Mode Entity Mapping
```mermaid
classDiagram
    class DarkModeLogic {
        +THEME_DARKMODEENABLED: int
        +getDolGlobalInt()
        +getDolUserInt()
    }
    class CSS_Overrides {
        +--colorbackbody: rgb(26,27,27)
        +--btncolorbg: rgb(26,27,27)
        +--butactionbg: rgb(173,140,79)
    }
    DarkModeLogic --> CSS_Overrides : generates
```

When enabled, the system prints a block of CSS variable redefinitions [htdocs/theme/eldy/btn.inc.php:62-82]():
- `0`: Disabled.
- `1`: Auto (detects browser preference via `prefers-color-scheme`).
- `2`: Forced (always active).

**Sources**:
- [htdocs/theme/eldy/btn.inc.php:62-82]()
- [htdocs/theme/eldy/style.css.php:173-175]()

## Badge and Status System

Dolibarr implements a dynamic badge system for statuses (Draft, Validated, Approved, etc.). These colors are defined in `theme_vars.inc.php` and rendered via `badges.inc.php`.

| Status Variable | Default Hex | Meaning |
| :--- | :--- | :--- |
| `$badgeStatus0` | `#cbd3d3` | Draft [htdocs/theme/eldy/theme_vars.inc.php:109]() |
| `$badgeStatus1` | `#bc9526` | Validated [htdocs/theme/eldy/theme_vars.inc.php:110]() |
| `$badgeStatus4` | `#25a580` | Processed/Ok [htdocs/theme/eldy/theme_vars.inc.php:114]() |
| `$badgeStatus8` | `#994013` | Canceled/Danger [htdocs/theme/eldy/theme_vars.inc.php:119]() |

The system also includes specific adjustments for colorblind users when `MAIN_OPTIMIZEFORCOLORBLIND` is set [htdocs/theme/eldy/theme_vars.inc.php:38-45]().

**Sources**:
- [htdocs/theme/eldy/theme_vars.inc.php:105-129]()
- [htdocs/theme/eldy/badges.inc.php:1-50]()

## Component Specifics: Eldy vs MD

### Eldy Theme
Eldy uses a classic ERP layout with a top menu (`hmenu`) and a left vertical menu (`vmenu`). It defines specific border-radius settings based on `THEME_ELDY_USEBORDERONTABLE` [htdocs/theme/eldy/global.inc.php:159]().

### MD (Material Design) Theme
The MD theme implements Material Design principles. It handles user photo offsets in the top login dropdown differently, calculating an offset if `user->photo` is empty [htdocs/theme/md/dropdown.inc.php:10](). It also uses fixed positioning for login block tools [htdocs/theme/md/dropdown.inc.php:62-66]().

**Sources**:
- [htdocs/theme/eldy/global.inc.php:29-160]()
- [htdocs/theme/md/dropdown.inc.php:1-100]()
- [htdocs/theme/md/style.css.php:1-200]()

## User Preferences and Bookmarks

The theming system integrates with user preferences such as bookmarks. The function `printDropdownBookmarksList()` generates a searchable dropdown menu within the top bar [htdocs/bookmarks/bookmarks.lib.php:31-134]().

Title: Navigation and Preference Entities
```mermaid
classDiagram
    class MenuManager {
        +loadMenu()
        +showmenu()
    }
    class BookmarkLibrary {
        +printDropdownBookmarksList()
    }
    class UserPreferences {
        +conf: object
        +loadPersonalConf()
    }
    UserPreferences --> MenuManager : influences
    BookmarkLibrary --> UserPreferences : filters by fk_user
```

**Sources**:
- [htdocs/bookmarks/bookmarks.lib.php:31-134]()
- [htdocs/theme/eldy/dropdown.inc.php:51-100]()
- [htdocs/main.inc.php:149-160]()

---

# Page: JavaScript Architecture

# JavaScript Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/contact/ajax/contact.php](htdocs/contact/ajax/contact.php)
- [htdocs/core/ajax/check_notifications.php](htdocs/core/ajax/check_notifications.php)
- [htdocs/core/ajax/selectobject.php](htdocs/core/ajax/selectobject.php)
- [htdocs/core/ajax/ziptown.php](htdocs/core/ajax/ziptown.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/js/lib_foot.js.php](htdocs/core/js/lib_foot.js.php)
- [htdocs/core/js/lib_gravatar.js.php](htdocs/core/js/lib_gravatar.js.php)
- [htdocs/core/js/lib_head.js.php](htdocs/core/js/lib_head.js.php)
- [htdocs/core/js/lib_notification.js.php](htdocs/core/js/lib_notification.js.php)
- [htdocs/core/lib/ajax.lib.php](htdocs/core/lib/ajax.lib.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/tpl/objectline_create.tpl.php](htdocs/core/tpl/objectline_create.tpl.php)
- [htdocs/core/tpl/objectline_edit.tpl.php](htdocs/core/tpl/objectline_edit.tpl.php)
- [htdocs/core/tpl/objectline_title.tpl.php](htdocs/core/tpl/objectline_title.tpl.php)
- [htdocs/core/tpl/objectline_view.tpl.php](htdocs/core/tpl/objectline_view.tpl.php)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/product/ajax/products.php](htdocs/product/ajax/products.php)
- [htdocs/projet/ajax/projects.php](htdocs/projet/ajax/projects.php)
- [htdocs/salaries/ajax/ajaxsalaries.php](htdocs/salaries/ajax/ajaxsalaries.php)
- [htdocs/societe/ajax/ajaxcompanies.php](htdocs/societe/ajax/ajaxcompanies.php)
- [htdocs/societe/ajax/company.php](htdocs/societe/ajax/company.php)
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



## Purpose and Scope

This page documents Dolibarr's client-side JavaScript architecture, including core library dependencies (jQuery), utility functions, AJAX communication patterns, and the integration between PHP-generated JavaScript and client-side execution. The focus is on how JavaScript enhances the UI through autocomplete, date pickers, loading indicators, and asynchronous data loading.

For information about server-side form generation that produces JavaScript controls, see [Form Generation](#6.1). For theme-specific CSS and visual styling, see [Theming System](#6.4).

---

## Core JavaScript File Structure

Dolibarr's JavaScript is organized into several PHP-generated `.js.php` files that output JavaScript dynamically based on configuration and user language preferences.

Title: JavaScript Loading and Execution Flow
```mermaid
graph TB
    HEAD["Page <head>"]
    BODY["Page <body>"]
    FOOTER["Page Footer"]
    
    HEAD --> LIBHEAD["lib_head.js.php"]
    FOOTER --> LIBFOOT["lib_foot.js.php"]
    FOOTER --> LIBNOTIF["lib_notification.js.php"]
    FOOTER --> LIBGRAV["lib_gravatar.js.php"]
    
    LIBHEAD --> JQUERY["jQuery Library"]
    LIBHEAD --> JQUERYUI["jQuery UI"]
    LIBHEAD --> TRANSLATIONS["Translation Arrays<br/>tradMonths, tradDays"]
    LIBHEAD --> UTILITIES["Utility Functions<br/>dolBlockUI, dolUnblockUI"]
    LIBHEAD --> DATEPICKER["DatePicker Init"]
    
    LIBFOOT --> POSTLOAD["Post-load Init"]
    LIBNOTIF --> NOTIFICATIONS["Notification Polling"]
    LIBGRAV --> GRAVATAR["Gravatar Display"]
```

**Key Files:**

| File | Purpose | Loaded |
|------|---------|--------|
| `lib_head.js.php` | Core JavaScript library with jQuery setup, utilities, translations | `<head>` section |
| `lib_foot.js.php` | Post-page-load initialization | Before `</body>` |
| `lib_notification.js.php` | Browser notification polling system | Footer (if enabled) |
| `lib_gravatar.js.php` | Gravatar image loading | Footer (if enabled) |

**Sources:**
- [htdocs/core/js/lib_head.js.php:24-27]()
- [htdocs/core/js/lib_foot.js.php:1-100]()
- [htdocs/core/js/lib_notification.js.php:1-300]()
- [htdocs/core/js/lib_gravatar.js.php:1-100]()

---

## jQuery Foundation and Initialization

Dolibarr relies on **jQuery** and **jQuery UI** as its core JavaScript framework. These libraries are loaded before `lib_head.js.php`.

Title: Core JS Initialization Sequence
```mermaid
sequenceDiagram
    participant Browser
    participant Page as PHP Page
    participant jQuery as jQuery Core
    participant jQueryUI as jQuery UI
    participant LibHead as lib_head.js.php
    
    Browser->>Page: Load page
    Page->>jQuery: Load jquery.js
    Page->>jQueryUI: Load jquery-ui.js
    Page->>LibHead: Load lib_head.js.php
    
    LibHead->>LibHead: Define tradMonths, tradDays
    LibHead->>LibHead: Define dolBlockUI(), dolUnblockUI()
    LibHead->>jQueryUI: Configure $.datepicker.setDefaults()
```

The `lib_head.js.php` file performs critical initialization:

1. **Translations**: Defines arrays for months and days using the `$langs` object [htdocs/core/js/lib_head.js.php:80-138]().
2. **Date Picker**: Sets global defaults for the jQuery UI datepicker [htdocs/core/js/lib_head.js.php:184-191]().
3. **Regional Settings**: Configures `$.datepicker.regional` based on the user's language [htdocs/core/js/lib_head.js.php:194-211]().

**Sources:**
- [htdocs/core/js/lib_head.js.php:80-211]()

---

## Translation Arrays for Localization

JavaScript needs access to translated strings for date pickers and UI feedback. Dolibarr generates these in PHP and outputs them as JavaScript variables.

**Translation Variables Exported:**

| Variable | Contents | Usage |
|----------|----------|-------|
| `tradMonths` | Array of 12 month names | Date picker month display [htdocs/core/js/lib_head.js.php:80-93]() |
| `tradMonthsShort` | Array of 12 abbreviated month names | Compact date displays [htdocs/core/js/lib_head.js.php:95-108]() |
| `tradDays` | Array of 7 day names | Date picker day-of-week display [htdocs/core/js/lib_head.js.php:110-118]() |
| `tradDaysMin` | Array of 7 minimal day abbreviations | Mobile-friendly calendars [htdocs/core/js/lib_head.js.php:130-138]() |

**Sources:**
- [htdocs/core/js/lib_head.js.php:80-180]()

---

## Utility Functions

### Loading Indicators: dolBlockUI and dolUnblockUI

Dolibarr provides `dolBlockUI()` and `dolUnblockUI()` to manage a modal loading overlay. This is used during long-running AJAX operations or form submissions.

Title: UI Blocking Mechanism
```mermaid
graph LR
    CALLER["JS Code"] --> dolBlockUI["dolBlockUI(message, indicatorUrl)"]
    dolBlockUI --> DIV["#dol-block-ui"]
    DIV --> DISPLAY["display: flex"]
    
    CALLER2["JS Code"] --> dolUnblockUI["dolUnblockUI()"]
    dolUnblockUI --> HIDE["display: none"]
```

**Function Signatures:**

```javascript
// Block the UI with a loading message and spinner
function dolBlockUI(message = 'Loading...', indicatorUrl = '...') [htdocs/core/js/lib_head.js.php:158-168]()

// Unblock the UI
function dolUnblockUI() [htdocs/core/js/lib_head.js.php:169-171]()
```

**Sources:**
- [htdocs/core/js/lib_head.js.php:158-171]()

---

## AJAX Architecture and Patterns

### AJAX Autocomplete Pattern

The core mechanism for searching entities (Products, Third Parties, etc.) is the `ajax_autocompleter` function. It binds a hidden ID field to a visible search input field.

Title: Autocomplete Data Flow
```mermaid
sequenceDiagram
    participant User
    participant Input as "input#search_htmlname"
    participant Hidden as "input#htmlname"
    participant PHP as "ajax.lib.php"
    participant Endpoint as "ajaxcompanies.php"
    
    User->>Input: Types "abc"
    Input->>PHP: jQuery UI Autocomplete Trigger
    PHP->>Endpoint: GET request with term
    Endpoint-->>PHP: JSON [{key, value, label}]
    PHP-->>Input: Render Dropdown
    User->>Input: Selects Item
    Input->>Hidden: Update .val(item.key)
    Input->>Input: Trigger "change"
```

**Key Implementation Details:**
- **Clear on Type**: When a user types in the search field, the hidden ID field is cleared to ensure data integrity [htdocs/core/lib/ajax.lib.php:78-85]().
- **Secondary Actions**: The `options` array allows resetting other fields or updating textareas (including CKEditor) upon selection [htdocs/core/lib/ajax.lib.php:101-119]().
- **Source Function**: Uses `$.get` to fetch data from the provided URL, mapping results to the autocomplete format [htdocs/core/lib/ajax.lib.php:124-132]().

**Sources:**
- [htdocs/core/lib/ajax.lib.php:30-150]()
- [htdocs/core/class/html.form.class.php:151-166]()

---

## AJAX Row Editing

Dolibarr supports dynamic row management for document lines (Invoices, Orders, etc.) using templates and AJAX.

Title: Document Line Lifecycle
```mermaid
graph TD
    VIEW["objectline_view.tpl.php"]
    EDIT["objectline_edit.tpl.php"]
    CREATE["objectline_create.tpl.php"]
    
    VIEW -- "Click Edit" --> EDIT
    EDIT -- "Save (AJAX)" --> VIEW
    CREATE -- "Add Line" --> VIEW
```

**Templates:**
- `objectline_view.tpl.php`: Displays a single line in read-only mode [htdocs/core/tpl/objectline_view.tpl.php:129]().
- `objectline_edit.tpl.php`: Renders an editable row within the table [htdocs/core/tpl/objectline_edit.tpl.php:117]().
- `objectline_create.tpl.php`: The "Add New Line" interface at the bottom of lists [htdocs/core/tpl/objectline_create.tpl.php:133]().

**AJAX Integration:**
The system uses hidden fields like `lineid`, `product_type`, and `special_code` to track line metadata during AJAX transitions [htdocs/core/tpl/objectline_edit.tpl.php:127-130]().

**Sources:**
- [htdocs/core/tpl/objectline_view.tpl.php:1-130]()
- [htdocs/core/tpl/objectline_edit.tpl.php:1-130]()
- [htdocs/core/tpl/objectline_create.tpl.php:1-133]()

---

## Notification Polling

Dolibarr implements an asynchronous notification checker that polls the server at regular intervals.

Title: Notification Polling System
```mermaid
graph LR
    JS["lib_notification.js.php"] --> AJAX["core/ajax/check_notifications.php"]
    AJAX --> DB["llx_notify_def"]
    DB --> JSON["JSON Response"]
    JSON --> UI["Update Bell Icon / Show Popup"]
```

The polling logic is contained in `lib_notification.js.php` and communicates with the `check_notifications.php` endpoint to retrieve pending alerts for the current user.

**Sources:**
- [htdocs/core/js/lib_notification.js.php:1-100]()
- [htdocs/core/ajax/check_notifications.php:1-50]()

---

## Key Functions Summary

| Function | File | Description |
| :--- | :--- | :--- |
| `ajax_autocompleter()` | `core/lib/ajax.lib.php` | Transforms a text input into an AJAX-powered autocomplete field [htdocs/core/lib/ajax.lib.php:49](). |
| `dolBlockUI()` | `core/js/lib_head.js.php` | Displays the "Loading..." modal overlay [htdocs/core/js/lib_head.js.php:158](). |
| `dolUnblockUI()` | `core/js/lib_head.js.php` | Hides the modal overlay [htdocs/core/js/lib_head.js.php:169](). |
| `editfieldkey()` | `core/class/html.form.class.php` | Generates the HTML for an editable field key [htdocs/core/class/html.form.class.php:151](). |
| `editfieldval()` | `core/class/html.form.class.php` | Generates the HTML for an editable field value [htdocs/core/class/html.form.class.php:336](). |

**Sources:**
- [htdocs/core/lib/ajax.lib.php:49-50]()
- [htdocs/core/js/lib_head.js.php:158-171]()
- [htdocs/core/class/html.form.class.php:151-336]()

---

# Page: Document Generation

# Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/pdf.php](htdocs/admin/pdf.php)
- [htdocs/admin/pdf_other.php](htdocs/admin/pdf_other.php)
- [htdocs/core/class/commondocgenerator.class.php](htdocs/core/class/commondocgenerator.class.php)
- [htdocs/core/lib/pdf.lib.php](htdocs/core/lib/pdf.lib.php)
- [htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php](htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php)
- [htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php](htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php)
- [htdocs/core/modules/cheque/doc/pdf_blochet.class.php](htdocs/core/modules/cheque/doc/pdf_blochet.class.php)
- [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php](htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php)
- [htdocs/core/modules/commande/doc/pdf_einstein.modules.php](htdocs/core/modules/commande/doc/pdf_einstein.modules.php)
- [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php](htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php)
- [htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php](htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php)
- [htdocs/core/modules/contract/doc/pdf_strato.modules.php](htdocs/core/modules/contract/doc/pdf_strato.modules.php)
- [htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php](htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php](htdocs/core/modules/expedition/doc/pdf_espadon.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_merou.modules.php](htdocs/core/modules/expedition/doc/pdf_merou.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_rouget.modules.php](htdocs/core/modules/expedition/doc/pdf_rouget.modules.php)
- [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php](htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php)
- [htdocs/core/modules/facture/doc/pdf_octopus.modules.php](htdocs/core/modules/facture/doc/pdf_octopus.modules.php)
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php](htdocs/core/modules/facture/doc/pdf_sponge.modules.php)
- [htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php](htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php)
- [htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php](htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php)
- [htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php](htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php)
- [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php](htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php)
- [htdocs/core/modules/project/doc/pdf_baleine.modules.php](htdocs/core/modules/project/doc/pdf_baleine.modules.php)
- [htdocs/core/modules/project/doc/pdf_beluga.modules.php](htdocs/core/modules/project/doc/pdf_beluga.modules.php)
- [htdocs/core/modules/project/doc/pdf_timespent.modules.php](htdocs/core/modules/project/doc/pdf_timespent.modules.php)
- [htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php](htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php)
- [htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php](htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php)
- [htdocs/core/modules/propale/doc/pdf_azur.modules.php](htdocs/core/modules/propale/doc/pdf_azur.modules.php)
- [htdocs/core/modules/propale/doc/pdf_cyan.modules.php](htdocs/core/modules/propale/doc/pdf_cyan.modules.php)
- [htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php](htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php)
- [htdocs/core/modules/reception/doc/pdf_squille.modules.php](htdocs/core/modules/reception/doc/pdf_squille.modules.php)
- [htdocs/core/modules/societe/doc/doc_generic_odt.modules.php](htdocs/core/modules/societe/doc/doc_generic_odt.modules.php)
- [htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php](htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php](htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php](htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php)
- [htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php](htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php](htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php](htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php](htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php](htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php)
- [htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php](htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php)
- [htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php](htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php)
- [htdocs/includes/odtphp/Segment.php](htdocs/includes/odtphp/Segment.php)
- [htdocs/includes/odtphp/SegmentIterator.php](htdocs/includes/odtphp/SegmentIterator.php)
- [htdocs/includes/odtphp/odf.php](htdocs/includes/odtphp/odf.php)
- [htdocs/includes/odtphp/zip/PclZipProxy.php](htdocs/includes/odtphp/zip/PclZipProxy.php)
- [htdocs/includes/odtphp/zip/PhpZipProxy.php](htdocs/includes/odtphp/zip/PhpZipProxy.php)
- [htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php](htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php)
- [htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php](htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php)
- [htdocs/societe/admin/societe.php](htdocs/societe/admin/societe.php)
- [scripts/odt2pdf/odt2pdf.sh](scripts/odt2pdf/odt2pdf.sh)
- [test/phpunit/ODFTest.php](test/phpunit/ODFTest.php)

</details>



## Purpose and Scope

This document describes Dolibarr's document generation system, which transforms business objects (invoices, orders, proposals, contracts, shipments) into formatted PDF or ODT documents. The system handles model selection, template rendering via the `CommonDocGenerator` base class, multi-language output, and file storage.

This is a **PARENT** page. For deep technical details, see:
- [PDF Generation](#7.1) — Covers `pdf.lib.php` helper functions, `CommonDocGenerator` base class, specific PDF models (crabe, sponge, cyan, azur, eratosthene), and TCPDF integration.
- [ODT and Other Document Formats](#7.2) — Covers ODT template generation using the `odtphp` library and `doc_generic_*_odt` modules.

---

## System Architecture

The document generation system bridges business logic with rendering engines. Most generation logic resides in `htdocs/core/modules/{module}/doc/`.

### Logic to Code Mapping

The following diagram maps high-level generation concepts to specific code entities within the Dolibarr codebase.

**Document Generation Pipeline**
```mermaid
graph TB
    subgraph "Natural Language Space"
        PDF_REQ["Request PDF Generation"]
        ODT_REQ["Request ODT Generation"]
        TPL_VARS["Substitution Variables"]
    end

    subgraph "Code Entity Space"
        CDG["CommonDocGenerator<br/>(core/class/commondocgenerator.class.php)"]
        PDF_LIB["pdf.lib.php<br/>(core/lib/pdf.lib.php)"]
        ODF_CLASS["Odf<br/>(includes/odtphp/odf.php)"]
        
        subgraph "PDF Models"
            SPONGE["pdf_sponge<br/>(facture/doc/pdf_sponge.modules.php)"]
            CYAN["pdf_cyan<br/>(propale/doc/pdf_cyan.modules.php)"]
            AZUR["pdf_azur<br/>(propale/doc/pdf_azur.modules.php)"]
        end

        subgraph "ODT Modules"
            GEN_INV["doc_generic_invoice_odt<br/>(facture/doc/doc_generic_invoice_odt.modules.php)"]
        end
    end

    PDF_REQ --> CDG
    ODT_REQ --> CDG
    CDG --> PDF_LIB
    CDG --> ODF_CLASS
    PDF_LIB --> SPONGE
    PDF_LIB --> CYAN
    ODF_CLASS --> GEN_INV
```

**Sources:**
- [htdocs/core/class/commondocgenerator.class.php:39-40]()
- [htdocs/core/lib/pdf.lib.php:35-37]()
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:48-49]()
- [htdocs/includes/odtphp/odf.php:31-32]()

---

## Core Infrastructure

### CommonDocGenerator Base Class
The `CommonDocGenerator` abstract class serves as the parent for all document generators (PDF, ODT, etc.). It defines the standard metadata and properties required for a document model, such as page dimensions, margins, and rendering options (e.g., logo, VAT, multi-language). [htdocs/core/class/commondocgenerator.class.php:39-100]()

### PDF Generation Helpers
The `pdf.lib.php` library provides global utility functions for the PDF system:
- `pdf_getFormat()`: Retrieves paper format (A4, US Letter) from setup or autodetection. [htdocs/core/lib/pdf.lib.php:87-119]()
- `pdf_getInstance()`: Initializes the `TCPDF` or `TCPDI` instance with standard Dolibarr margins and constants. [htdocs/core/lib/pdf.lib.php:129-173]()
- `pdf_admin_prepare_head()`: Prepares the administration tabs for PDF configuration. [htdocs/core/lib/pdf.lib.php:49-77]()

---

## PDF Generation (Models and TCPDF)

Dolibarr uses **TCPDF** as the primary engine for PDF generation. Each business module includes one or more "models" (named after aquatic life or scientists) that define the layout.

### Common PDF Models
| Model Name | Module | Class Name | File Path |
|:---|:---|:---|:---|
| **Sponge** | Invoices | `pdf_sponge` | [htdocs/core/modules/facture/doc/pdf_sponge.modules.php]() |
| **Cyan** | Proposals | `pdf_cyan` | [htdocs/core/modules/propale/doc/pdf_cyan.modules.php]() |
| **Azur** | Proposals | `pdf_azur` | [htdocs/core/modules/propale/doc/pdf_azur.modules.php]() |
| **Eratosthene** | Orders | `pdf_eratosthene` | [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php]() |
| **Einstein** | Orders | `pdf_einstein` | [htdocs/core/modules/commande/doc/pdf_einstein.modules.php]() |
| **Espadon** | Shipments | `pdf_espadon` | [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php]() |
| **Aurore** | Supplier Proposals | `pdf_aurore` | [htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php]() |

### Rendering Pipeline
The typical flow involves the business object calling the `write_file()` method of a model. The model then:
1. Sets up the PDF instance via `pdf_getInstance()`. [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:203-220]()
2. Renders headers, addresses, and logos.
3. Loops through lines (products/services) to render the main table.
4. Adds totals, VAT summaries, and footers.

For details, see [PDF Generation](#7.1).

**Sources:**
- [htdocs/core/lib/pdf.lib.php:129-173]()
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:136-159]()
- [htdocs/core/modules/propale/doc/pdf_cyan.modules.php:96-120]()

---

## ODT and Other Document Formats

For users requiring high levels of visual customization without editing PHP code, Dolibarr supports **OpenDocument (ODT)** templates.

### The ODT Engine
The system uses the `odtphp` library (specifically the `Odf` class) to load `.odt` files, substitute variables (e.g., `{object_ref}`, `{company_name}`), and save the result. [htdocs/includes/odtphp/odf.php:31-180]()

### Generic ODT Modules
Most modules include a `doc_generic_*_odt.modules.php` file which acts as the bridge between the Dolibarr object and the `Odf` substitution engine.
- **Invoices:** `doc_generic_invoice_odt` [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php]()
- **Orders:** `doc_generic_order_odt` [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php]()
- **Projects:** `doc_generic_project_odt` [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php]()

For details, see [ODT and Other Document Formats](#7.2).

---

## Administration and Configuration

The global PDF configuration is managed via `htdocs/admin/pdf.php`. This page allows administrators to set:
- Default paper format (`MAIN_PDF_FORMAT`). [htdocs/admin/pdf.php:70-72]()
- Global margins (Left, Right, Top, Bottom). [htdocs/admin/pdf.php:74-85]()
- Professional ID visibility in addresses (ProfId1 to ProfId6). [htdocs/admin/pdf.php:87-104]()
- Hide details/descriptions/references globally. [htdocs/admin/pdf.php:138-146]()

**Sources:**
- [htdocs/admin/pdf.php:1-160]()
- [htdocs/core/lib/pdf.lib.php:49-77]()

---

# Page: PDF Generation

# PDF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/pdf.php](htdocs/admin/pdf.php)
- [htdocs/admin/pdf_other.php](htdocs/admin/pdf_other.php)
- [htdocs/core/class/commondocgenerator.class.php](htdocs/core/class/commondocgenerator.class.php)
- [htdocs/core/lib/pdf.lib.php](htdocs/core/lib/pdf.lib.php)
- [htdocs/core/modules/commande/doc/pdf_einstein.modules.php](htdocs/core/modules/commande/doc/pdf_einstein.modules.php)
- [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php](htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php)
- [htdocs/core/modules/contract/doc/pdf_strato.modules.php](htdocs/core/modules/contract/doc/pdf_strato.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php](htdocs/core/modules/expedition/doc/pdf_espadon.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_merou.modules.php](htdocs/core/modules/expedition/doc/pdf_merou.modules.php)
- [htdocs/core/modules/expedition/doc/pdf_rouget.modules.php](htdocs/core/modules/expedition/doc/pdf_rouget.modules.php)
- [htdocs/core/modules/facture/doc/pdf_octopus.modules.php](htdocs/core/modules/facture/doc/pdf_octopus.modules.php)
- [htdocs/core/modules/facture/doc/pdf_sponge.modules.php](htdocs/core/modules/facture/doc/pdf_sponge.modules.php)
- [htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php](htdocs/core/modules/fichinter/doc/pdf_soleil.modules.php)
- [htdocs/core/modules/propale/doc/pdf_azur.modules.php](htdocs/core/modules/propale/doc/pdf_azur.modules.php)
- [htdocs/core/modules/propale/doc/pdf_cyan.modules.php](htdocs/core/modules/propale/doc/pdf_cyan.modules.php)
- [htdocs/core/modules/reception/doc/pdf_squille.modules.php](htdocs/core/modules/reception/doc/pdf_squille.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php](htdocs/core/modules/supplier_invoice/doc/pdf_canelle.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php](htdocs/core/modules/supplier_order/doc/pdf_cornas.modules.php)
- [htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php](htdocs/core/modules/supplier_order/doc/pdf_muscadet.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php](htdocs/core/modules/supplier_proposal/doc/pdf_aurore.modules.php)

</details>



The PDF generation system in Dolibarr is a robust framework built on top of the **TCPDF** library, designed to transform business objects (Invoices, Proposals, Orders, etc.) into professional documents. The architecture relies on a clear separation between core helper functions, a base class for document generation, and specific "Models" (templates) that define the visual layout.

## 1. Core PDF Library (`pdf.lib.php`)

The `pdf.lib.php` file provides the essential utility functions used by all PDF models to interact with the TCPDF engine and manage system-wide PDF settings.

### Key Functions
*   **`pdf_getInstance($format, $metric, $pagetype)`**: The primary entry point for obtaining a PDF object. It initializes the TCPDF/TCPDI environment, sets default margins, and configures constants like `K_PATH_CACHE` [htdocs/core/lib/pdf.lib.php:129-170](). It uses the **TCPDI** extension by default to allow for merging existing PDF files [htdocs/core/lib/pdf.lib.php:176-180]().
*   **`pdf_getFormat($outputlangs, $mode)`**: Retrieves the paper format (A4, US Letter, etc.) from the database table `c_paper_format` based on the global setting `MAIN_PDF_FORMAT` [htdocs/core/lib/pdf.lib.php:87-118]().
*   **`pdf_getPDFFont($outputlangs)`**: Determines the correct font family (e.g., 'helvetica', 'freeserif') based on the target language to ensure UTF-8 characters are rendered correctly [htdocs/core/lib/pdf.lib.php:246-278]().
*   **`pdf_writelinedesc(...)`**: A high-level helper used by models to print the description of a product or service line, handling HTML parsing and multi-line alignment [htdocs/core/lib/pdf.lib.php:1010-1014]().

### Sources
Sources: [htdocs/core/lib/pdf.lib.php:1-118](), [htdocs/core/lib/pdf.lib.php:129-180](), [htdocs/core/lib/pdf.lib.php:246-278]().

---

## 2. Architecture: CommonDocGenerator

The `CommonDocGenerator` class serves as the abstract foundation for all document templates in Dolibarr. It defines the standard properties and methods required to build a document.

### Class Structure and Metadata
The class manages internal state for page dimensions, margins, and rendering options:
*   **Dimensions**: `$page_hauteur`, `$page_largeur`, and `$marge_gauche/droite/haute/basse` [htdocs/core/class/commondocgenerator.class.php:104-129]().
*   **Rendering Options**: `$option_logo`, `$option_tva`, `$option_freetext`, and `$watermark` [htdocs/core/class/commondocgenerator.class.php:137-160]().
*   **Column Management**: The `$cols` array defines the rank, width, and alignment of table columns used in the document body [htdocs/core/class/commondocgenerator.class.php:227-229]().

### Data Flow Diagram: Generation Pipeline
This diagram illustrates how a Business Object (e.g., `Facture`) is transformed into a PDF file via the Model and the Core Library.

**Document Generation Pipeline**
```mermaid
graph TD
    subgraph "Business Space"
        OBJ["Business Object (e.g. Facture)"]
    end

    subgraph "Model Space (Code Entities)"
        MDL["Model Class (e.g. pdf_sponge)"]
        BASE["ModelePDFFactures / CommonDocGenerator"]
    end

    subgraph "Core Engine"
        LIB["pdf.lib.php"]
        TCPDF["TCPDF / TCPDI Library"]
    end

    OBJ -->|passed to| MDL
    MDL --"inherits"--> BASE
    MDL -->|calls| LIB
    LIB -->|instantiates| TCPDF
    TCPDF -->|outputs| PDF[".pdf File on Disk"]
```
Sources: [htdocs/core/class/commondocgenerator.class.php:39-240](), [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:48-49]().

---

## 3. PDF Models (Templates)

Dolibarr uses named models for different business modules. These models are PHP classes that implement a `write_file()` method.

### Standard Models by Module
| Module | Model Name | Description |
| :--- | :--- | :--- |
| **Invoices** | `crabe`, `sponge` | Standard invoice layouts. `sponge` is a modern implementation using the `$cols` system [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:136-137](). |
| **Proposals** | `azur`, `cyan` | `azur` is the classic model; `cyan` is an updated version [htdocs/core/modules/propale/doc/pdf_azur.modules.php:100-101](). |
| **Orders** | `einstein`, `eratosthene` | `eratosthene` is the standard for customer orders [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php:104-105](). |
| **Shipments** | `espadon`, `rouget` | `espadon` manages delivery notes [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php:98-99](). |

### Model Implementation Pattern
A typical model class (e.g., `pdf_sponge`) follows this execution flow in its `write_file` method:
1.  **Initialization**: Load languages and set PDF metadata [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:203-230]().
2.  **Header**: Render the sender (issuer) and recipient (customer) frames [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:440-450]().
3.  **Table Header**: Define columns using `defineColumnField()` and print the header row [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:600-650]().
4.  **Lines**: Loop through `$object->lines` and print each row using `pdf_writelinedesc()` [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:800-850]().
5.  **Totals**: Calculate and display VAT, Net, and Total amounts at the bottom right [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:1100-1150]().
6.  **Footer**: Print legal information and page numbers.

### Sources
Sources: [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:48-188](), [htdocs/core/modules/propale/doc/pdf_azur.modules.php:48-172](), [htdocs/core/modules/commande/doc/pdf_eratosthene.modules.php:47-155](), [htdocs/core/modules/expedition/doc/pdf_espadon.modules.php:41-129]().

---

## 4. Configuration and Administration

PDF generation behavior is controlled via global constants and a dedicated admin interface.

### Administration Pages
*   **Global Setup**: `admin/pdf.php` allows setting the default paper format (`MAIN_PDF_FORMAT`) and global margins [htdocs/admin/pdf.php:70-85]().
*   **Module Specific**: `admin/pdf_other.php` manages specific options like hiding payment terms or showing product pictures on documents [htdocs/admin/pdf_other.php:89-97]().

### Key Global Constants
| Constant | Description | File Reference |
| :--- | :--- | :--- |
| `MAIN_PDF_FORMAT` | Default paper size (A4, Letter, etc.) | [htdocs/admin/pdf.php:71]() |
| `MAIN_USE_FPDF` | Force FPDF compatibility (ISO charset) | [htdocs/core/modules/facture/doc/pdf_sponge.modules.php:218]() |
| `MAIN_DISABLE_TCPDI` | Disables PDF merging features | [htdocs/core/lib/pdf.lib.php:176]() |
| `MAIN_PROFIDx_IN_ADDRESS` | Includes Professional IDs in the address frame | [htdocs/admin/pdf.php:87-103]() |

### Code-to-Admin Association
This diagram bridges the natural language configuration names with the internal code constants.

**PDF Configuration Mapping**
```mermaid
graph LR
    subgraph "Admin UI (Natural Language)"
        UI1["'Paper Format'"]
        UI2["'Left Margin'"]
        UI3["'Show Professional IDs'"]
        UI4["'Hide VAT Column'"]
    end

    subgraph "Code Entity Space (Constants/DB)"
        C1["MAIN_PDF_FORMAT"]
        C2["MAIN_PDF_MARGIN_LEFT"]
        C3["MAIN_PROFID1_IN_ADDRESS"]
        C4["MAIN_GENERATE_DOCUMENTS_WITHOUT_VAT"]
    end

    UI1 --- C1
    UI2 --- C2
    UI3 --- C3
    UI4 --- C4

    subgraph "Logic Controller"
        CTRL["admin/pdf.php"]
    end

    C1 & C2 & C3 & C4 --> CTRL
```
Sources: [htdocs/admin/pdf.php:70-120](), [htdocs/core/lib/pdf.lib.php:87-100]().

### PDF Tabs Management
The function `pdf_admin_prepare_head()` generates the tab navigation for the PDF administration area, linking `admin/pdf.php` (General) and `admin/pdf_other.php` (Specific Parameters) [htdocs/core/lib/pdf.lib.php:49-77]().

Sources: [htdocs/core/lib/pdf.lib.php:49-77](), [htdocs/admin/pdf.php:1-50](), [htdocs/admin/pdf_other.php:1-55]().

---

# Page: ODT and Other Document Formats

# ODT and Other Document Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php](htdocs/core/modules/asset/doc/doc_generic_asset_odt.modules.php)
- [htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php](htdocs/core/modules/bom/doc/doc_generic_bom_odt.modules.php)
- [htdocs/core/modules/cheque/doc/pdf_blochet.class.php](htdocs/core/modules/cheque/doc/pdf_blochet.class.php)
- [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php](htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php)
- [htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php](htdocs/core/modules/contract/doc/doc_generic_contract_odt.modules.php)
- [htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php](htdocs/core/modules/expedition/doc/doc_generic_shipment_odt.modules.php)
- [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php](htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php)
- [htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php](htdocs/core/modules/mrp/doc/doc_generic_mo_odt.modules.php)
- [htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php](htdocs/core/modules/product/doc/doc_generic_product_odt.modules.php)
- [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php](htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php)
- [htdocs/core/modules/project/doc/pdf_baleine.modules.php](htdocs/core/modules/project/doc/pdf_baleine.modules.php)
- [htdocs/core/modules/project/doc/pdf_beluga.modules.php](htdocs/core/modules/project/doc/pdf_beluga.modules.php)
- [htdocs/core/modules/project/doc/pdf_timespent.modules.php](htdocs/core/modules/project/doc/pdf_timespent.modules.php)
- [htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php](htdocs/core/modules/project/task/doc/doc_generic_task_odt.modules.php)
- [htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php](htdocs/core/modules/propale/doc/doc_generic_proposal_odt.modules.php)
- [htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php](htdocs/core/modules/reception/doc/doc_generic_reception_odt.modules.php)
- [htdocs/core/modules/societe/doc/doc_generic_odt.modules.php](htdocs/core/modules/societe/doc/doc_generic_odt.modules.php)
- [htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php](htdocs/core/modules/stock/doc/doc_generic_stock_odt.modules.php)
- [htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php](htdocs/core/modules/supplier_invoice/doc/doc_generic_supplier_invoice_odt.modules.php)
- [htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php](htdocs/core/modules/supplier_order/doc/doc_generic_supplier_order_odt.modules.php)
- [htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php](htdocs/core/modules/supplier_proposal/doc/doc_generic_supplier_proposal_odt.modules.php)
- [htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php](htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php)
- [htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php](htdocs/core/modules/usergroup/doc/doc_generic_usergroup_odt.modules.php)
- [htdocs/includes/odtphp/Segment.php](htdocs/includes/odtphp/Segment.php)
- [htdocs/includes/odtphp/SegmentIterator.php](htdocs/includes/odtphp/SegmentIterator.php)
- [htdocs/includes/odtphp/odf.php](htdocs/includes/odtphp/odf.php)
- [htdocs/includes/odtphp/zip/PclZipProxy.php](htdocs/includes/odtphp/zip/PclZipProxy.php)
- [htdocs/includes/odtphp/zip/PhpZipProxy.php](htdocs/includes/odtphp/zip/PhpZipProxy.php)
- [htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php](htdocs/modulebuilder/template/core/modules/mymodule/doc/doc_generic_myobject_odt.modules.php)
- [htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php](htdocs/recruitment/core/modules/recruitment/doc/doc_generic_recruitmentjobposition_odt.modules.php)
- [htdocs/societe/admin/societe.php](htdocs/societe/admin/societe.php)
- [scripts/odt2pdf/odt2pdf.sh](scripts/odt2pdf/odt2pdf.sh)
- [test/phpunit/ODFTest.php](test/phpunit/ODFTest.php)

</details>



Dolibarr supports document generation using OpenDocument Text (ODT) and OpenDocument Spreadsheet (ODS) templates. This system allows users to design document layouts in office suites like LibreOffice or Microsoft Word and use them as dynamic templates within the ERP/CRM. The core engine for this functionality is the `odtphp` library.

## ODT Generation Architecture

The ODT generation process involves loading a ZIP-compressed ODT file, modifying its internal XML structures (primarily `content.xml` and `styles.xml`), and repackaging it.

### Core Engine: odtphp

The `Odf` class in `htdocs/includes/odtphp/odf.php` is the primary interface for template manipulation.

*   **Initialization**: The constructor loads the ODT file and extracts key XML components: `content.xml`, `meta.xml`, `styles.xml`, and `META-INF/manifest.xml` [htdocs/includes/odtphp/odf.php:105-166]().
*   **Variable Substitution**: The `setVars()` method maps template tags (e.g., `{object_ref}`) to concrete values. It searches both the main content and the styles XML files [htdocs/includes/odtphp/odf.php:193-210]().
*   **Segment Handling**: For repeating elements like invoice lines, the system uses the `Segment` class. Segments are delimited in the ODT template by `[!-- BEGIN segmentname --]` and `[!-- END segmentname --]` [htdocs/includes/odtphp/odf.php:177-180]().
*   **Image Injection**: The `setImage()` method allows dynamic replacement of images by updating the `manifest.xml` and adding the image file to the ZIP archive [htdocs/includes/odtphp/odf.php:73]().

### Document Generation Data Flow

The following diagram illustrates how a business object (e.g., `Facture`) is transformed into an ODT document via the generic ODT modules.

**ODT Generation Sequence**

```mermaid
sequenceDiagram
    participant User as "User/UI"
    participant Obj as "CommonObject (e.g. Facture)"
    participant Mod as "doc_generic_invoice_odt"
    participant Odf as "Odf Class (odtphp)"
    participant Zip as "ZipProxy (PhpZipProxy)"

    User->>Obj: "generateDocument()"
    Obj->>Mod: "write_file($object, $outputlangs)"
    Mod->>Odf: "new Odf($templatePath)"
    Odf->>Zip: "open($filename)"
    Note over Mod, Odf: "Substitutions for main object"
    Mod->>Mod: "get_substitutionarray_object()"
    Mod->>Odf: "setVars($key, $value)"
    Note over Mod, Odf: "Loop through lines/segments"
    loop "Each Line"
        Mod->>Odf: "setVars() within Segment"
    end
    Mod->>Odf: "save($outputPath)"
    Odf->>Zip: "close() and compress"
    Mod-->>Obj: "Return status"
```

**Sources:** [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php:42-100](), [htdocs/includes/odtphp/odf.php:31-180](), [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php:45-102]().

## Implementation of Generic ODT Modules

Dolibarr provides specialized "generic" modules for various entities that bridge the business logic with the `odtphp` library. These classes usually inherit from a model base class (e.g., `ModelePDFFactures`).

### Key Generic Modules

| Entity | Module Class | Constant for Template Path |
| :--- | :--- | :--- |
| Invoices | `doc_generic_invoice_odt` | `FACTURE_ADDON_PDF_ODT_PATH` |
| Orders | `doc_generic_order_odt` | `COMMANDE_ADDON_PDF_ODT_PATH` |
| Projects | `doc_generic_project_odt` | `PROJECT_ADDON_PDF_ODT_PATH` |
| Tasks | `doc_generic_task_odt` | `PROJECT_TASK_ADDON_PDF_ODT_PATH` |
| Users | `doc_generic_user_odt` | `USER_ADDON_PDF_ODT_PATH` |
| Third Parties | `doc_generic_odt` | `COMPANY_ADDON_PDF_ODT_PATH` |
| Contracts | `doc_generic_contract_odt` | `CONTRACT_ADDON_PDF_ODT_PATH` |

**Sources:** [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php:66](), [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php:70](), [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php:103](), [htdocs/core/modules/user/doc/doc_generic_user_odt.modules.php:61]().

### Substitution Logic

The generic modules implement `get_substitutionarray_object()` to prepare the data for the template. This includes:
1.  **Core Fields**: Standard fields like `ref`, `id`, `date_creation`, and `note_public` [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php:154-167]().
2.  **Extrafields**: Dynamic attributes defined via the UI are automatically fetched and added to the substitution array using `fill_substitutionarray_with_extrafields()` [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php:174-175]().
3.  **Multilingual Support**: If `option_multilang` is enabled, the module loads the appropriate language files for the recipient [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php:82]().

**Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        T1["ODT Template File"]
        T2["Dynamic Variable"]
        T3["Repeating Lines"]
    end

    subgraph "Code Entity Space"
        E1["htdocs/includes/odtphp/odf.php"]
        E2["setVars() function"]
        E3["Segment class"]
        E4["get_substitutionarray_object()"]
    end

    T1 --> E1
    T2 --> E2
    T2 --> E4
    T3 --> E3
```

**Sources:** [htdocs/includes/odtphp/odf.php:31](), [htdocs/includes/odtphp/odf.php:193](), [htdocs/core/modules/project/doc/doc_generic_project_odt.modules.php:146]().

## Configuration and Management

The ODT system is managed through the administration panels of the respective modules.

### Template Directory Scanning
Administrators define paths where ODT templates are stored. The modules use `dol_dir_list()` to scan these directories for `.odt` or `.ods` files [htdocs/core/modules/facture/doc/doc_generic_invoice_odt.modules.php:139]().

*   **Setup Page**: For Third Parties, the setup is handled in `htdocs/societe/admin/societe.php`. It uses `addDocumentModel()` and `delDocumentModel()` to register or unregister the generic ODT generator [htdocs/societe/admin/societe.php:137-153]().
*   **Path Constants**: Templates are often stored in `DOL_DATA_ROOT/doctemplates`. The path is stored in global constants like `COMPANY_ADDON_PDF_ODT_PATH` [htdocs/core/modules/societe/doc/doc_generic_odt.modules.php:61]().

### Conversion to PDF
While the system generates ODT files, it can trigger external scripts to convert these to PDF.
*   **Shell Script**: `scripts/odt2pdf/odt2pdf.sh` provides a wrapper for headless LibreOffice or unoconv to perform the conversion.

## Other Document Formats

Beyond ODT and the standard PDF (TCPDF) system, Dolibarr supports specific formats through dedicated modules.

### Project Models
Projects use specialized PDF models like `pdf_baleine` and `pdf_beluga`.
*   **Baleine**: A standard portrait PDF model for project overviews [htdocs/core/modules/project/doc/pdf_baleine.modules.php:42-143]().
*   **Beluga**: A landscape PDF model specifically designed for project tracking [htdocs/core/modules/project/doc/pdf_beluga.modules.php:58-138]().

### Specialized Formats
*   **Checks**: The `pdf_blochet` class handles the generation of bank check documents [htdocs/core/modules/cheque/doc/pdf_blochet.class.php]().
*   **Timesheets**: Project time tracking can be exported via `pdf_timespent` [htdocs/core/modules/project/doc/pdf_timespent.modules.php]().

**System Component Mapping**

```mermaid
graph TD
    subgraph "Document Rendering Pipeline"
        A["CommonObject::generateDocument()"]
        B["doc_generic_xxx_odt::write_file()"]
        C["Odf::__construct()"]
        D["Odf::setVars()"]
        E["Odf::save()"]
        F["odt2pdf.sh (Optional)"]
    end

    subgraph "Configuration Entities"
        G["llx_const (e.g. FACTURE_ADDON_PDF_ODT_PATH)"]
        H["llx_document_model"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    B -.-> G
    B -.-> H
```

**Sources:** [htdocs/core/modules/commande/doc/doc_generic_order_odt.modules.php:42-45](), [htdocs/includes/odtphp/odf.php:105](), [htdocs/includes/odtphp/odf.php:193](), [htdocs/societe/admin/societe.php:143-145]().

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/class/accountancyimport.class.php](htdocs/accountancy/class/accountancyimport.class.php)
- [htdocs/accountancy/index.php](htdocs/accountancy/index.php)
- [htdocs/adherents/admin/member.php](htdocs/adherents/admin/member.php)
- [htdocs/adherents/admin/member_emails.php](htdocs/adherents/admin/member_emails.php)
- [htdocs/adherents/admin/member_extrafields.php](htdocs/adherents/admin/member_extrafields.php)
- [htdocs/adherents/admin/member_type_extrafields.php](htdocs/adherents/admin/member_type_extrafields.php)
- [htdocs/admin/accounting.php](htdocs/admin/accounting.php)
- [htdocs/admin/modulehelp.php](htdocs/admin/modulehelp.php)
- [htdocs/admin/modules.php](htdocs/admin/modules.php)
- [htdocs/asset/admin/asset_extrafields.php](htdocs/asset/admin/asset_extrafields.php)
- [htdocs/asset/admin/assetmodel_extrafields.php](htdocs/asset/admin/assetmodel_extrafields.php)
- [htdocs/core/lib/admin.lib.php](htdocs/core/lib/admin.lib.php)
- [htdocs/core/modules/DolibarrModules.class.php](htdocs/core/modules/DolibarrModules.class.php)
- [htdocs/core/modules/import/import_csv.modules.php](htdocs/core/modules/import/import_csv.modules.php)
- [htdocs/core/modules/import/import_xlsx.modules.php](htdocs/core/modules/import/import_xlsx.modules.php)
- [htdocs/core/modules/import/modules_import.class.php](htdocs/core/modules/import/modules_import.class.php)
- [htdocs/core/modules/modAccounting.class.php](htdocs/core/modules/modAccounting.class.php)
- [htdocs/core/modules/modAdherent.class.php](htdocs/core/modules/modAdherent.class.php)
- [htdocs/core/modules/modAgenda.class.php](htdocs/core/modules/modAgenda.class.php)
- [htdocs/core/modules/modAsset.class.php](htdocs/core/modules/modAsset.class.php)
- [htdocs/core/modules/modCategorie.class.php](htdocs/core/modules/modCategorie.class.php)
- [htdocs/core/modules/modCommande.class.php](htdocs/core/modules/modCommande.class.php)
- [htdocs/core/modules/modDeplacement.class.php](htdocs/core/modules/modDeplacement.class.php)
- [htdocs/core/modules/modDon.class.php](htdocs/core/modules/modDon.class.php)
- [htdocs/core/modules/modExpedition.class.php](htdocs/core/modules/modExpedition.class.php)
- [htdocs/core/modules/modFacture.class.php](htdocs/core/modules/modFacture.class.php)
- [htdocs/core/modules/modFournisseur.class.php](htdocs/core/modules/modFournisseur.class.php)
- [htdocs/core/modules/modProduct.class.php](htdocs/core/modules/modProduct.class.php)
- [htdocs/core/modules/modProjet.class.php](htdocs/core/modules/modProjet.class.php)
- [htdocs/core/modules/modPropale.class.php](htdocs/core/modules/modPropale.class.php)
- [htdocs/core/modules/modReception.class.php](htdocs/core/modules/modReception.class.php)
- [htdocs/core/modules/modResource.class.php](htdocs/core/modules/modResource.class.php)
- [htdocs/core/modules/modService.class.php](htdocs/core/modules/modService.class.php)
- [htdocs/core/modules/modSociete.class.php](htdocs/core/modules/modSociete.class.php)
- [htdocs/core/modules/modUser.class.php](htdocs/core/modules/modUser.class.php)
- [htdocs/exports/class/export.class.php](htdocs/exports/class/export.class.php)
- [htdocs/exports/export.php](htdocs/exports/export.php)
- [htdocs/imports/class/import.class.php](htdocs/imports/class/import.class.php)
- [htdocs/imports/import.php](htdocs/imports/import.php)
- [htdocs/imports/index.php](htdocs/imports/index.php)
- [htdocs/index.php](htdocs/index.php)
- [htdocs/langs/en_US/assets.lang](htdocs/langs/en_US/assets.lang)
- [htdocs/langs/en_US/exports.lang](htdocs/langs/en_US/exports.lang)
- [htdocs/langs/en_US/resource.lang](htdocs/langs/en_US/resource.lang)
- [htdocs/langs/fr_FR/exports.lang](htdocs/langs/fr_FR/exports.lang)
- [htdocs/langs/fr_FR/resource.lang](htdocs/langs/fr_FR/resource.lang)
- [htdocs/theme/eldy/info-box.inc.php](htdocs/theme/eldy/info-box.inc.php)
- [htdocs/theme/md/info-box.inc.php](htdocs/theme/md/info-box.inc.php)

</details>



The Module System in Dolibarr is the core architectural framework for extending application functionality. It follows a plugin-based pattern where each feature set (e.g., Invoices, Products, Third Parties) is encapsulated in a module that can be independently activated, configured, and updated.

This page provides a high-level overview of the architecture. For implementation details, refer to the child pages:
*   [Module Structure](#8.1) — Details on `DolibarrModules` base class, descriptors, and directory layouts.
*   [Module Builder](#8.2) — Documentation on the code generation tool for creating new modules.
*   [Hooks and Triggers](#8.3) — Extension mechanisms for injecting logic into core execution flows.

## Module Architecture

Every module in Dolibarr is defined by a descriptor class inheriting from `DolibarrModules`. This class acts as the manifest, defining metadata, database requirements, permissions, and menu entries.

### Code-to-System Mapping
The following diagram bridges the natural language concepts of the module system to their specific PHP class entities.

**Module Entity Mapping**
```mermaid
classDiagram
    class DolibarrModules {
        <<Base Class>>
        +int numero
        +string name
        +array dirs
        +array const
        +array tabs
        +array rights
        +array menu
        +init()
        +load_tables()
    }
    
    class modSociete {
        +__construct()
    }
    
    class modProduct {
        +__construct()
    }

    class modFacture {
        +__construct()
    }

    DolibarrModules <|-- modSociete : "ID 1"
    DolibarrModules <|-- modProduct : "ID 50"
    DolibarrModules <|-- modFacture : "ID 30"

    note for modSociete "htdocs/core/modules/modSociete.class.php"
    note for modProduct "htdocs/core/modules/modProduct.class.php"
    note for modFacture "htdocs/core/modules/modFacture.class.php"
```
Sources:
- [htdocs/core/modules/DolibarrModules.class.php:38-196]()
- [htdocs/core/modules/modSociete.class.php:39-56]()
- [htdocs/core/modules/modProduct.class.php:42-59]()
- [htdocs/core/modules/modFacture.class.php:38-55]()

## Module Descriptor Properties

The descriptor file (typically `modXxx.class.php`) defines how the module integrates with the global `$conf` object. Key properties include:

| Property | Role | Example (from modProduct) |
| :--- | :--- | :--- |
| `numero` | Unique integer ID for the module. | `50` [htdocs/core/modules/modProduct.class.php:54]() |
| `family` | Category in the Setup -> Modules list. | `"products"` [htdocs/core/modules/modProduct.class.php:56]() |
| `const` | Configuration variables stored in `llx_const`. | `PRODUCT_CODEPRODUCT_ADDON` [htdocs/core/modules/modProduct.class.php:85]() |
| `rights` | Permissions definitions for the module. | `31` (Read products) [htdocs/core/modules/modProduct.class.php:120]() |
| `depends` | Modules that must be active for this one to work. | `array('always' => "modSociete")` [htdocs/core/modules/modFacture.class.php:68]() |

Sources:
- [htdocs/core/modules/DolibarrModules.class.php:49-156]()
- [htdocs/core/modules/modProduct.class.php:54-125]()
- [htdocs/core/modules/modFacture.class.php:50-68]()

## Activation and Initialization

The management of modules is handled via `htdocs/admin/modules.php`. When a module is activated, the system executes the `init()` method of the descriptor, which handles:
1.  Creating necessary directories defined in `$this->dirs`.
2.  Executing SQL files to create tables or insert reference data.
3.  Registering default permissions and configuration constants.

**Module Activation Flow**
```mermaid
sequenceDiagram
    participant Admin as admin/modules.php
    participant Desc as modProduct.class.php
    participant Base as DolibarrModules.class.php
    participant DB as DoliDB

    Admin->>Desc: __construct($db)
    Admin->>Base: init()
    Base->>Base: load_tables()
    Base->>DB: run_sql(table.sql)
    Base->>DB: INSERT INTO llx_const
    Base->>Base: Create $this->dirs
```
Sources:
- [htdocs/admin/modules.php:30-59]()
- [htdocs/core/modules/DolibarrModules.class.php:826-900]() (init logic)
- [htdocs/core/lib/admin.lib.php:173-200]() (run_sql)

## Extension Capabilities

Modules extend Dolibarr through several defined "parts" declared in the `$module_parts` array.

*   **Menus**: Registration of top and left menu entries [htdocs/core/modules/DolibarrModules.class.php:154-156]().
*   **Triggers**: Logic executed on business events (e.g., after an invoice is validated) [htdocs/core/modules/DolibarrModules.class.php:161]().
*   **Hooks**: UI or logic injection points in existing pages [htdocs/core/modules/DolibarrModules.class.php:182]().
*   **Cron Jobs**: Scheduled tasks managed by the `Cron` module [htdocs/core/modules/modFacture.class.php:115-146]().

For more information on these mechanisms, see [Hooks and Triggers](#8.3).

## Import and Export Integration

Modules often register themselves with the Import/Export framework to allow data portability. This is handled by specialized classes like `Export` and `Import` which scan for module-defined datasets.

*   **Exports**: Defined in `htdocs/exports/export.php` using `ModeleExports` [htdocs/exports/export.php:41-169]().
*   **Imports**: Handled via `htdocs/imports/import.php`, supporting formats like CSV and XLSX [htdocs/core/modules/import/import_csv.modules.php:37-136]().

Sources:
- [htdocs/exports/export.php:40-41]()
- [htdocs/imports/import.php:39-43]()
- [htdocs/core/modules/import/import_xlsx.modules.php:41-163]()

---

# Page: Module Structure

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/class/accountancyimport.class.php](htdocs/accountancy/class/accountancyimport.class.php)
- [htdocs/accountancy/index.php](htdocs/accountancy/index.php)
- [htdocs/adherents/admin/member.php](htdocs/adherents/admin/member.php)
- [htdocs/adherents/admin/member_emails.php](htdocs/adherents/admin/member_emails.php)
- [htdocs/adherents/admin/member_extrafields.php](htdocs/adherents/admin/member_extrafields.php)
- [htdocs/adherents/admin/member_type_extrafields.php](htdocs/adherents/admin/member_type_extrafields.php)
- [htdocs/admin/accounting.php](htdocs/admin/accounting.php)
- [htdocs/admin/modulehelp.php](htdocs/admin/modulehelp.php)
- [htdocs/admin/modules.php](htdocs/admin/modules.php)
- [htdocs/asset/admin/asset_extrafields.php](htdocs/asset/admin/asset_extrafields.php)
- [htdocs/asset/admin/assetmodel_extrafields.php](htdocs/asset/admin/assetmodel_extrafields.php)
- [htdocs/core/lib/admin.lib.php](htdocs/core/lib/admin.lib.php)
- [htdocs/core/modules/DolibarrModules.class.php](htdocs/core/modules/DolibarrModules.class.php)
- [htdocs/core/modules/import/import_csv.modules.php](htdocs/core/modules/import/import_csv.modules.php)
- [htdocs/core/modules/import/import_xlsx.modules.php](htdocs/core/modules/import/import_xlsx.modules.php)
- [htdocs/core/modules/import/modules_import.class.php](htdocs/core/modules/import/modules_import.class.php)
- [htdocs/core/modules/modAccounting.class.php](htdocs/core/modules/modAccounting.class.php)
- [htdocs/core/modules/modAdherent.class.php](htdocs/core/modules/modAdherent.class.php)
- [htdocs/core/modules/modAgenda.class.php](htdocs/core/modules/modAgenda.class.php)
- [htdocs/core/modules/modAsset.class.php](htdocs/core/modules/modAsset.class.php)
- [htdocs/core/modules/modCategorie.class.php](htdocs/core/modules/modCategorie.class.php)
- [htdocs/core/modules/modCommande.class.php](htdocs/core/modules/modCommande.class.php)
- [htdocs/core/modules/modDeplacement.class.php](htdocs/core/modules/modDeplacement.class.php)
- [htdocs/core/modules/modDon.class.php](htdocs/core/modules/modDon.class.php)
- [htdocs/core/modules/modExpedition.class.php](htdocs/core/modules/modExpedition.class.php)
- [htdocs/core/modules/modFacture.class.php](htdocs/core/modules/modFacture.class.php)
- [htdocs/core/modules/modFournisseur.class.php](htdocs/core/modules/modFournisseur.class.php)
- [htdocs/core/modules/modProduct.class.php](htdocs/core/modules/modProduct.class.php)
- [htdocs/core/modules/modProjet.class.php](htdocs/core/modules/modProjet.class.php)
- [htdocs/core/modules/modPropale.class.php](htdocs/core/modules/modPropale.class.php)
- [htdocs/core/modules/modReception.class.php](htdocs/core/modules/modReception.class.php)
- [htdocs/core/modules/modResource.class.php](htdocs/core/modules/modResource.class.php)
- [htdocs/core/modules/modService.class.php](htdocs/core/modules/modService.class.php)
- [htdocs/core/modules/modSociete.class.php](htdocs/core/modules/modSociete.class.php)
- [htdocs/core/modules/modUser.class.php](htdocs/core/modules/modUser.class.php)
- [htdocs/exports/class/export.class.php](htdocs/exports/class/export.class.php)
- [htdocs/exports/export.php](htdocs/exports/export.php)
- [htdocs/imports/class/import.class.php](htdocs/imports/class/import.class.php)
- [htdocs/imports/import.php](htdocs/imports/import.php)
- [htdocs/imports/index.php](htdocs/imports/index.php)
- [htdocs/index.php](htdocs/index.php)
- [htdocs/langs/en_US/assets.lang](htdocs/langs/en_US/assets.lang)
- [htdocs/langs/en_US/exports.lang](htdocs/langs/en_US/exports.lang)
- [htdocs/langs/en_US/resource.lang](htdocs/langs/en_US/resource.lang)
- [htdocs/langs/fr_FR/exports.lang](htdocs/langs/fr_FR/exports.lang)
- [htdocs/langs/fr_FR/resource.lang](htdocs/langs/fr_FR/resource.lang)
- [htdocs/theme/eldy/info-box.inc.php](htdocs/theme/eldy/info-box.inc.php)
- [htdocs/theme/md/info-box.inc.php](htdocs/theme/md/info-box.inc.php)

</details>



## Purpose and Scope

This document describes the architecture of Dolibarr modules, focusing on the module descriptor file that defines a module's metadata, features, permissions, menus, and dependencies. For information about creating modules using the automated tool, see Module Builder (#8.2). For details on how modules extend core functionality through hooks and triggers, see Hooks and Triggers (#8.3).

---

## Module Descriptor File

Every Dolibarr module is defined by a **descriptor class** that extends `DolibarrModules`. This class serves as the single source of truth for all module configuration and is located at:

```
htdocs/core/modules/mod<ModuleName>.class.php
```

For example, the Product module descriptor is at [htdocs/core/modules/modProduct.class.php:32](). The descriptor class follows a standard pattern where properties are initialized in the constructor.

[htdocs/core/modules/DolibarrModules.class.php:38-200]()

```php
class modMyModule extends DolibarrModules
{
    public function __construct($db)
    {
        $this->db = $db;
        
        // Core identification
        $this->numero = 50;                  // Unique module ID
        $this->rights_class = 'produit';     // Permission namespace
        $this->family = "products";          // Module family grouping
        
        // Metadata
        $this->name = "Product";             // Internal name
        $this->description = "Description";
        $this->version = 'dolibarr';
        $this->const_name = 'MAIN_MODULE_PRODUCT';
        
        // Feature flags
        $this->module_parts = array(...);
        
        // Runtime configuration
        $this->config_page_url = array("product.php@product");
        $this->depends = array();
        $this->dirs = array("/product/temp");
        
        // UI definitions
        $this->rights = array(...);
        $this->menu = 1; // Or array(...)
    }
}
```

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:38-198](), [htdocs/core/modules/modProduct.class.php:42-65]()

---

## Core Module Properties

The descriptor defines critical properties that control module identity and behavior:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `numero` | int | Unique module ID (referenced in `llx_const`) | `50` [htdocs/core/modules/modProduct.class.php:54]() |
| `rights_class` | string | Permission namespace key | `'produit'` [htdocs/core/modules/modProduct.class.php:117]() |
| `family` | string | Module category for grouping in setup | `'products'` [htdocs/core/modules/modProduct.class.php:56]() |
| `name` | string | Internal module name | `'Product'` [htdocs/core/modules/modProduct.class.php:59]() |
| `version` | string | Module version | `'dolibarr'` [htdocs/core/modules/modProduct.class.php:63]() |
| `const_name` | string | DB constant for enable/disable state | `'MAIN_MODULE_PRODUCT'` [htdocs/core/modules/modProduct.class.php:65]() |
| `picto` | string | Icon identifier | `'product'` [htdocs/core/modules/modProduct.class.php:66]() |

### Module Families
Dolibarr groups modules into families such as `hr`, `crm`, `financial`, `products`, `projects`, `ecm`, `technic`, `portal`, `interface`, `base`, and `other` [htdocs/admin/modules.php:101-114]().

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:49-102](), [htdocs/admin/modules.php:101-114]()

---

## The `module_parts` Array

The `module_parts` property is a feature registry that tells Dolibarr which subsystems a module implements. This acts as a "capabilities declaration" used to register resources like CSS, JS, and hooks.

```mermaid
graph TB
    subgraph "Module Descriptor [DolibarrModules]"
        PARTS["module_parts array"]
    end
    
    subgraph "Feature Registration"
        TRIGGERS["'triggers' => 1<br/>core/triggers/"]
        HOOKS["'hooks' => array(...)<br/>Context registration"]
        CSS["'css' => array(...)<br/>Custom stylesheets"]
        JS["'js' => array(...)<br/>Custom scripts"]
        MODELS["'models' => 1<br/>Document generators"]
        TPL["'tpl' => 1<br/>Template overrides"]
    end
    
    subgraph "Core Managers"
        HM["HookManager"]
        TM["Trigger System"]
        AM["Admin/Module UI"]
    end
    
    PARTS --> TRIGGERS
    PARTS --> HOOKS
    PARTS --> CSS
    PARTS --> JS
    PARTS --> MODELS
    PARTS --> TPL
    
    TRIGGERS --> TM
    HOOKS --> HM
    CSS --> AM
    JS --> AM
```

### Common `module_parts` Keys

| Key | Type | Purpose |
|-----|------|---------|
| `triggers` | int | Module has trigger files in `core/triggers/` [htdocs/core/modules/DolibarrModules.class.php:162]() |
| `hooks` | array | Hook contexts this module manages [htdocs/core/modules/DolibarrModules.class.php:182]() |
| `css` | array | Relative paths to CSS files to load on all pages [htdocs/core/modules/DolibarrModules.class.php:178]() |
| `js` | array | Relative paths to JS files to load on all pages [htdocs/core/modules/DolibarrModules.class.php:180]() |
| `models` | int | Module has its own models directory [htdocs/core/modules/DolibarrModules.class.php:176]() |
| `substitutions`| int | Module has substitution function file [htdocs/core/modules/DolibarrModules.class.php:166]() |

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:159-185]()

---

## Permission System

Modules define permissions via the `$this->rights` array. Each permission entry becomes a definition used by the system to grant access to features.

### Permission Array Structure
Permissions are indexed numerically. Each entry is an array containing:
- `[0]`: Unique ID for the permission.
- `[1]`: Label/Description.
- `[2]`: Type (deprecated).
- `[3]`: Default state (1 = granted by default).
- `[4]`: Permission level 1 (e.g., 'lire').
- `[5]`: Permission level 2 (optional sub-permission).

[htdocs/core/modules/modProduct.class.php:116-148]()

```php
$this->rights = array();
$this->rights_class = 'produit';
$r = 0;

$this->rights[$r][0] = 31; // ID
$this->rights[$r][1] = 'Read products'; // Label
$this->rights[$r][3] = 0; // Default
$this->rights[$r][4] = 'lire'; // Level 1
$r++;
```

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:128-141](), [htdocs/core/modules/modProduct.class.php:116-178]()

---

## Menu Registration

Modules add menu entries through the `$this->menu` property. This can be an integer (indicating hardcoded menus) or an array of definitions.

### Menu Array Structure
When `$this->menu` is an array, it contains entries with keys like `mainmenu`, `leftmenu`, `titre`, `url`, and `perms`.

[htdocs/core/modules/DolibarrModules.class.php:154-156]()

| Field | Description |
|-------|-------------|
| `mainmenu` | Top menu identifier |
| `leftmenu` | Left menu identifier |
| `titre` | Menu label (translation key) |
| `url` | Target link |
| `perms` | Permission required to see the menu |
| `enabled` | Condition (PHP string) to enable the menu |

If `$this->menu = 1`, the menus are hardcoded in the menu manager [htdocs/core/modules/modProduct.class.php:183]().

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:154-156](), [htdocs/core/modules/modSociete.class.php:260-262]()

---

## Dependencies and Conflicts

Modules use several arrays to manage relationships with other modules and environment requirements.

### Module Dependencies
- `depends`: List of module class names that must be enabled [htdocs/core/modules/modProduct.class.php:73]().
- `requiredby`: List of module IDs to disable if this one is disabled [htdocs/core/modules/modProduct.class.php:74]().
- `conflictwith`: List of module class names this module is in conflict with [htdocs/core/modules/modProduct.class.php:75]().

### System Requirements
- `phpmin`: Minimum PHP version required (array: `array(major, minor)`) [htdocs/core/modules/modProduct.class.php:76]().

**Sources:** [htdocs/core/modules/modProduct.class.php:71-76](), [htdocs/core/modules/modFacture.class.php:68-70]()

---

## Module Activation and Setup

### Directory Creation
The `dirs` array specifies directories to create under `DOL_DATA_ROOT` upon module activation.
Example: `$this->dirs = array("/product/temp");` [htdocs/core/modules/modProduct.class.php:69]().

### Setup Pages
The `config_page_url` property defines the entry point for module configuration. It uses the format `filename.php@modulename` [htdocs/core/modules/modSociete.class.php:63]().

### Cron Jobs
Modules can register scheduled tasks via the `cronjobs` array, specifying the class, method, and frequency.

[htdocs/core/modules/modFacture.class.php:115-130]()

```php
$this->cronjobs = array(
    0 => array(
        'label' => 'RecurringInvoicesJob',
        'jobtype' => 'method',
        'class' => 'compta/facture/class/facture-rec.class.php',
        'objectname' => 'FactureRec',
        'method' => 'createRecurringInvoices',
        'frequency' => 1,
        'unitfrequency' => 3600 * 24,
        'status' => 1,
    ),
);
```

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:123-125](), [htdocs/core/modules/modFacture.class.php:112-146]()

---

## Import and Export Integration

Modules often integrate with the Import/Export wizard by providing specific descriptors.

### Export Modules
Export modules extend `ModeleExports` and define how data is extracted for specific formats like CSV or Excel [htdocs/exports/export.php:41]().

### Import Modules
Import modules (e.g., `ImportCsv`, `ImportXlsx`) extend `ModeleImports` and implement file parsing logic.

```mermaid
graph LR
    subgraph "Import System"
        IW["Import Wizard [import.php]"]
        IM["ModeleImports Class"]
    end
    
    subgraph "Format Drivers"
        CSV["ImportCsv [import_csv.modules.php]"]
        XLSX["ImportXlsx [import_xlsx.modules.php]"]
    end
    
    IW --> IM
    IM --> CSV
    IM --> XLSX
    CSV --> F["fopen() / fgetcsv()"]
    XLSX --> P["PhpSpreadsheet"]
```

**Sources:** [htdocs/core/modules/import/import_csv.modules.php:37-136](), [htdocs/core/modules/import/import_xlsx.modules.php:41-163](), [htdocs/imports/import.php:39-43]()

---

## Summary of modXxx.class.php Pattern

The module structure relies on a standardized class-based descriptor that informs the Dolibarr core about its capabilities.

| Component | Implementation |
|-----------|----------------|
| **Descriptor** | `htdocs/core/modules/modXxx.class.php` |
| **Permissions** | `$this->rights` array in descriptor |
| **Menus** | `$this->menu` array or hardcoded |
| **Triggers** | `htdocs/core/triggers/interface_XX_modXxx_...` |
| **Hooks** | `htdocs/core/class/actions_modXxx.class.php` |
| **Language** | `htdocs/langs/xx_XX/xxx.lang` |

**Sources:** [htdocs/core/modules/DolibarrModules.class.php:1-205](), [htdocs/core/modules/modProduct.class.php:32-185](), [htdocs/core/modules/modSociete.class.php:33-262]()

---

# Page: Module Builder

# Module Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bom/ajax/ajax.php](htdocs/bom/ajax/ajax.php)
- [htdocs/bom/bom_card.php](htdocs/bom/bom_card.php)
- [htdocs/bom/bom_list.php](htdocs/bom/bom_list.php)
- [htdocs/bom/class/bom.class.php](htdocs/bom/class/bom.class.php)
- [htdocs/bom/tpl/objectline_create.tpl.php](htdocs/bom/tpl/objectline_create.tpl.php)
- [htdocs/bom/tpl/objectline_edit.tpl.php](htdocs/bom/tpl/objectline_edit.tpl.php)
- [htdocs/bom/tpl/objectline_title.tpl.php](htdocs/bom/tpl/objectline_title.tpl.php)
- [htdocs/bom/tpl/objectline_view.tpl.php](htdocs/bom/tpl/objectline_view.tpl.php)
- [htdocs/core/actions_addupdatedelete.inc.php](htdocs/core/actions_addupdatedelete.inc.php)
- [htdocs/core/class/cgenericdic.class.php](htdocs/core/class/cgenericdic.class.php)
- [htdocs/core/class/cproductnature.class.php](htdocs/core/class/cproductnature.class.php)
- [htdocs/core/class/ctyperesource.class.php](htdocs/core/class/ctyperesource.class.php)
- [htdocs/core/class/cunits.class.php](htdocs/core/class/cunits.class.php)
- [htdocs/core/lib/modulebuilder.lib.php](htdocs/core/lib/modulebuilder.lib.php)
- [htdocs/core/tpl/originproductline.tpl.php](htdocs/core/tpl/originproductline.tpl.php)
- [htdocs/langs/en_US/modulebuilder.lang](htdocs/langs/en_US/modulebuilder.lang)
- [htdocs/langs/en_US/mrp.lang](htdocs/langs/en_US/mrp.lang)
- [htdocs/langs/fr_FR/mrp.lang](htdocs/langs/fr_FR/mrp.lang)
- [htdocs/modulebuilder/index.php](htdocs/modulebuilder/index.php)
- [htdocs/modulebuilder/template/class/myobject.class.php](htdocs/modulebuilder/template/class/myobject.class.php)
- [htdocs/modulebuilder/template/core/modules/modMyModule.class.php](htdocs/modulebuilder/template/core/modules/modMyModule.class.php)
- [htdocs/modulebuilder/template/mymoduleindex.php](htdocs/modulebuilder/template/mymoduleindex.php)
- [htdocs/modulebuilder/template/myobject_agenda.php](htdocs/modulebuilder/template/myobject_agenda.php)
- [htdocs/modulebuilder/template/myobject_card.php](htdocs/modulebuilder/template/myobject_card.php)
- [htdocs/modulebuilder/template/myobject_contact.php](htdocs/modulebuilder/template/myobject_contact.php)
- [htdocs/modulebuilder/template/myobject_document.php](htdocs/modulebuilder/template/myobject_document.php)
- [htdocs/modulebuilder/template/myobject_list.php](htdocs/modulebuilder/template/myobject_list.php)
- [htdocs/modulebuilder/template/myobject_note.php](htdocs/modulebuilder/template/myobject_note.php)
- [htdocs/mrp/ajax/interface.php](htdocs/mrp/ajax/interface.php)
- [htdocs/mrp/class/mo.class.php](htdocs/mrp/class/mo.class.php)
- [htdocs/mrp/class/moline.class.php](htdocs/mrp/class/moline.class.php)
- [htdocs/mrp/js/lib_dispatch.js.php](htdocs/mrp/js/lib_dispatch.js.php)
- [htdocs/mrp/lib/mrp_mo.lib.php](htdocs/mrp/lib/mrp_mo.lib.php)
- [htdocs/mrp/mo_agenda.php](htdocs/mrp/mo_agenda.php)
- [htdocs/mrp/mo_card.php](htdocs/mrp/mo_card.php)
- [htdocs/mrp/mo_document.php](htdocs/mrp/mo_document.php)
- [htdocs/mrp/mo_list.php](htdocs/mrp/mo_list.php)
- [htdocs/mrp/mo_movements.php](htdocs/mrp/mo_movements.php)
- [htdocs/mrp/mo_note.php](htdocs/mrp/mo_note.php)
- [htdocs/mrp/mo_production.php](htdocs/mrp/mo_production.php)
- [htdocs/mrp/tpl/originproductline.tpl.php](htdocs/mrp/tpl/originproductline.tpl.php)
- [htdocs/product/inventory/list.php](htdocs/product/inventory/list.php)

</details>



## Purpose and Scope

The Module Builder is a code generation tool that automates the creation and modification of custom Dolibarr modules. It provides a template-based system for scaffolding module structure, business objects, UI pages, SQL schemas, and optional features (APIs, hooks, triggers, widgets). This tool is accessed via `/modulebuilder/index.php` and is intended for developers creating external modules. It includes logic to rebuild object classes and SQL schemas dynamically as metadata changes.

**Sources**: [htdocs/modulebuilder/index.php:21-31](), [htdocs/langs/en_US/modulebuilder.lang:3-5]()

## Architecture Overview

The Module Builder operates as a wizard-driven interface that copies template files, performs string replacements, and regenerates code based on metadata. The system consists of three primary components: the main controller interface, the template directory, and the code regeneration library.

**Module Builder Architecture**

```mermaid
graph TB
    subgraph "User Interface [htdocs/modulebuilder/index.php]"
        UI["index.php<br/>Main Controller"]
        TABS["Tab System:<br/>description, objects,<br/>languages, menus,<br/>permissions, etc."]
    end
    
    subgraph "Template System [htdocs/modulebuilder/template/]"
        TEMPLATE["template/ directory"]
        CLASSTEMPLATE["class/myobject.class.php"]
        PAGETEMPLATE["myobject_card.php<br/>myobject_list.php"]
        SQLTEMPLATE["sql/llx_*.sql"]
        DESCRIPTOR["core/modules/modMyModule.class.php"]
    end
    
    subgraph "Code Generation [htdocs/core/lib/modulebuilder.lib.php]"
        REBUILD["modulebuilder.lib.php"]
        REBUILDCLASS["rebuildObjectClass()"]
        REBUILDSQL["rebuildObjectSql()"]
        DOLCOPY["dolCopyDir()<br/>String replacement"]
    end
    
    subgraph "Generated Module [htdocs/custom/]"
        GENMODULE["custom/mymodule/"]
        GENCLASS["class/*.class.php"]
        GENPAGES["*_card.php, *_list.php"]
        GENSQL["sql/*.sql"]
        GENDESC["core/modules/modMyModule.class.php"]
    end
    
    UI --> TABS
    TABS --> |"action='initmodule'"| DOLCOPY
    TABS --> |"action='addobject'"| DOLCOPY
    TABS --> |"action='addproperty'"| REBUILDCLASS
    
    DOLCOPY --> TEMPLATE
    TEMPLATE --> CLASSTEMPLATE
    TEMPLATE --> PAGETEMPLATE
    TEMPLATE --> SQLTEMPLATE
    TEMPLATE --> DESCRIPTOR
    
    DOLCOPY --> GENMODULE
    REBUILDCLASS --> GENCLASS
    REBUILDSQL --> GENSQL
    
    REBUILD --> REBUILDCLASS
    REBUILD --> REBUILDSQL
```

**Sources**: [htdocs/modulebuilder/index.php:60-150](), [htdocs/core/lib/modulebuilder.lib.php:39-41](), [htdocs/core/lib/modulebuilder.lib.php:256-260]()

## Module Detection and Scanning

The Module Builder scans directories for modules marked with a special flag file. A directory is recognized as editable by Module Builder when it contains `modulebuilder.txt` at its root.

**Module Detection Process**

```mermaid
flowchart TD
    START["Start: Scan Directories"]
    GETDIRS["Get dolibarr_main_document_root_alt"]
    SCANDIR["Scan each directory"]
    CHECKFLAG["Check for modulebuilder.txt"]
    FINDDESC["Find mod*.class.php descriptor"]
    ADDLIST["Add to listofmodules array"]
    
    START --> GETDIRS
    GETDIRS --> SCANDIR
    SCANDIR --> CHECKFLAG
    CHECKFLAG --> |"File exists"| FINDDESC
    CHECKFLAG --> |"No file"| SCANDIR
    FINDDESC --> ADDLIST
    ADDLIST --> SCANDIR
```

The scanning logic builds the `$listofmodules` array with entries containing:
- `modulenamewithcase`: Proper case module name (e.g., "MyModule").
- `moduledescriptorrelpath`: Relative path to descriptor.
- `moduledescriptorfullpath`: Absolute path to descriptor.
- `moduledescriptorrootpath`: Root directory path.
- `moduletype`: Either "external" (custom) or "internal" (core).

**Sources**: [htdocs/modulebuilder/index.php:125-185]()

## Template System

The template system uses placeholder files located at `htdocs/modulebuilder/template/`. These files are generic and are renamed and modified during module generation.

### Template Directory Structure

| Path | Purpose |
| :--- | :--- |
| `modulebuilder.txt` | Flag file identifying a Module Builder project. |
| `myobject_card.php` | Template for creating, editing, and viewing an object record. |
| `myobject_list.php` | Template for the list view with filters and pagination. |
| `class/myobject.class.php` | Template for the CRUD DAO class extending `CommonObject`. |
| `core/modules/modMyModule.class.php` | Template for the module descriptor class. |
| `sql/llx_mymodule_myobject.sql` | Template for the main database table schema. |

**Sources**: [htdocs/modulebuilder/template/myobject_card.php:21-25](), [htdocs/modulebuilder/template/myobject_list.php:21-24](), [htdocs/modulebuilder/template/class/myobject.class.php:21-24](), [htdocs/modulebuilder/template/core/modules/modMyModule.class.php:25-28]()

### Placeholder Naming Conventions

The system performs string replacements during the `initmodule` action:

| Placeholder | Replacement Logic | Example |
| :--- | :--- | :--- |
| `mymodule` | `strtolower($modulename)` | `inventory` |
| `MyModule` | `$modulename` | `Inventory` |
| `MYMODULE` | `strtoupper($modulename)` | `INVENTORY` |
| `myobject` | `strtolower($objectname)` | `bom` |
| `MyObject` | `$objectname` | `BOM` |

**Sources**: [htdocs/modulebuilder/index.php:289-304](), [htdocs/modulebuilder/index.php:400-420]()

## Module Initialization

Creating a new module involves copying the template directory to a custom directory (usually `htdocs/custom/`) and replacing placeholders.

**Module Initialization Flow**

```mermaid
sequenceDiagram
    participant User
    participant index.php
    participant dolCopyDir
    participant Template
    participant Generated
    
    User->>index.php: POST action=initmodule
    index.php->>index.php: Validate modulename (no spaces)
    index.php->>dolCopyDir: Copy template to custom/modulename
    dolCopyDir->>Template: Read template files
    dolCopyDir->>dolCopyDir: String replacements (mymodule → modulename)
    dolCopyDir->>Generated: Write modified files
    index.php->>index.php: Delete optional files (triggers, hooks, etc.)
    index.php->>index.php: opcache_reset()
    index.php->>User: Redirect to module dashboard
```

**Sources**: [htdocs/modulebuilder/index.php:276-304](), [htdocs/modulebuilder/index.php:339-388](), [htdocs/modulebuilder/index.php:446-448]()

## Object Management and Code Generation

Objects are business entities. The Module Builder generates a class extending `CommonObject` which contains a metadata `$fields` array.

### The $fields Array

The `$fields` array defines the properties of the object. It is used by the UI to generate forms and by the SQL generator to build the schema.

```php
public $fields = array(
    'rowid' => array('type' => 'integer', 'label' => 'TechnicalID', 'visible' => -2, 'position' => 1, 'notnull' => 1, 'index' => 1),
    'ref'   => array('type' => 'varchar(128)', 'label' => 'Ref', 'visible' => 4, 'position' => 10, 'notnull' => 1, 'default' => '(PROV)', 'index' => 1, 'searchall' => 1),
    'label' => array('type' => 'varchar(255)', 'label' => 'Label', 'visible' => 1, 'position' => 30, 'notnull' => 1, 'searchall' => 1),
);
```

**Sources**: [htdocs/modulebuilder/template/class/myobject.class.php:84-121](), [htdocs/bom/class/bom.class.php:110-115]()

### rebuildObjectClass()

This function in `modulebuilder.lib.php` updates the PHP class file. It reads the existing class, modifies the `$fields` array (adding or removing properties), and writes the updated code back to the file between the `BEGIN MODULEBUILDER PROPERTIES` and `END MODULEBUILDER PROPERTIES` markers.

**Sources**: [htdocs/core/lib/modulebuilder.lib.php:40-50](), [htdocs/core/lib/modulebuilder.lib.php:126-132](), [htdocs/core/lib/modulebuilder.lib.php:234-240]()

### rebuildObjectSql()

This function generates the SQL schema files (`.sql` and `.key.sql`) based on the `$fields` array defined in the object class. It maps Dolibarr types (e.g., `price`, `sellist`) to database types (e.g., `DOUBLE(24,8)`, `INTEGER`).

**Sources**: [htdocs/core/lib/modulebuilder.lib.php:256-265](), [htdocs/core/lib/modulebuilder.lib.php:320-380]()

## Manufacturing Examples (BOM and MRP)

The **Bill of Materials (BOM)** and **Manufacturing Orders (MO)** modules are prime examples of modules generated or structured using these patterns.

### Bill of Materials (BOM)
The `BOM` class utilizes the `$fields` metadata pattern to manage its properties like `ref`, `label`, and `bomtype`. It extends `CommonObject` to inherit CRUD and UI generation capabilities.

**Sources**: [htdocs/bom/class/bom.class.php:41-62](), [htdocs/bom/class/bom.class.php:110-115]()

### Manufacturing Orders (MO)
The `Mo` class (Manufacturing Order) similarly defines its fields. The production process (`mo_production.php`) uses these metadata definitions to handle stock movements and status transitions.

**Sources**: [htdocs/mrp/class/mo.class.php:34-45](), [htdocs/mrp/class/mo.class.php:88-95](), [htdocs/mrp/mo_production.php:73-81]()

## Build and Export

### Package Generation
The Module Builder can package the generated module into a standard Dolibarr `.zip` file for distribution. This process excludes temporary and backup files.

**Sources**: [htdocs/langs/en_US/modulebuilder.lang:32-33](), [htdocs/modulebuilder/index.php:3590-3650]()

### Documentation Generation
It can generate an AsciiDoc specification file documenting the module's objects, fields, and permissions.

**Sources**: [htdocs/langs/en_US/modulebuilder.lang:34](), [htdocs/modulebuilder/index.php:859-900]()

---
**Sources**:
- [htdocs/modulebuilder/index.php:1-150]()
- [htdocs/core/lib/modulebuilder.lib.php:1-300]()
- [htdocs/modulebuilder/template/class/myobject.class.php:1-150]()
- [htdocs/bom/class/bom.class.php:1-120]()
- [htdocs/mrp/class/mo.class.php:1-100]()

---

# Page: Hooks and Triggers

# Hooks and Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/clicktodial.php](htdocs/admin/clicktodial.php)
- [htdocs/admin/eventorganization.php](htdocs/admin/eventorganization.php)
- [htdocs/admin/eventorganization_public.php](htdocs/admin/eventorganization_public.php)
- [htdocs/admin/geoipmaxmind.php](htdocs/admin/geoipmaxmind.php)
- [htdocs/admin/hrm.php](htdocs/admin/hrm.php)
- [htdocs/admin/knowledgemanagement.php](htdocs/admin/knowledgemanagement.php)
- [htdocs/admin/tools/listevents.php](htdocs/admin/tools/listevents.php)
- [htdocs/admin/webhook.php](htdocs/admin/webhook.php)
- [htdocs/admin/workflow.php](htdocs/admin/workflow.php)
- [htdocs/admin/workstation.php](htdocs/admin/workstation.php)
- [htdocs/asset/admin/setup.php](htdocs/asset/admin/setup.php)
- [htdocs/core/class/commonhookactions.class.php](htdocs/core/class/commonhookactions.class.php)
- [htdocs/core/class/dolgeoip.class.php](htdocs/core/class/dolgeoip.class.php)
- [htdocs/core/class/events.class.php](htdocs/core/class/events.class.php)
- [htdocs/core/class/hookmanager.class.php](htdocs/core/class/hookmanager.class.php)
- [htdocs/core/class/html.formsetup.class.php](htdocs/core/class/html.formsetup.class.php)
- [htdocs/core/lib/eventorganization.lib.php](htdocs/core/lib/eventorganization.lib.php)
- [htdocs/core/modules/modWorkflow.class.php](htdocs/core/modules/modWorkflow.class.php)
- [htdocs/core/triggers/interface_20_all_Logevents.class.php](htdocs/core/triggers/interface_20_all_Logevents.class.php)
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php](htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php)
- [htdocs/core/triggers/interface_50_modEventOrganization_EventOrganization.class.php](htdocs/core/triggers/interface_50_modEventOrganization_EventOrganization.class.php)
- [htdocs/core/triggers/interface_50_modLdap_Ldapsynchro.class.php](htdocs/core/triggers/interface_50_modLdap_Ldapsynchro.class.php)
- [htdocs/core/triggers/interface_50_modMailmanspip_Mailmanspipsynchro.class.php](htdocs/core/triggers/interface_50_modMailmanspip_Mailmanspipsynchro.class.php)
- [htdocs/core/triggers/interface_50_modNotification_Notification.class.php](htdocs/core/triggers/interface_50_modNotification_Notification.class.php)
- [htdocs/core/triggers/interface_50_modTicket_TicketEmail.class.php](htdocs/core/triggers/interface_50_modTicket_TicketEmail.class.php)
- [htdocs/core/triggers/interface_80_modStripe_Stripe.class.php](htdocs/core/triggers/interface_80_modStripe_Stripe.class.php)
- [htdocs/core/triggers/interface_90_modSociete_ContactRoles.class.php](htdocs/core/triggers/interface_90_modSociete_ContactRoles.class.php)
- [htdocs/core/triggers/interface_95_modZapier_ZapierTriggers.class.php](htdocs/core/triggers/interface_95_modZapier_ZapierTriggers.class.php)
- [htdocs/debugbar/class/DataCollector/DolHooksCollector.php](htdocs/debugbar/class/DataCollector/DolHooksCollector.php)
- [htdocs/langs/en_US/workflow.lang](htdocs/langs/en_US/workflow.lang)
- [htdocs/langs/fr_FR/eventorganization.lang](htdocs/langs/fr_FR/eventorganization.lang)
- [htdocs/langs/fr_FR/workflow.lang](htdocs/langs/fr_FR/workflow.lang)
- [htdocs/modulebuilder/template/admin/about.php](htdocs/modulebuilder/template/admin/about.php)
- [htdocs/modulebuilder/template/admin/setup.php](htdocs/modulebuilder/template/admin/setup.php)
- [htdocs/modulebuilder/template/class/actions_mymodule.class.php](htdocs/modulebuilder/template/class/actions_mymodule.class.php)
- [htdocs/modulebuilder/template/core/triggers/interface_99_modMyModule_MyModuleTriggers.class.php](htdocs/modulebuilder/template/core/triggers/interface_99_modMyModule_MyModuleTriggers.class.php)
- [htdocs/modulebuilder/template/css/mymodule.css.php](htdocs/modulebuilder/template/css/mymodule.css.php)
- [htdocs/modulebuilder/template/js/mymodule.js.php](htdocs/modulebuilder/template/js/mymodule.js.php)
- [htdocs/recruitment/admin/setup.php](htdocs/recruitment/admin/setup.php)
- [htdocs/recruitment/admin/setup_candidatures.php](htdocs/recruitment/admin/setup_candidatures.php)
- [htdocs/user/logout.php](htdocs/user/logout.php)

</details>



## Purpose and Scope

This page documents Dolibarr's two primary extension mechanisms: **Hooks** and **Triggers**. These systems allow external modules to modify core behavior and react to business events without altering core code.

- **The Hook System** provides injection points where external modules can execute custom code to modify behavior, add UI elements, or alter data processing. It is managed by the `HookManager` class [htdocs/core/class/hookmanager.class.php:33]().
- **The Trigger System** fires events during object lifecycle operations (create, update, delete) that external modules can listen to and react to. It is defined by the `DolibarrTriggers` base class [htdocs/core/triggers/dolibarrtriggers.class.php]().

For information about declaring hooks and triggers in modules, see [Module Structure](#8.1). For information about the Module Builder tool that generates hook/trigger skeleton code, see [Module Builder](#8.2).

## Hook System Overview

The Hook System allows external modules to inject custom logic at strategic points throughout Dolibarr. Hooks operate synchronously - when core code reaches an injection point, it calls `executeHooks()`, which loads and executes all registered hook handlers for that context.

### Hook System Architecture

The following diagram illustrates the lifecycle of a hook from initialization to execution.

**Hook Execution Data Flow:**

```mermaid
graph TD
    subgraph "Initialization Phase"
        INIT["HookManager::initHooks($contexts)"]
        CONF["$conf->modules_parts['hooks']"]
        LOAD["dol_include_once('actions_module.class.php')"]
    end

    subgraph "Execution Phase"
        EXEC["HookManager::executeHooks($method, $parameters, $object, $action)"]
        SORT["ksort($this->hooksSorted) by priority"]
        CALL["$actionInstance->$method($parameters, $object, $action)"]
    end

    subgraph "Output Handling"
        RESPRINT["$hookmanager->resPrint"]
        RESARRAY["$hookmanager->resArray"]
    end

    INIT --> CONF
    CONF --> LOAD
    LOAD --> EXEC
    EXEC --> SORT
    SORT --> CALL
    CALL --> RESPRINT
    CALL --> RESARRAY
```

**Sources:**
- [htdocs/core/class/hookmanager.class.php:113-193]()
- [htdocs/core/class/hookmanager.class.php:216-335]()

### HookManager Class

The `HookManager` class coordinates hook execution. It is instantiated as the global `$hookmanager` object.

| Method/Property | Purpose |
|----------------|---------|
| `initHooks($arraycontext)` | Initializes the manager for specific contexts by loading module action classes [htdocs/core/class/hookmanager.class.php:113](). |
| `executeHooks($method, ...)` | Executes the specified method on all loaded hook handlers [htdocs/core/class/hookmanager.class.php:216](). |
| `$hooksSorted` | Stores instantiated hook objects sorted by their `priority` property (default 50) [htdocs/core/class/hookmanager.class.php:68,167](). |
| `$resPrint` | Buffer for HTML/string output returned by hooks [htdocs/core/class/hookmanager.class.php:83](). |

**Sources:**
- [htdocs/core/class/hookmanager.class.php:33-90]()
- [htdocs/core/class/hookmanager.class.php:164-167]()

### Implementing Hook Handlers

Modules implement hooks in a class named `ActionsModuleName` located in `modulename/class/actions_modulename.class.php`.

```php
// Example from Module Builder template
class ActionsMyModule extends CommonHookActions {
    public function doActions($parameters, &$object, &$action, $hookmanager) {
        // Custom logic here
        return 0; // 0 = continue, 1 = replace, <0 = error
    }
}
```

**Sources:**
- [htdocs/core/class/hookmanager.class.php:153-160]()
- [htdocs/core/class/commonhookactions.class.php:28]()

## Trigger System Overview

The Trigger System fires events when business objects undergo lifecycle changes. External modules implement trigger handlers that listen for these events. Unlike hooks, triggers are generally used for side effects (syncing, logging, notifications) rather than UI modification.

### Trigger System Architecture

**Natural Language to Code Entity Mapping:**

```mermaid
graph LR
    subgraph "Natural Language Event"
        E1["'An invoice is validated'"]
        E2["'A user logs in'"]
    end

    subgraph "Code Entity Space"
        T1["Trigger Code: 'BILL_VALIDATE'"]
        T2["Trigger Code: 'USER_LOGIN'"]
        FUNC["call_trigger()"]
        INT["Interface_XX_modYYY.class.php"]
        RUN["runTrigger()"]
    end

    E1 --> T1
    E2 --> T2
    T1 --> FUNC
    T2 --> FUNC
    FUNC --> INT
    INT --> RUN
```

**Sources:**
- [htdocs/core/triggers/dolibarrtriggers.class.php:31]()
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:67-68]()

### Workflow and Core Triggers

Dolibarr includes several core triggers that manage standard business workflows and security logging.

| File | Class | Purpose |
|------|-------|---------|
| `interface_20_modWorkflow_WorkflowManager.class.php` | `InterfaceWorkflowManager` | Handles automatic object creation (e.g., Proposal -> Order) [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:37](). |
| `interface_20_all_Logevents.class.php` | `InterfaceLogevents` | Records security events in the `llx_events` table [htdocs/core/triggers/interface_20_all_Logevents.class.php:33](). |
| `interface_50_modNotification_Notification.class.php` | `InterfaceNotification` | Dispatches email notifications based on supported events [htdocs/core/triggers/interface_50_modNotification_Notification.class.php:35](). |
| `interface_50_modLdap_Ldapsynchro.class.php` | `InterfaceLdapsynchro` | Synchronizes users and groups to LDAP [htdocs/core/triggers/interface_50_modLdap_Ldapsynchro.class.php:34](). |

**Sources:**
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:75-110]()
- [htdocs/core/triggers/interface_20_all_Logevents.class.php:119-127]()
- [htdocs/core/triggers/interface_50_modNotification_Notification.class.php:98-101]()

### Trigger Implementation (runTrigger)

Triggers must extend `DolibarrTriggers` and implement `runTrigger()`.

```php
public function runTrigger($action, $object, User $user, Translate $langs, Conf $conf) {
    if ($action == 'BILL_VALIDATE') {
        // Logic for invoice validation
    }
    return 0; // Return <0 if KO, 0 if no triggered ran, >0 if OK
}
```

**Sources:**
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:67-73]()
- [htdocs/core/triggers/interface_80_modStripe_Stripe.class.php:67-75]()

## Workflow Triggers

The Workflow module uses triggers to automate transitions between commercial documents.

**Workflow Creation Logic:**

```mermaid
sequenceDiagram
    participant P as Propal Object
    participant T as Workflow Trigger
    participant O as Commande Object

    P->>T: runTrigger('PROPAL_CLOSE_SIGNED')
    Note over T: Check WORKFLOW_PROPAL_AUTOCREATE_ORDER
    T->>O: new Commande($db)
    T->>O: createFromProposal($object, $user)
    O-->>T: return $ret
    T-->>P: return status
```

**Key Workflow Constants:**
- `WORKFLOW_PROPAL_AUTOCREATE_ORDER`: Automatically creates an order when a proposal is signed [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:79]().
- `WORKFLOW_ORDER_AUTOCREATE_INVOICE`: Automatically creates an invoice when an order is closed [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:115]().
- `WORKFLOW_ORDER_CLASSIFY_BILLED_PROPAL`: Classifies a proposal as billed when the linked order is billed [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:145]().

**Sources:**
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:76-110]()
- [htdocs/core/triggers/interface_20_modWorkflow_WorkflowManager.class.php:113-140]()
- [htdocs/admin/workflow.php:75-140]()

## Setup and Management

### FormSetup Integration
The `FormSetup` class allows modules to create administration pages that are themselves "hookable".

- `formSetupBeforeGenerateOutput`: Fired before the setup form is rendered [htdocs/core/class/html.formsetup.class.php:164]().
- `formSetupBeforeGenerateOutputButton`: Fired before the save/cancel buttons are rendered [htdocs/core/class/html.formsetup.class.php:191]().

**Sources:**
- [htdocs/core/class/html.formsetup.class.php:155-220]()
- [htdocs/modulebuilder/template/admin/setup.php:103-190]()

### Security Audit (Logevents)
The `InterfaceLogevents` trigger tracks sensitive actions such as `USER_LOGIN`, `USER_CREATE`, and `USER_DELETE` [htdocs/core/triggers/interface_20_all_Logevents.class.php:37-49](). These events are stored in the `events` table and can be viewed via `admin/tools/listevents.php` [htdocs/admin/tools/listevents.php:221-225]().

**Sources:**
- [htdocs/core/triggers/interface_20_all_Logevents.class.php:119-127]()
- [htdocs/admin/tools/listevents.php:180-184]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/admin/account.php](htdocs/accountancy/admin/account.php)
- [htdocs/accountancy/admin/accountmodel.php](htdocs/accountancy/admin/accountmodel.php)
- [htdocs/accountancy/admin/card.php](htdocs/accountancy/admin/card.php)
- [htdocs/accountancy/admin/categories.php](htdocs/accountancy/admin/categories.php)
- [htdocs/accountancy/admin/categories_list.php](htdocs/accountancy/admin/categories_list.php)
- [htdocs/accountancy/admin/closure.php](htdocs/accountancy/admin/closure.php)
- [htdocs/accountancy/admin/defaultaccounts.php](htdocs/accountancy/admin/defaultaccounts.php)
- [htdocs/accountancy/admin/fiscalyear.php](htdocs/accountancy/admin/fiscalyear.php)
- [htdocs/accountancy/admin/fiscalyear_card.php](htdocs/accountancy/admin/fiscalyear_card.php)
- [htdocs/accountancy/admin/fiscalyear_info.php](htdocs/accountancy/admin/fiscalyear_info.php)
- [htdocs/accountancy/admin/index.php](htdocs/accountancy/admin/index.php)
- [htdocs/accountancy/admin/journals_list.php](htdocs/accountancy/admin/journals_list.php)
- [htdocs/accountancy/bookkeeping/balance.php](htdocs/accountancy/bookkeeping/balance.php)
- [htdocs/accountancy/bookkeeping/card.php](htdocs/accountancy/bookkeeping/card.php)
- [htdocs/accountancy/bookkeeping/export.php](htdocs/accountancy/bookkeeping/export.php)
- [htdocs/accountancy/bookkeeping/list.php](htdocs/accountancy/bookkeeping/list.php)
- [htdocs/accountancy/bookkeeping/listbyaccount.php](htdocs/accountancy/bookkeeping/listbyaccount.php)
- [htdocs/accountancy/class/accountancyexport.class.php](htdocs/accountancy/class/accountancyexport.class.php)
- [htdocs/accountancy/class/accountingaccount.class.php](htdocs/accountancy/class/accountingaccount.class.php)
- [htdocs/accountancy/class/accountingjournal.class.php](htdocs/accountancy/class/accountingjournal.class.php)
- [htdocs/accountancy/class/bookkeeping.class.php](htdocs/accountancy/class/bookkeeping.class.php)
- [htdocs/accountancy/closure/index.php](htdocs/accountancy/closure/index.php)
- [htdocs/accountancy/journal/bankjournal.php](htdocs/accountancy/journal/bankjournal.php)
- [htdocs/accountancy/journal/expensereportsjournal.php](htdocs/accountancy/journal/expensereportsjournal.php)
- [htdocs/accountancy/journal/purchasesjournal.php](htdocs/accountancy/journal/purchasesjournal.php)
- [htdocs/accountancy/journal/sellsjournal.php](htdocs/accountancy/journal/sellsjournal.php)
- [htdocs/accountancy/journal/variousjournal.php](htdocs/accountancy/journal/variousjournal.php)
- [htdocs/accountancy/tpl/export_journal.tpl.php](htdocs/accountancy/tpl/export_journal.tpl.php)
- [htdocs/admin/compta.php](htdocs/admin/compta.php)
- [htdocs/admin/dict.php](htdocs/admin/dict.php)
- [htdocs/admin/fckeditor.php](htdocs/admin/fckeditor.php)
- [htdocs/admin/website.php](htdocs/admin/website.php)
- [htdocs/core/class/doleditor.class.php](htdocs/core/class/doleditor.class.php)
- [htdocs/core/class/fiscalyear.class.php](htdocs/core/class/fiscalyear.class.php)
- [htdocs/core/class/genericobject.class.php](htdocs/core/class/genericobject.class.php)
- [htdocs/core/class/html.formaccounting.class.php](htdocs/core/class/html.formaccounting.class.php)
- [htdocs/core/class/html.formwebsite.class.php](htdocs/core/class/html.formwebsite.class.php)
- [htdocs/core/lib/website.lib.php](htdocs/core/lib/website.lib.php)
- [htdocs/core/lib/website2.lib.php](htdocs/core/lib/website2.lib.php)
- [htdocs/core/website.inc.php](htdocs/core/website.inc.php)
- [htdocs/install/mysql/migration/11.0.0-12.0.0.sql](htdocs/install/mysql/migration/11.0.0-12.0.0.sql)
- [htdocs/langs/en_US/accountancy.lang](htdocs/langs/en_US/accountancy.lang)
- [htdocs/langs/en_US/website.lang](htdocs/langs/en_US/website.lang)
- [htdocs/theme/eldy/ckeditor/config.js](htdocs/theme/eldy/ckeditor/config.js)
- [htdocs/theme/eldy/img/save.png](htdocs/theme/eldy/img/save.png)
- [htdocs/theme/md/ckeditor/config.js](htdocs/theme/md/ckeditor/config.js)
- [htdocs/theme/md/img/save.png](htdocs/theme/md/img/save.png)
- [htdocs/website/class/website.class.php](htdocs/website/class/website.class.php)
- [htdocs/website/class/websitepage.class.php](htdocs/website/class/websitepage.class.php)
- [htdocs/website/index.php](htdocs/website/index.php)
- [htdocs/website/lib/website.lib.php](htdocs/website/lib/website.lib.php)
- [test/phpunit/WebsiteTest.php](test/phpunit/WebsiteTest.php)

</details>



This document covers specialized subsystems in Dolibarr that extend the core functionality: the Website CMS for public-facing content, the event-driven notification system, accounting integration mechanisms, membership management for foundations, the permission system architecture, multi-company support, and internationalization infrastructure.

For core business objects and workflows, see [Business Objects](#3) and [Commercial Workflow](#4). For module development and extension mechanisms, see [Module System](#8) and [Hooks and Triggers](#8.3).

---

## Website CMS

The Website CMS subsystem (`htdocs/website/`) provides complete content management capabilities for building and serving public websites. The system supports three serving modes and features dynamic PHP content execution within pages.

### Core Architecture

The CMS is built around two primary classes:

**Website Entity** [htdocs/website/class/website.class.php:38-123]()
- Represents a complete website with properties: `ref`, `description`, `lang`, `otherlang`, `virtualhost`.
- Manages website-level settings: `fk_default_home`, `use_manifest`, `position`.
- Status tracking: `STATUS_DRAFT` (0), `STATUS_VALIDATED` (1).
- CRUD operations: `create()`, `fetch()`, `update()`, `delete()`.

**WebsitePage Entity** [htdocs/website/class/websitepage.class.php:1-30]()
- Represents individual pages with: `pageurl`, `title`, `content`, `type_container`.
- Meta properties: `description`, `keywords`, `lang`, `htmlheader`.
- Page types via `type_container`: standard pages, containers, dynamic content.
- Links to parent website via `fk_website`.

**CMS Core Entity Map**
```mermaid
graph TB
    subgraph "CMS Core Classes"
        Website["Website [website.class.php]"]
        WebsitePage["WebsitePage [websitepage.class.php]"]
        
        Website -->|"fk_website"| WebsitePage
        Website -->|"fk_default_home"| WebsitePage
    end
    
    subgraph "File Generation"
        MASTER["master.inc.php [Bootstrap]"]
        TPL["page{id}.tpl.php [Templates]"]
        ALIAS["{pageurl}.php [Aliases]"]
        
        Website --> MASTER
        WebsitePage --> TPL
        WebsitePage --> ALIAS
    end
    
    subgraph "Serving Constants"
        MODE1["USEDOLIBARREDITOR [Edit]"]
        MODE2["USEDOLIBARRSERVER [Preview]"]
        MODE3["USEEXTERNALSERVER [Production]"]
    end
```
**Sources:** [htdocs/website/class/website.class.php:38-123](), [htdocs/website/index.php:177-180](), [htdocs/core/lib/website2.lib.php:32-46]()

### Serving Modes and Dynamic Content

The CMS supports three distinct serving modes and allows for embedded PHP logic.

| Mode | Constant | Purpose |
|------|----------|---------|
| Edit | `USEDOLIBARREDITOR` | Backend editing interface with CKEditor [htdocs/website/index.php:32-33]() |
| Preview | `USEDOLIBARRSERVER` | Preview via Dolibarr server [htdocs/core/lib/website.lib.php:123-127]() |
| Production | `USEEXTERNALSERVER` | Served by Apache/Nginx via generated files [htdocs/core/lib/website2.lib.php:41-43]() |

**Dynamic Execution Helpers:**
- `dolStripPhpCode()`: Removes PHP sections for safe display [htdocs/core/lib/website.lib.php:34-69]().
- `dolKeepOnlyPhpCode()`: Extracts only PHP code for execution [htdocs/core/lib/website.lib.php:78-109]().
- `dolSaveMasterFile()`: Generates the `master.inc.php` to bootstrap the Dolibarr environment on external servers [htdocs/core/lib/website2.lib.php:32-50]().

For details, see [Website CMS](#9.1).

---

## Notification System

The notification system provides event-driven notifications via email, browser alerts, or SMS when specific business events occur.

### Core Architecture

**Notify Class** [htdocs/core/class/notify.class.php:40-45]()
The `Notify` class manages notification definitions and delivery. It interacts with `llx_notify_def` for configuration and `llx_notify` for the log/queue.

**Notification Flow**
```mermaid
sequenceDiagram
    participant Obj as "Business Object (e.g. Facture)"
    participant Trigger as "Trigger System [call_trigger]"
    participant Notify as "Notify::send()"
    participant CMail as "CMailFile [SMTP Dispatch]"
    
    Obj->>Trigger: Fire Event (e.g. BILL_VALIDATE)
    Trigger->>Notify: Process Notifications
    Notify->>Notify: Resolve Recipients (User/Contact/Thirdparty)
    Notify->>CMail: Dispatch Email
```
**Sources:** [htdocs/core/class/notify.class.php:40-100]()

For details, see [Notification System](#9.2).

---

## Accounting Integration

The accounting integration system links operational documents (invoices, payments) to bookkeeping entries in the General Ledger.

### Core Concepts

- **Ventilation**: The process of dispatching document lines to specific accounting accounts [htdocs/langs/en_US/accountancy.lang:91-92]().
- **BookKeeping Class**: Manages the General Ledger and Subledger entries in `llx_accounting_bookkeeping` [htdocs/accountancy/class/bookkeeping.class.php:40-55]().
- **Piece Number**: `piece_num` is the unique transaction ID that locks a document after export [htdocs/accountancy/class/bookkeeping.class.php:172-173]().

**Accounting Entity Map**
```mermaid
graph LR
    Doc["Invoice/Expense [CommonInvoice]"]
    Line["Line Item [CommonObjectLine]"]
    AccAcc["AccountingAccount [llx_accounting_account]"]
    BK["BookKeeping [llx_accounting_bookkeeping]"]
    
    Doc --> Line
    Line -->|"fk_code_ventilation"| AccAcc
    AccAcc --> BK
    Doc -->|"piece_num"| BK
```
**Sources:** [htdocs/accountancy/class/bookkeeping.class.php:40-180](), [htdocs/accountancy/bookkeeping/list.php:148-150]()

For details, see [Accounting Integration](#9.3).

---

## Membership Management

The membership subsystem manages members (adherents) of foundations or associations, tracking lifecycles and subscriptions.

### Core Classes
- **Adherent**: Represents a member [htdocs/adherents/class/adherent.class.php:48-60]().
- **AdherentType**: Defines membership categories and fees [htdocs/adherents/class/adherent_type.class.php:40-50]().
- **Subscription**: Tracks payment periods and validity [htdocs/adherents/class/subscription.class.php:1-20]().

For details, see [Membership Management](#9.4).

---

## Permission System

The permission system controls access via a hierarchical model based on modules and individual rights.

- **hasRight()**: The core method used to check if a user has a specific permission [htdocs/website/index.php:73-75]().
- **Rights Definition**: Stored in `llx_rights_def`, mapped to users or groups.

For details, see [Permission System](#9.5).

---

## Multi-Company Support

Multi-company support enables a single Dolibarr instance to manage multiple independent entities.

- **Entity System**: Most tables use an `entity` field to isolate data [htdocs/website/class/website.class.php:133-134]().
- **getEntity()**: A helper function to determine which entities a query should target.

For details, see [Multi-Company Support](#9.6).

---

## Internationalization

The internationalization (i18n) system provides multi-language support via the `Translate` class and `.lang` files.

- **Translate Class**: Handles loading of language files and string substitution [htdocs/website/index.php:70-71]().
- **Structure**: Files are stored in `htdocs/langs/{locale}/{module}.lang`.

For details, see [Internationalization](#9.7).

---

# Page: Website CMS

# Website CMS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/fckeditor.php](htdocs/admin/fckeditor.php)
- [htdocs/core/class/doleditor.class.php](htdocs/core/class/doleditor.class.php)
- [htdocs/core/class/genericobject.class.php](htdocs/core/class/genericobject.class.php)
- [htdocs/core/class/html.formwebsite.class.php](htdocs/core/class/html.formwebsite.class.php)
- [htdocs/core/lib/website.lib.php](htdocs/core/lib/website.lib.php)
- [htdocs/core/lib/website2.lib.php](htdocs/core/lib/website2.lib.php)
- [htdocs/core/website.inc.php](htdocs/core/website.inc.php)
- [htdocs/install/mysql/migration/11.0.0-12.0.0.sql](htdocs/install/mysql/migration/11.0.0-12.0.0.sql)
- [htdocs/langs/en_US/website.lang](htdocs/langs/en_US/website.lang)
- [htdocs/theme/eldy/ckeditor/config.js](htdocs/theme/eldy/ckeditor/config.js)
- [htdocs/theme/eldy/img/save.png](htdocs/theme/eldy/img/save.png)
- [htdocs/theme/md/ckeditor/config.js](htdocs/theme/md/ckeditor/config.js)
- [htdocs/theme/md/img/save.png](htdocs/theme/md/img/save.png)
- [htdocs/website/class/website.class.php](htdocs/website/class/website.class.php)
- [htdocs/website/class/websitepage.class.php](htdocs/website/class/websitepage.class.php)
- [htdocs/website/index.php](htdocs/website/index.php)
- [htdocs/website/lib/website.lib.php](htdocs/website/lib/website.lib.php)
- [test/phpunit/WebsiteTest.php](test/phpunit/WebsiteTest.php)

</details>



## Purpose and Scope

The Website CMS subsystem provides content management capabilities for creating and managing public-facing websites within Dolibarr. It enables users to create multi-page websites with dynamic PHP content, manage website pages through a WYSIWYG editor, and serve content through multiple deployment modes (Dolibarr server, external web server, or inline editor).

---

## Architecture Overview

The Website CMS consists of three major layers:

```mermaid
graph TB
    subgraph "Editor Layer"
        EDITOR["htdocs/website/index.php<br/>USEDOLIBARREDITOR=1"]
        FORMEDITOR["FormWebsite<br/>htdocs/core/class/html.formwebsite.class.php"]
        DOLEDITOR["DolEditor<br/>htdocs/core/class/doleditor.class.php"]
    end
    
    subgraph "Business Logic Layer"
        WEBSITE["Website class<br/>htdocs/website/class/website.class.php"]
        WEBSITEPAGE["WebsitePage class<br/>htdocs/website/class/websitepage.class.php"]
        WEBSITELIB["htdocs/core/lib/website.lib.php<br/>dolWebsiteOutput()<br/>dolWebsiteReplacementOfLinks()"]
        WEBSITE2LIB["htdocs/core/lib/website2.lib.php<br/>dolSavePageContent()<br/>dolSavePageAlias()"]
    end
    
    subgraph "Serving Layer"
        PUBLICINDEX["htdocs/public/website/index.php<br/>USEDOLIBARRSERVER=1"]
        SITEFILE["DOL_DATA_ROOT/website/ref/<br/>page*.tpl.php<br/>pageurl.php"]
        MASTERINC["master.inc.php<br/>USEEXTERNALSERVER=1"]
        WEBSITEINC["htdocs/core/website.inc.php<br/>Sets $website, $websitepage, $weblangs"]
    end
    
    subgraph "Database"
        DB_WEBSITE["llx_website<br/>ref, lang, otherlang, virtualhost"]
        DB_PAGE["llx_website_page<br/>pageurl, content, type_container"]
    end
    
    EDITOR --> WEBSITE
    EDITOR --> WEBSITEPAGE
    EDITOR --> DOLEDITOR
    FORMEDITOR --> EDITOR
    
    WEBSITE --> DB_WEBSITE
    WEBSITEPAGE --> DB_PAGE
    
    WEBSITE --> WEBSITE2LIB
    WEBSITEPAGE --> WEBSITE2LIB
    WEBSITE2LIB --> SITEFILE
    
    SITEFILE --> WEBSITEINC
    PUBLICINDEX --> WEBSITEINC
    MASTERINC --> WEBSITEINC
    
    WEBSITEINC --> WEBSITELIB
    WEBSITELIB --> SITEFILE
```

**Sources:**
- [htdocs/website/index.php:32-57]()
- [htdocs/website/class/website.class.php:38-58]()
- [htdocs/website/class/websitepage.class.php:38-54]()
- [htdocs/core/lib/website.lib.php:21-24]()
- [htdocs/core/lib/website2.lib.php:20-23]()
- [htdocs/core/website.inc.php:21-27]()

---

## Core Classes and Data Model

### Website Class

The `Website` class represents a complete website. It handles the lifecycle of the site and its global configuration.

| Property | Type | Description |
|----------|------|-------------|
| `ref` | string | Unique identifier/reference name used in URLs and directory names. |
| `lang` | string | Main language code (e.g., 'en', 'fr'). |
| `otherlang` | string | Comma-separated list of alternate languages supported by the site. |
| `virtualhost` | string | Virtual host domain name for external server deployment. |
| `fk_default_home` | int | ID of the `WebsitePage` designated as the homepage. |
| `status` | int | 0=Draft/Offline, 1=Online. |

**Sources:**
- [htdocs/website/class/website.class.php:61-122]()
- [htdocs/website/class/website.class.php:171-184]()

### WebsitePage Class

The `WebsitePage` class represents individual pages or containers within a website.

| Property | Type | Description |
|----------|------|-------------|
| `pageurl` | string | Page alias/URL used for SEO-friendly routing. |
| `type_container` | string | Type: 'page', 'blogpost', 'service', 'library', 'menu'. |
| `title` | string | Page title used in `<title>` tags. |
| `content` | string | HTML/PHP content body stored in the database. |
| `htmlheader` | string | Additional HTML head content specific to this page. |
| `lang` | string | Page-specific language code. |
| `status` | int | 0=Draft, 1=Published. |
| `fk_page` | int | Parent page ID used to link translations. |

**Sources:**
- [htdocs/website/class/websitepage.class.php:66-184]()

```mermaid
erDiagram
    "Website" ||--o{ "WebsitePage" : "contains"
    "Website" {
        string ref UK
        string lang
        string otherlang
        string virtualhost
        int fk_default_home FK
    }
    "WebsitePage" {
        int fk_website FK
        int fk_page FK "translation_of"
        string pageurl UK
        string type_container
        text content
        text htmlheader
    }
```

**Sources:**
- [htdocs/website/class/website.class.php:38-58]()
- [htdocs/website/class/websitepage.class.php:38-73]()

---

## Serving Modes

The Website CMS supports three distinct serving modes, controlled by PHP constants:

### Mode 1: USEDOLIBARREDITOR (Editor Mode)
- **Constant:** `USEDOLIBARREDITOR=1`
- **Entry Point:** `htdocs/website/index.php`
- **Purpose:** Backend editor interface with CKEditor integration.
- **Behavior:** Dynamic PHP code is stripped or replaced with badges for safe editing using `dolStripPhpCode()`.

**Sources:**
- [htdocs/website/index.php:32-33]()
- [htdocs/core/lib/website.lib.php:34-69]()

### Mode 2: USEDOLIBARRSERVER (Dolibarr Server Mode)
- **Constant:** `USEDOLIBARRSERVER=1`
- **Entry Point:** `htdocs/public/website/index.php`
- **Purpose:** Serve the website through Dolibarr's standard web interface without external server configuration.
- **Behavior:** Links are rewritten to point back to the public index with `pageref` parameters.

**Sources:**
- [htdocs/core/website.inc.php:94-97]()

### Mode 3: USEEXTERNALSERVER (External Web Server)
- **Constant:** `USEEXTERNALSERVER=1`
- **Entry Point:** Generated `.php` alias files in `DOL_DATA_ROOT/website/ref/`.
- **Purpose:** High-performance serving via Apache/Nginx.
- **Behavior:** The external server's DocumentRoot points directly to the website directory. Alias files include `master.inc.php` to bootstrap the Dolibarr environment.

**Sources:**
- [htdocs/core/lib/website2.lib.php:41-44]()
- [htdocs/core/website.inc.php:98-101]()

---

## Page Types and Containers

The `type_container` determines how a page is rendered and whether it is directly accessible.

| Type | Access | Generation Logic |
|------|--------|------------------|
| `page` | Public | Full HTML structure with headers and footers. |
| `container` | Included | Portion of a page, often used for headers/footers via `includeContainer()`. |
| `service` | Internal | Pure PHP component for logic or data processing. |
| `library` | Internal | System-level shared PHP code. |

**Sources:**
- [htdocs/core/class/html.formwebsite.class.php:154-160]()
- [htdocs/core/lib/website.lib.php:554-650]()

---

## Content Management and Dynamic PHP

### PHP Execution
Website pages can contain standard PHP tags `<?php ... ?>`. When a page is requested, the environment is bootstrapped in `htdocs/core/website.inc.php`, providing access to:
- `$website`: The current `Website` object.
- `$websitepage`: The current `WebsitePage` object.
- `$weblangs`: The `Translate` object for the visitor's detected language.
- `$pagelangs`: The `Translate` object for the page's defined language.

**Sources:**
- [htdocs/core/website.inc.php:37-79]()

### Security and Filtering
To prevent XSS and malicious code execution during editing:
- `dolStripPhpCode()`: Removes PHP parts from a string for display in the editor.
- `dolKeepOnlyPhpCode()`: Extracts only the PHP logic for validation or separate storage.
- `NOSCANPOSTFORINJECTION`: A constant defining POST variables (like `PAGE_CONTENT`) that should bypass standard WAF injection checks to allow saving rich HTML and PHP.

**Sources:**
- [htdocs/website/index.php:30-30]()
- [htdocs/core/lib/website.lib.php:34-109]()

---

## File Generation System

When a page is saved, the CMS generates physical files on disk in `DOL_DATA_ROOT/website/{ref}/`.

1. **Master File:** `dolSaveMasterFile()` generates `master.inc.php` which links the website directory to the Dolibarr core bootstrap.
2. **Template File:** `dolSavePageContent()` creates `page{id}.tpl.php`. This contains the actual HTML/PHP logic and SEO metadata.
3. **Alias File:** `dolSavePageAlias()` creates `{pageurl}.php`. This is a thin wrapper that includes the template file.

**Sources:**
- [htdocs/core/lib/website2.lib.php:32-50]()
- [htdocs/core/lib/website2.lib.php:62-131]()
- [htdocs/core/lib/website2.lib.php:145-185]()

---

## CKEditor Integration

The CMS uses the `DolEditor` class to provide a WYSIWYG experience.

- **Forced CKEditor:** The system defines `FORCE_CKEDITOR` to ensure the advanced editor is available even if the global module is disabled.
- **Protected Source:** The configuration `config.protectedSource.push( /<\?[\s\S]*?\?>/g );` prevents CKEditor from corrupting PHP code within the HTML.
- **Toolbars:** Custom toolbars like `toolbar_dolibarr_mailings` and `toolbar_dolibarr_notes` are defined to restrict or expand features based on context.

**Sources:**
- [htdocs/website/index.php:33-33]()
- [htdocs/core/class/doleditor.class.php:32-115]()
- [htdocs/theme/eldy/ckeditor/config.js:23-23]()
- [htdocs/theme/eldy/ckeditor/config.js:58-84]()

---

## Virtual Host and Deployment

To deploy a website on a production server:
1. **Virtual Host:** Create an Apache/Nginx entry with `DocumentRoot` set to the website's directory in `documents/website/{ref}`.
2. **Permissions:** The web server user must have read access to the generated files and the `master.inc.php`.
3. **Language Routing:** The system automatically handles language subdirectories (e.g., `/fr/mypage.php`) by generating wrappers in `dolSavePageAlias()`.

**Sources:**
- [htdocs/langs/en_US/website.lang:51-55]()
- [htdocs/core/lib/website2.lib.php:81-128]()

---

## Implementation Details: Data Flow

```mermaid
sequenceDiagram
    participant U as User (Admin)
    participant I as website/index.php
    participant WP as WebsitePage Object
    participant L2 as website2.lib.php
    participant FS as File System

    U->>I: Save Page (action=updatecontent)
    I->>WP: update()
    WP->>L2: dolSavePageContent()
    L2->>FS: Write page{id}.tpl.php
    I->>L2: dolSavePageAlias()
    L2->>FS: Write {pageurl}.php
    L2->>FS: Write {lang}/{pageurl}.php
    I-->>U: Success Message
```

**Sources:**
- [htdocs/website/index.php:136-138]()
- [htdocs/core/lib/website2.lib.php:62-74]()
- [htdocs/core/lib/website2.lib.php:145-163]()

---

# Page: Notification System

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/emailcollector_card.php](htdocs/admin/emailcollector_card.php)
- [htdocs/admin/emailcollector_list.php](htdocs/admin/emailcollector_list.php)
- [htdocs/admin/mails.php](htdocs/admin/mails.php)
- [htdocs/admin/mails_emailing.php](htdocs/admin/mails_emailing.php)
- [htdocs/admin/mails_ingoing.php](htdocs/admin/mails_ingoing.php)
- [htdocs/admin/mails_passwordreset.php](htdocs/admin/mails_passwordreset.php)
- [htdocs/admin/mails_senderprofile_list.php](htdocs/admin/mails_senderprofile_list.php)
- [htdocs/admin/mails_templates.php](htdocs/admin/mails_templates.php)
- [htdocs/admin/mails_ticket.php](htdocs/admin/mails_ticket.php)
- [htdocs/admin/notification.php](htdocs/admin/notification.php)
- [htdocs/asset/list.php](htdocs/asset/list.php)
- [htdocs/comm/mailing/card.php](htdocs/comm/mailing/card.php)
- [htdocs/comm/mailing/class/mailing.class.php](htdocs/comm/mailing/class/mailing.class.php)
- [htdocs/comm/mailing/list.php](htdocs/comm/mailing/list.php)
- [htdocs/core/actions_massactions.inc.php](htdocs/core/actions_massactions.inc.php)
- [htdocs/core/actions_sendmails.inc.php](htdocs/core/actions_sendmails.inc.php)
- [htdocs/core/class/CMailFile.class.php](htdocs/core/class/CMailFile.class.php)
- [htdocs/core/class/emailsenderprofile.class.php](htdocs/core/class/emailsenderprofile.class.php)
- [htdocs/core/class/html.formmail.class.php](htdocs/core/class/html.formmail.class.php)
- [htdocs/core/class/notify.class.php](htdocs/core/class/notify.class.php)
- [htdocs/core/class/smtps.class.php](htdocs/core/class/smtps.class.php)
- [htdocs/core/lib/functionsnumtoword.lib.php](htdocs/core/lib/functionsnumtoword.lib.php)
- [htdocs/core/modules/modEmailCollector.class.php](htdocs/core/modules/modEmailCollector.class.php)
- [htdocs/core/tpl/card_presend.tpl.php](htdocs/core/tpl/card_presend.tpl.php)
- [htdocs/core/tpl/massactions_pre.tpl.php](htdocs/core/tpl/massactions_pre.tpl.php)
- [htdocs/emailcollector/class/emailcollector.class.php](htdocs/emailcollector/class/emailcollector.class.php)
- [htdocs/emailcollector/class/emailcollectoraction.class.php](htdocs/emailcollector/class/emailcollectoraction.class.php)
- [htdocs/emailcollector/class/emailcollectorfilter.class.php](htdocs/emailcollector/class/emailcollectorfilter.class.php)
- [htdocs/langs/en_US/admin.lang](htdocs/langs/en_US/admin.lang)
- [htdocs/langs/en_US/bills.lang](htdocs/langs/en_US/bills.lang)
- [htdocs/langs/en_US/companies.lang](htdocs/langs/en_US/companies.lang)
- [htdocs/langs/en_US/errors.lang](htdocs/langs/en_US/errors.lang)
- [htdocs/langs/en_US/mails.lang](htdocs/langs/en_US/mails.lang)
- [htdocs/langs/en_US/main.lang](htdocs/langs/en_US/main.lang)
- [htdocs/langs/en_US/members.lang](htdocs/langs/en_US/members.lang)
- [htdocs/langs/en_US/other.lang](htdocs/langs/en_US/other.lang)
- [htdocs/langs/fr_FR/accountancy.lang](htdocs/langs/fr_FR/accountancy.lang)
- [htdocs/langs/fr_FR/admin.lang](htdocs/langs/fr_FR/admin.lang)
- [htdocs/langs/fr_FR/banks.lang](htdocs/langs/fr_FR/banks.lang)
- [htdocs/langs/fr_FR/bills.lang](htdocs/langs/fr_FR/bills.lang)
- [htdocs/langs/fr_FR/blockedlog.lang](htdocs/langs/fr_FR/blockedlog.lang)
- [htdocs/langs/fr_FR/cashdesk.lang](htdocs/langs/fr_FR/cashdesk.lang)
- [htdocs/langs/fr_FR/companies.lang](htdocs/langs/fr_FR/companies.lang)
- [htdocs/langs/fr_FR/compta.lang](htdocs/langs/fr_FR/compta.lang)
- [htdocs/langs/fr_FR/errors.lang](htdocs/langs/fr_FR/errors.lang)
- [htdocs/langs/fr_FR/mails.lang](htdocs/langs/fr_FR/mails.lang)
- [htdocs/langs/fr_FR/main.lang](htdocs/langs/fr_FR/main.lang)
- [htdocs/langs/fr_FR/members.lang](htdocs/langs/fr_FR/members.lang)
- [htdocs/langs/fr_FR/modulebuilder.lang](htdocs/langs/fr_FR/modulebuilder.lang)
- [htdocs/langs/fr_FR/other.lang](htdocs/langs/fr_FR/other.lang)
- [htdocs/langs/fr_FR/website.lang](htdocs/langs/fr_FR/website.lang)

</details>



The Notification System in Dolibarr provides event-driven notifications that automatically alert users, contacts, and other recipients when specific business events occur. The system is configured through the `llx_notify_def` table and delivers notifications primarily via email, with support for browser and SMS notifications depending on configuration.

## Notification System Architecture

The notification system is triggered by business events (via the trigger system) and sends notifications to configured recipients based on subscriptions stored in the database.

### Notification System Overview

```mermaid
graph TD
    subgraph "Event_Sources"
        Triggers["Trigger System (call_trigger)"]
        Actions["Business Actions (fetch/create/validate)"]
    end
    
    subgraph "Notification_Core"
        Notify["Notify Class (core/class/notify.class.php)"]
        NotifyDef["llx_notify_def (Database Table)"]
        InterfaceNotif["InterfaceNotification (interface_50_modNotification_Notification.class.php)"]
    end
    
    subgraph "Recipient_Types"
        ToUser["Internal Users (fk_user)"]
        ToContact["Thirdparty Contacts (fk_contact)"]
        ToFixed["Fixed Emails (email)"]
    end
    
    subgraph "Delivery_Methods"
        Email["Email (CMailFile.class.php)"]
        Browser["Browser Notifications"]
        SMS["SMS"]
    end
    
    Actions --> Triggers
    Triggers --> InterfaceNotif
    InterfaceNotif --> Notify
    Notify --> NotifyDef
    NotifyDef --> ToUser
    NotifyDef --> ToContact
    NotifyDef --> ToFixed
    
    ToUser --> Email
    ToContact --> Email
    ToFixed --> Email
    
    Email --> SMTP["SMTP Server (MAIN_MAIL_SENDMODE)"]
```

Sources:
[htdocs/core/class/notify.class.php:38-39]()
[htdocs/admin/notification.php:32-34]()
[htdocs/admin/mails.php:106-115]()

### Notify Class Structure

The `Notify` class is the central entity for managing subscriptions and dispatching event-based alerts.

```mermaid
classDiagram
    class Notify {
        +int id
        +DoliDB db
        +string type
        +int event
        +int socid
        +int contact_id
        +int fk_user
        +string email
        +array arrayofnotifsupported
        +__construct(db)
        +create(user, notrigger)
        +delete(user)
        +fetch(id, socid, type)
        +getNotificationsArray(action, socid, object, notifcode)
        +send(notifcode, object, filename, mimetype, outputlangs)
    }
    
    class CMailFile {
        +string subject
        +string addr_to
        +string addr_from
        +string msg
        +sendfile()
    }
    
    Notify ..> CMailFile : instantiation in send()
```

Sources:
[htdocs/core/class/notify.class.php:38-180]()
[htdocs/core/class/CMailFile.class.php:43-204]()

## Notification Configuration

Notification subscriptions are stored in the `llx_notify_def` table and can be configured through the administration interface.

### llx_notify_def Table Structure

| Field | Type | Description |
|-------|------|-------------|
| `rowid` | int | Primary key |
| `datec` | datetime | Creation date |
| `fk_soc` | int | Third-party ID (required for context) |
| `fk_contact` | int | Contact ID (for contact notifications) |
| `fk_user` | int | User ID (for user notifications) |
| `fk_action` | int | Action/event ID from `llx_c_action_trigger` |
| `type` | varchar | Recipient type: `email`, `browser`, `sms` |

Sources:
[htdocs/core/class/notify.class.php:322-344]()
[htdocs/admin/notification.php:126-148]()

### Notification Configuration Interface

The administration interface (`htdocs/admin/notification.php`) allows configuring global behaviors and email templates.

- **Email Templates**: Configurable per event (e.g., `BILL_VALIDATE`).
- **Global Settings**: 
    - `NOTIFICATION_EMAIL_FROM`: Default sender. [htdocs/admin/notification.php:61-99]()
    - `NOTIFICATION_EMAIL_DISABLE_CONFIRM_MESSAGE`: Suppresses UI feedback.

## Supported Notification Events

The `Notify` class defines supported notification events in the static array `$arrayofnotifsupported`. These correspond to trigger action codes.

| Category | Event Code | Triggered When |
|----------|-----------|----------------|
| **Invoices** | `BILL_VALIDATE` | Customer invoice validated |
| | `BILL_PAYED` | Customer invoice paid |
| **Orders** | `ORDER_VALIDATE` | Sales order validated |
| | `ORDER_SUPPLIER_APPROVE` | Purchase order approved |
| **Proposals** | `PROPAL_VALIDATE` | Commercial proposal validated |
| **Shipments** | `SHIPPING_VALIDATE` | Shipment validated |
| **Expense Reports** | `EXPENSE_REPORT_APPROVE` | Expense report approved |
| **Leave Requests** | `HOLIDAY_APPROVE` | Leave request approved |

Sources:
[htdocs/core/class/notify.class.php:142-170]()
[htdocs/langs/en_US/other.lang:44-96]()

## Notification Delivery Process

Notifications are delivered through the trigger system and the `Notify::send()` method, which leverages `CMailFile` for SMTP/SwiftMailer dispatch.

### Delivery Flow

```mermaid
sequenceDiagram
    participant Action as "Business Action"
    participant Trigger as "interface_50_modNotification"
    participant Notify as "Notify::send()"
    participant CMailFile as "CMailFile::sendfile()"
    
    Action->>Trigger: call_trigger(EVENT_NAME, object)
    Trigger->>Notify: getNotificationsArray()
    Notify-->>Trigger: Array of subscribers
    
    loop For each subscriber
        Trigger->>Notify: send(notifcode, object, ...)
        Notify->>CMailFile: new CMailFile()
        CMailFile->>CMailFile: sendfile()
        Note right of CMailFile: Uses MAIN_MAIL_SENDMODE
    end
```

Sources:
[htdocs/core/class/notify.class.php:668-809]()
[htdocs/core/class/CMailFile.class.php:40-42]()

### CMailFile Dispatch Modes

The `CMailFile` class supports multiple delivery methods configured in `MAIN_MAIL_SENDMODE`:
- `mail`: Standard PHP mail function.
- `smtps`: SMTP/SMTPS socket library. [htdocs/admin/mails.php:112]()
- `swiftmailer`: Swift Mailer library (requires PHP 7.0+). [htdocs/admin/mails.php:114]()

Sources:
[htdocs/core/class/CMailFile.class.php:48-53]()
[htdocs/admin/mails.php:106-121]()

## Email Templates

Email templates are managed via the `CEmailTemplate` class and the `htdocs/admin/mails_templates.php` interface.

### Template Properties
- **Substitution Variables**: Templates use placeholders like `__USER_LOGIN__`, `__CONTACT_NAME__`, or `__REF__`. [htdocs/admin/mails.php:61-79]()
- **Context**: Templates are linked to specific modules (e.g., `invoice`, `order`, `emailing`). [htdocs/admin/mails_templates.php:163-174]()
- **Storage**: Stored in `llx_c_email_templates`. [htdocs/admin/mails_templates.php:158]()

Sources:
[htdocs/core/class/cemailtemplate.class.php:33]()
[htdocs/admin/mails_templates.php:117-134]()

## Mailing Campaigns

The `Mailing` class handles mass email campaigns (Newsletters/Bulk Mailing).

- **Workflow**: Create campaign -> Add targets -> Validate -> Send. [htdocs/comm/mailing/card.php:187-210]()
- **Selectors**: Targets can be selected from Third Parties, Contacts, Members, or external files. [htdocs/comm/mailing/card.php:107-115]()
- **Security**: Controlled by `MAILING_LIMIT_SENDBYWEB` to prevent timeouts in browser-based sending. [htdocs/comm/mailing/card.php:188]()

Sources:
[htdocs/comm/mailing/class/mailing.class.php:49]()
[htdocs/comm/mailing/card.php:128-131]()

## Mass Actions Email Sending

Dolibarr provides mass email sending capabilities in list views via `actions_massactions.inc.php`.

- **Mechanism**: Iterates through `toselect` IDs, fetches objects, and uses `FormMail` to prepare dispatch. [htdocs/core/actions_massactions.inc.php:141-180]()
- **Options**: Supports "one email per recipient" to group documents. [htdocs/core/actions_massactions.inc.php:155]()

Sources:
[htdocs/core/actions_massactions.inc.php:126-158]()
[htdocs/core/class/html.formmail.class.php:42-150]()

---

# Page: Accounting Integration

# Accounting Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/accountancy/admin/account.php](htdocs/accountancy/admin/account.php)
- [htdocs/accountancy/admin/accountmodel.php](htdocs/accountancy/admin/accountmodel.php)
- [htdocs/accountancy/admin/card.php](htdocs/accountancy/admin/card.php)
- [htdocs/accountancy/admin/categories.php](htdocs/accountancy/admin/categories.php)
- [htdocs/accountancy/admin/categories_list.php](htdocs/accountancy/admin/categories_list.php)
- [htdocs/accountancy/admin/closure.php](htdocs/accountancy/admin/closure.php)
- [htdocs/accountancy/admin/defaultaccounts.php](htdocs/accountancy/admin/defaultaccounts.php)
- [htdocs/accountancy/admin/fiscalyear.php](htdocs/accountancy/admin/fiscalyear.php)
- [htdocs/accountancy/admin/fiscalyear_card.php](htdocs/accountancy/admin/fiscalyear_card.php)
- [htdocs/accountancy/admin/fiscalyear_info.php](htdocs/accountancy/admin/fiscalyear_info.php)
- [htdocs/accountancy/admin/index.php](htdocs/accountancy/admin/index.php)
- [htdocs/accountancy/admin/journals_list.php](htdocs/accountancy/admin/journals_list.php)
- [htdocs/accountancy/admin/productaccount.php](htdocs/accountancy/admin/productaccount.php)
- [htdocs/accountancy/bookkeeping/balance.php](htdocs/accountancy/bookkeeping/balance.php)
- [htdocs/accountancy/bookkeeping/card.php](htdocs/accountancy/bookkeeping/card.php)
- [htdocs/accountancy/bookkeeping/export.php](htdocs/accountancy/bookkeeping/export.php)
- [htdocs/accountancy/bookkeeping/list.php](htdocs/accountancy/bookkeeping/list.php)
- [htdocs/accountancy/bookkeeping/listbyaccount.php](htdocs/accountancy/bookkeeping/listbyaccount.php)
- [htdocs/accountancy/class/accountancycategory.class.php](htdocs/accountancy/class/accountancycategory.class.php)
- [htdocs/accountancy/class/accountancyexport.class.php](htdocs/accountancy/class/accountancyexport.class.php)
- [htdocs/accountancy/class/accountingaccount.class.php](htdocs/accountancy/class/accountingaccount.class.php)
- [htdocs/accountancy/class/accountingjournal.class.php](htdocs/accountancy/class/accountingjournal.class.php)
- [htdocs/accountancy/class/bookkeeping.class.php](htdocs/accountancy/class/bookkeeping.class.php)
- [htdocs/accountancy/closure/index.php](htdocs/accountancy/closure/index.php)
- [htdocs/accountancy/customer/card.php](htdocs/accountancy/customer/card.php)
- [htdocs/accountancy/customer/index.php](htdocs/accountancy/customer/index.php)
- [htdocs/accountancy/customer/lines.php](htdocs/accountancy/customer/lines.php)
- [htdocs/accountancy/customer/list.php](htdocs/accountancy/customer/list.php)
- [htdocs/accountancy/expensereport/card.php](htdocs/accountancy/expensereport/card.php)
- [htdocs/accountancy/expensereport/index.php](htdocs/accountancy/expensereport/index.php)
- [htdocs/accountancy/expensereport/lines.php](htdocs/accountancy/expensereport/lines.php)
- [htdocs/accountancy/expensereport/list.php](htdocs/accountancy/expensereport/list.php)
- [htdocs/accountancy/journal/bankjournal.php](htdocs/accountancy/journal/bankjournal.php)
- [htdocs/accountancy/journal/expensereportsjournal.php](htdocs/accountancy/journal/expensereportsjournal.php)
- [htdocs/accountancy/journal/purchasesjournal.php](htdocs/accountancy/journal/purchasesjournal.php)
- [htdocs/accountancy/journal/sellsjournal.php](htdocs/accountancy/journal/sellsjournal.php)
- [htdocs/accountancy/journal/variousjournal.php](htdocs/accountancy/journal/variousjournal.php)
- [htdocs/accountancy/supplier/card.php](htdocs/accountancy/supplier/card.php)
- [htdocs/accountancy/supplier/index.php](htdocs/accountancy/supplier/index.php)
- [htdocs/accountancy/supplier/lines.php](htdocs/accountancy/supplier/lines.php)
- [htdocs/accountancy/supplier/list.php](htdocs/accountancy/supplier/list.php)
- [htdocs/accountancy/tpl/export_journal.tpl.php](htdocs/accountancy/tpl/export_journal.tpl.php)
- [htdocs/admin/bank_extrafields.php](htdocs/admin/bank_extrafields.php)
- [htdocs/admin/bankline_extrafields.php](htdocs/admin/bankline_extrafields.php)
- [htdocs/admin/compta.php](htdocs/admin/compta.php)
- [htdocs/admin/dict.php](htdocs/admin/dict.php)
- [htdocs/admin/website.php](htdocs/admin/website.php)
- [htdocs/compta/accounting-files.php](htdocs/compta/accounting-files.php)
- [htdocs/compta/bank/account_statement_document.php](htdocs/compta/bank/account_statement_document.php)
- [htdocs/compta/bank/annuel.php](htdocs/compta/bank/annuel.php)
- [htdocs/compta/bank/bankentries_list.php](htdocs/compta/bank/bankentries_list.php)
- [htdocs/compta/bank/bilan.php](htdocs/compta/bank/bilan.php)
- [htdocs/compta/bank/document.php](htdocs/compta/bank/document.php)
- [htdocs/compta/bank/graph.php](htdocs/compta/bank/graph.php)
- [htdocs/compta/bank/info.php](htdocs/compta/bank/info.php)
- [htdocs/compta/bank/line.php](htdocs/compta/bank/line.php)
- [htdocs/compta/bank/list.php](htdocs/compta/bank/list.php)
- [htdocs/compta/bank/releve.php](htdocs/compta/bank/releve.php)
- [htdocs/compta/bank/transfer.php](htdocs/compta/bank/transfer.php)
- [htdocs/compta/bank/treso.php](htdocs/compta/bank/treso.php)
- [htdocs/compta/journal/purchasesjournal.php](htdocs/compta/journal/purchasesjournal.php)
- [htdocs/compta/journal/sellsjournal.php](htdocs/compta/journal/sellsjournal.php)
- [htdocs/compta/localtax/clients.php](htdocs/compta/localtax/clients.php)
- [htdocs/compta/localtax/index.php](htdocs/compta/localtax/index.php)
- [htdocs/compta/localtax/list.php](htdocs/compta/localtax/list.php)
- [htdocs/compta/localtax/quadri_detail.php](htdocs/compta/localtax/quadri_detail.php)
- [htdocs/compta/resultat/clientfourn.php](htdocs/compta/resultat/clientfourn.php)
- [htdocs/compta/resultat/index.php](htdocs/compta/resultat/index.php)
- [htdocs/compta/resultat/result.php](htdocs/compta/resultat/result.php)
- [htdocs/compta/stats/byratecountry.php](htdocs/compta/stats/byratecountry.php)
- [htdocs/compta/stats/cabyprodserv.php](htdocs/compta/stats/cabyprodserv.php)
- [htdocs/compta/stats/cabyuser.php](htdocs/compta/stats/cabyuser.php)
- [htdocs/compta/stats/casoc.php](htdocs/compta/stats/casoc.php)
- [htdocs/compta/stats/index.php](htdocs/compta/stats/index.php)
- [htdocs/compta/stats/supplier_turnover.php](htdocs/compta/stats/supplier_turnover.php)
- [htdocs/compta/stats/supplier_turnover_by_prodserv.php](htdocs/compta/stats/supplier_turnover_by_prodserv.php)
- [htdocs/compta/stats/supplier_turnover_by_thirdparty.php](htdocs/compta/stats/supplier_turnover_by_thirdparty.php)
- [htdocs/compta/tva/clients.php](htdocs/compta/tva/clients.php)
- [htdocs/compta/tva/index.php](htdocs/compta/tva/index.php)
- [htdocs/compta/tva/quadri_detail.php](htdocs/compta/tva/quadri_detail.php)
- [htdocs/core/ajax/bankconciliate.php](htdocs/core/ajax/bankconciliate.php)
- [htdocs/core/class/fiscalyear.class.php](htdocs/core/class/fiscalyear.class.php)
- [htdocs/core/class/html.formaccounting.class.php](htdocs/core/class/html.formaccounting.class.php)
- [htdocs/core/lib/bank.lib.php](htdocs/core/lib/bank.lib.php)
- [htdocs/core/lib/tax.lib.php](htdocs/core/lib/tax.lib.php)
- [htdocs/core/photos_resize.php](htdocs/core/photos_resize.php)
- [htdocs/core/tpl/document_actions_post_headers.tpl.php](htdocs/core/tpl/document_actions_post_headers.tpl.php)
- [htdocs/langs/en_US/accountancy.lang](htdocs/langs/en_US/accountancy.lang)
- [htdocs/langs/en_US/banks.lang](htdocs/langs/en_US/banks.lang)
- [htdocs/langs/en_US/compta.lang](htdocs/langs/en_US/compta.lang)

</details>



The Accounting Integration system manages the **ventilation** (transfer) of business transactions from operational modules into the accounting ledger. This system acts as a bridge between the commercial workflow (invoices, expenses, payments) and the double-entry bookkeeping system.

## Overview

Accounting integration in Dolibarr acts as a one-way valve: business documents flow into the accounting system through a ventilation process. Once transferred, the `piece_num` field marks the document as "in accounting," triggering protections that prevent deletion or certain modifications.

**Key Integration Concepts:**
- **Ventilation**: The process of binding document lines to accounting accounts and transferring them to the `llx_accounting_bookkeeping` table.
- **piece_num**: A transaction grouping ID. When set in source tables, it indicates the record is locked in the ledger. [htdocs/accountancy/class/bookkeeping.class.php:170-173]()
- **getVentilExportCompta()**: Method checking ventilation status of document lines.
- **is_erasable()**: Logic preventing deletion of documents already in accounting. [htdocs/accountancy/class/bookkeeping.class.php:200-202]()

## Architecture: Business Documents to Bookkeeping

The integration creates a unidirectional flow from operational data to accounting records. The `BookKeeping` class is the central entity for managing the General Ledger and Subledger. [htdocs/accountancy/class/bookkeeping.class.php:40-41]()

**Accounting Integration Flow**

```mermaid
graph TB
    subgraph "Business Layer"
        Invoice["Facture\n(htdocs/compta/facture/class/facture.class.php)"]
        ExpReport["ExpenseReport\n(htdocs/expensereport/class/expensereport.class.php)"]
        BankLine["Account\n(htdocs/compta/bank/class/account.class.php)"]
    end
    
    subgraph "Integration Logic"
        Ventilation["Ventilation Process\n(htdocs/accountancy/customer/list.php)"]
        Binding["Account Binding\n(htdocs/core/class/html.formaccounting.class.php)"]
    end
    
    subgraph "Accounting Layer"
        Bookkeeping["BookKeeping Object\n(llx_accounting_bookkeeping)"]
        Journal["AccountingJournal\n(llx_accounting_journal)"]
        Account["AccountingAccount\n(llx_accounting_account)"]
    end
    
    Invoice --> Binding
    ExpReport --> Binding
    BankLine --> Binding
    
    Binding --> Ventilation
    Ventilation --> Bookkeeping
    Bookkeeping --> Journal
    Bookkeeping --> Account
    
    Bookkeeping -.->|"piece_num marker"| Invoice
```

Sources: [htdocs/accountancy/class/bookkeeping.class.php:40-55](), [htdocs/accountancy/customer/list.php:27-30](), [htdocs/accountancy/journal/bankjournal.php:32-35]()

## Key Integration Components

The integration system connects business objects to accounting records through specific methods and database fields:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `piece_num` | Property | Groups lines belonging to the same accounting transaction. | [htdocs/accountancy/class/bookkeeping.class.php:172-173]() |
| `BookKeeping` | Class | Main class to manage Ledger entries. | [htdocs/accountancy/class/bookkeeping.class.php:40]() |
| `AccountingJournal` | Class | Manages accounting journals (Sales, Purchase, Bank, etc.). | [htdocs/accountancy/class/accountingjournal.class.php]() |
| `AccountingAccount` | Class | Manages the Chart of Accounts (COA). | [htdocs/accountancy/class/accountingaccount.class.php]() |
| `AccountancyExport` | Class | Generates export files for external software (Cegid, Sage, FEC). | [htdocs/accountancy/class/accountancyexport.class.php:49]() |

Sources: [htdocs/accountancy/class/bookkeeping.class.php:40-180](), [htdocs/accountancy/class/accountancyexport.class.php:51-95]()

## The piece_num Tracking System

The `piece_num` (or "Number of piece") is the core mechanism for tracking accounting integration status. It is assigned during the `create()` method of the `BookKeeping` class. [htdocs/accountancy/class/bookkeeping.class.php:227-350]()

**piece_num States and Meaning**

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> Draft: Business Doc Created
    Draft --> Bound: Account Assigned (fk_code_ventilation)
    Bound --> Ventilated: BookKeeping::create()
    
    state Ventilated {
        PieceNumSet: piece_num assigned
        Locked: Document Protected
    }
    
    note right of PieceNumSet
        Stored in llx_accounting_bookkeeping.piece_num
        and source detail tables.
    end note
```

**Database Integration:**
The `BookKeeping` class maps properties like `doc_ref`, `fk_doc`, and `fk_docdet` to the source business elements to maintain traceability. [htdocs/accountancy/class/bookkeeping.class.php:78-91]()

Sources: [htdocs/accountancy/class/bookkeeping.class.php:170-177](), [htdocs/langs/en_US/accountancy.lang:8]()

## Integration Data Model

The relationship between business documents and accounting entries is maintained through foreign keys in the `accounting_bookkeeping` table.

**Business Document to Bookkeeping Relationship**

```mermaid
erDiagram
    "llx_facture" ||--o{ "llx_facturedet" : "contains"
    "llx_facturedet" ||--o| "llx_accounting_bookkeeping" : "fk_docdet"
    "llx_accounting_bookkeeping" }o--|| "llx_accounting_account" : "numero_compte"
    "llx_accounting_bookkeeping" }o--|| "llx_accounting_journal" : "code_journal"
    
    "llx_accounting_bookkeeping" {
        int rowid PK
        int piece_num "Transaction ID"
        int fk_doc "Source Doc ID"
        int fk_docdet "Source Line ID"
        string doc_type "e.g. customer_invoice"
        float debit
        float credit
    }
```

**Key Fields in BookKeeping Class:**
- `numero_compte`: The general accounting account number. [htdocs/accountancy/class/bookkeeping.class.php:110-111]()
- `subledger_account`: The auxiliary/individual account (e.g., for a specific customer). [htdocs/accountancy/class/bookkeeping.class.php:98-100]()
- `code_journal`: The code of the journal where the entry is recorded. [htdocs/accountancy/class/bookkeeping.class.php:160-162]()

Sources: [htdocs/accountancy/class/bookkeeping.class.php:73-115](), [htdocs/accountancy/journal/sellsjournal.php:143-173]()

## Ventilation and Journals

Dolibarr uses specialized journals to categorize transactions before they reach the general ledger.

### Sales and Purchase Journals
The `sellsjournal.php` and `purchasesjournal.php` pages process invoice lines. They fetch data from `facturedet` and join with `accounting_account` to suggest bindings. [htdocs/accountancy/journal/sellsjournal.php:143-173]()

### Bank Journal
The `bankjournal.php` processes bank transactions (`llx_bank`). It handles complex scenarios like currency conversions and links to third parties. [htdocs/accountancy/journal/bankjournal.php:149-165]()

**Journal Processing Sequence:**
1. **Fetch**: Retrieve lines from source (e.g., `facturedet` for Sales). [htdocs/accountancy/journal/sellsjournal.php:143]()
2. **Suggest**: Use `accountancy_code_customer` or product-specific codes. [htdocs/accountancy/journal/sellsjournal.php:147-155]()
3. **Validate**: Ensure debits and credits balance. [htdocs/accountancy/bookkeeping/card.php:140-144]()
4. **Write**: Call `BookKeeping::create()` to persist to the ledger. [htdocs/accountancy/bookkeeping/card.php:228-250]()

Sources: [htdocs/accountancy/journal/sellsjournal.php:143-173](), [htdocs/accountancy/journal/bankjournal.php:149-165](), [htdocs/accountancy/bookkeeping/card.php:139-150]()

## Export and External Integration

The `AccountancyExport` class supports various national and software-specific formats. It handles the formatting of dates, separators, and specific file structures. [htdocs/accountancy/class/accountancyexport.class.php:49-95]()

**Supported Export Types:**
- **FEC**: French Standard (Fichier des Écritures Comptables). [htdocs/accountancy/class/accountancyexport.class.php:92-94]()
- **Software Specific**: Cegid, Sage, Agiris, EBP, Quadratus, etc. [htdocs/accountancy/class/accountancyexport.class.php:55-89]()
- **Configurable CSV**: User-defined column mappings. [htdocs/accountancy/class/accountancyexport.class.php:53]()

**Configuration Constants:**
- `ACCOUNTING_EXPORT_SEPARATORCSV`: Defines the column delimiter. [htdocs/accountancy/class/accountancyexport.class.php:132]()
- `ACCOUNTING_EXPORT_ENDLINE`: Defines carriage return type. [htdocs/accountancy/class/accountancyexport.class.php:133]()

Sources: [htdocs/accountancy/class/accountancyexport.class.php:51-135](), [htdocs/langs/en_US/accountancy.lang:6-16]()

## Protection and Immutability (is_erasable)

Once a record is integrated into the bookkeeping system, it becomes protected. The `BookKeeping` class uses a cached SQL filter `can_modify_bookkeeping_sql_cached` to determine if modifications are allowed. [htdocs/accountancy/class/bookkeeping.class.php:200-202]()

**Immutability Rules:**
- If `piece_num` is set, the source document line is locked.
- If the fiscal period is closed, no entries can be added or modified for that date range. [htdocs/langs/en_US/accountancy.lang:80-95]()
- Deletion of a bookkeeping entry requires specific permissions (`accounting/mouvements/supprimer`). [htdocs/accountancy/bookkeeping/list.php:153-157]()

Sources: [htdocs/accountancy/class/bookkeeping.class.php:200-202](), [htdocs/accountancy/bookkeeping/card.php:118-120](), [htdocs/langs/en_US/accountancy.lang:95]()

---

# Page: Membership Management

# Membership Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)

</details>



The Membership Management system in Dolibarr provides comprehensive functionality for managing foundation members, associations, or any organization that requires member tracking with subscriptions. This system handles member records, membership types, subscription periods, and integrates with the billing and payment systems.

## Overview

The Membership Management system is built around three core classes:

1.  **Adherent**: Represents individual members with personal information and status. [htdocs/adherents/class/adherent.class.php:48-441]()
2.  **AdherentType**: Defines membership types with subscription rules and amounts. [htdocs/adherents/class/adherent_type.class.php:37-247]()
3.  **Subscription**: Tracks subscription periods and payments (contributions). [htdocs/adherents/class/subscription.class.php:35-170]()

### Membership Module Architecture

This diagram associates natural language concepts with the specific code entities used in the membership system.

```mermaid
graph TB
    subgraph "Code Entity Space (Classes)"
        Adherent["Adherent Class<br/>(adherent.class.php)"]
        AdherentType["AdherentType Class<br/>(adherent_type.class.php)"]
        Subscription["Subscription Class<br/>(subscription.class.php)"]
    end
    
    subgraph "External Integration Space"
        User["User Class<br/>(user.class.php)"]
        Societe["Societe Class<br/>(societe.class.php)"]
        Facture["Facture Class<br/>(facture.class.php)"]
    end
    
    subgraph "Database Space (Tables)"
        TblAdherent["llx_adherent"]
        TblAdherentType["llx_adherent_type"]
        TblSubscription["llx_subscription"]
    end
    
    Adherent -->|"fk_adherent_type"| AdherentType
    Adherent -->|"subscriptions[]"| Subscription
    Adherent -.->|"user_id"| User
    Adherent -.->|"socid"| Societe
    Subscription -.->|"fk_facture"| Facture
    
    Adherent --- TblAdherent
    AdherentType --- TblAdherentType
    Subscription --- TblSubscription
```

Sources:
- [htdocs/adherents/class/adherent.class.php:48-315]()
- [htdocs/adherents/class/adherent_type.class.php:37-110]()
- [htdocs/adherents/class/subscription.class.php:35-100]()
- [htdocs/user/class/user.class.php:49-250]()
- [htdocs/societe/class/societe.class.php:55-109]()

## Core Classes

### Adherent Class

The `Adherent` class extends `CommonObject` and represents individual members. It uses the `CommonPeople` trait for shared person-related functionality (address, email, etc.). [htdocs/adherents/class/adherent.class.php:48-50]()

**Key Properties:**

| Property | Type | Description |
| :--- | :--- | :--- |
| `typeid` | int | Foreign key to `llx_adherent_type`. [htdocs/adherents/class/adherent.class.php:223]() |
| `morphy` | string | Member nature: 'phy' (physical person) or 'mor' (moral/company). [htdocs/adherents/class/adherent.class.php:175]() |
| `statut`/`status` | int | Member status (Draft, Validated, etc.). [htdocs/adherents/class/adherent.class.php:407-420]() |
| `socid` | int | Link to a Third Party (`Societe`). [htdocs/adherents/class/adherent.class.php:135]() |
| `user_id` | int | Link to a Dolibarr `User`. [htdocs/adherents/class/adherent.class.php:240]() |
| `datefin` | date | End date of membership validity. [htdocs/adherents/class/adherent.class.php:251]() |

Sources:
- [htdocs/adherents/class/adherent.class.php:48-315]()
- [htdocs/adherents/class/adherent.class.php:358-402]()

### Member Status and Lifecycle

The system defines status constants for members in the `Adherent` class. [htdocs/adherents/class/adherent.class.php:407-420]()

| Constant | Value | Description |
| :--- | :--- | :--- |
| `STATUS_DRAFT` | -1 | Draft (not yet validated) |
| `STATUS_VALIDATED` | 1 | Validated/Active |
| `STATUS_RESILIATED` | 0 | Resigned/Terminated |
| `STATUS_EXCLUDED` | -2 | Excluded/Banned |

**Lifecycle Workflow Implementation:**

```mermaid
stateDiagram-v2
    [*] --> Draft: Adherent->create()
    Draft --> Validated: Adherent->validate()
    Validated --> Resiliated: Adherent->resiliate()
    Validated --> Excluded: Adherent->exclude()
    Draft --> [*]: Adherent->delete()
    
    note right of Validated
        Member can now receive
        subscriptions/contributions
    end note
```

Sources:
- [htdocs/adherents/class/adherent.class.php:407-420]()
- [htdocs/adherents/card.php:153-158]()

### AdherentType Class

The `AdherentType` class defines membership categories. It determines if a subscription is required and sets default amounts and durations. [htdocs/adherents/class/adherent_type.class.php:37-110]()

**Key Metadata Fields (`$fields`):**
- `subscription`: Whether a fee is required ("yes"/"no"). [htdocs/adherents/class/adherent_type.class.php:113]()
- `amount`: Default contribution amount. [htdocs/adherents/class/adherent_type.class.php:116]()
- `duration_value` / `duration_unit`: Used to calculate `datefin` (e.g., 1 year). [htdocs/adherents/class/adherent_type.class.php:118-119]()

Sources:
- [htdocs/adherents/class/adherent_type.class.php:110-119]()
- [htdocs/adherents/type.php:91-103]()

## Subscription System

### Subscription Lifecycle

Subscriptions (contributions) are handled by the `Subscription` class and the `Adherent::subscription()` method. [htdocs/adherents/class/subscription.class.php:35-100]() [htdocs/adherents/class/adherent.class.php:2186-2360]()

```mermaid
sequenceDiagram
    participant U as User (card.php)
    participant A as Adherent Instance
    participant S as Subscription Instance
    participant B as Bank Account
    
    U->>A: call subscription(date_start, amount)
    A->>S: create()
    S->>S: Calculate date_end based on AdherentType
    S-->>A: return subscription_id
    
    opt If Payment Recorded
        A->>B: addline() to llx_bank
        S->>S: update fk_bank
    end
    
    A->>A: Update datefin in llx_adherent
```

Sources:
- [htdocs/adherents/subscription.php:207-466]()
- [htdocs/adherents/class/adherent.class.php:2186-2360]()

### Duration Calculation

The end date of a subscription is calculated using the `AdherentType` parameters. The `duration_unit` can be 'd' (days), 'm' (months), or 'y' (years). [htdocs/adherents/type.php:98-99]()

Sources:
- [htdocs/adherents/class/adherent.class.php:2186-2360]()
- [htdocs/adherents/subscription.php:217-231]()

## Member Conversions and Links

### Member to User Conversion

A member can be linked to a system user. This allows members to have login credentials.
- `Adherent::user_id` stores the linked user ID. [htdocs/adherents/class/adherent.class.php:240]()
- `User::fk_member` stores the linked member ID. [htdocs/user/class/user.class.php:249]()
- The conversion is typically triggered via `User::create_from_contact()` or similar logic in `user/card.php`. [htdocs/contact/card.php:171]()

### Member to Third Party (Societe) Conversion

Members can be linked to a `Societe` (Third Party).
- `Adherent::socid` (or `fk_soc`) maintains this link. [htdocs/adherents/class/adherent.class.php:135]()
- `Societe::create_from_member()` allows generating a company record from member data. [htdocs/adherents/subscription.php:146]()

Sources:
- [htdocs/user/class/user.class.php:249]()
- [htdocs/adherents/class/adherent.class.php:135-240]()
- [htdocs/adherents/subscription.php:142-159]()

## Implementation Details

### Data Flow: Fetching Subscriptions

The `Adherent::fetch_subscriptions()` method populates the member object with historical data. [htdocs/adherents/class/adherent.class.php:1603-1748]()

```php
// Inside Adherent class
public function fetch_subscriptions() {
    // Queries llx_subscription
    // Populates $this->subscriptions[]
    // Calculates $this->first_subscription_date and $this->last_subscription_date
}
```

### IK (Indemnités Kilométriques) Calculations

While primarily managed in HR modules, membership management can integrate with IK for mileage reimbursement for volunteers. The `ExpenseReport` system is often used for this purpose. [htdocs/adherents/card.php:60]()

Sources:
- [htdocs/adherents/class/adherent.class.php:1603-1748]()
- [htdocs/adherents/card.php:44-60]()

### Database Tables Summary

| Table | Class | Purpose |
| :--- | :--- | :--- |
| `llx_adherent` | `Adherent` | Stores member profiles and current status. [htdocs/adherents/class/adherent.class.php:60]() |
| `llx_adherent_type` | `AdherentType` | Stores membership categories and pricing rules. [htdocs/adherents/class/adherent_type.class.php:42]() |
| `llx_subscription` | `Subscription` | Stores historical contribution records. [htdocs/adherents/class/subscription.class.php:45]() |

Sources:
- [htdocs/adherents/class/adherent.class.php:60]()
- [htdocs/adherents/class/adherent_type.class.php:42]()
- [htdocs/adherents/class/subscription.class.php:45]()

---

# Page: Permission System

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/agenda.php](htdocs/adherents/agenda.php)
- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/document.php](htdocs/adherents/document.php)
- [htdocs/adherents/ldap.php](htdocs/adherents/ldap.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/note.php](htdocs/adherents/note.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_ldap.php](htdocs/adherents/type_ldap.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/admin/ihm.php](htdocs/admin/ihm.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/contact/ldap.php](htdocs/contact/ldap.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/lib/usergroups.lib.php](htdocs/core/lib/usergroups.lib.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/user/agenda_extsites.php](htdocs/user/agenda_extsites.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/bank.php](htdocs/user/bank.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/class/usergroup.class.php](htdocs/user/class/usergroup.class.php)
- [htdocs/user/clicktodial.php](htdocs/user/clicktodial.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)
- [htdocs/user/document.php](htdocs/user/document.php)
- [htdocs/user/group/card.php](htdocs/user/group/card.php)
- [htdocs/user/group/ldap.php](htdocs/user/group/ldap.php)
- [htdocs/user/group/list.php](htdocs/user/group/list.php)
- [htdocs/user/group/perms.php](htdocs/user/group/perms.php)
- [htdocs/user/ldap.php](htdocs/user/ldap.php)
- [htdocs/user/note.php](htdocs/user/note.php)
- [htdocs/user/notify/card.php](htdocs/user/notify/card.php)
- [htdocs/user/param_ihm.php](htdocs/user/param_ihm.php)
- [htdocs/user/perms.php](htdocs/user/perms.php)

</details>



## Purpose and Scope

This document describes Dolibarr's permission system, which controls access to features and data throughout the application. The permission system manages who can perform which actions on which modules, with support for user-specific permissions, group-based inheritance, and multi-entity filtering.

For information about user authentication and session management, see [Security and Authentication](#2.2). For multi-company entity isolation, see [Multi-Company Support](#9.6).

---

## Core Architecture

Dolibarr's permission system is built around a hierarchical three-level structure: **module** → **permission level 1** → **permission level 2**. Permissions are defined in the database, granted to users or groups, and checked at runtime using the `User::hasRight()` method.

### Permission Structure

Title: Permission Hierarchy and Data Flow
```mermaid
graph TB
    subgraph "Permission Hierarchy"
        MODULE["Module (e.g., 'adherent', 'facture', 'user')"]
        PERM1["Permission Level 1 (e.g., 'read', 'write', 'delete')"]
        PERM2["Permission Level 2 (Optional granular control)"]
        
        MODULE --> PERM1
        PERM1 --> PERM2
    end
    
    subgraph "Database Tables"
        RIGHTSDEF[("llx_rights_def")]
        USERRIGHTS[("llx_user_rights")]
        GROUPRIGHTS[("llx_usergroup_rights")]
        GROUPUSER[("llx_usergroup_user")]
        
        RIGHTSDEF -->|"defines"| PERM1
        USERRIGHTS -->|"grants to user"| RIGHTSDEF
        GROUPRIGHTS -->|"grants to group"| RIGHTSDEF
        GROUPUSER -->|"user membership"| GROUPRIGHTS
    end
    
    subgraph "Code Entity Space"
        USER["User Class Object ($user)"]
        RIGHTS["$user->rights (stdClass hierarchy)"]
        ADMINBOOL["$user->admin (boolean)"]
        HASRIGHT["User::hasRight() function"]
        
        USER --> RIGHTS
        USER --> ADMINBOOL
        USER --> HASRIGHT
    end
    
    USERRIGHTS -. "loads into" .-> RIGHTS
    GROUPRIGHTS -. "inherited via" .-> GROUPUSER
    GROUPUSER -. "loads into" .-> RIGHTS
```

**Sources:** [htdocs/user/class/user.class.php:336-343](), [htdocs/user/class/user.class.php:884-1025]()

---

## Database Schema

### Permission Definition Table: `llx_rights_def`

This table defines all available permissions in the system. Each module descriptor registers its permissions here during module activation.

| Column | Type | Description |
|--------|------|-------------|
| `id` | int | Primary key |
| `entity` | int | Multi-company entity (0=all entities) |
| `module` | varchar(64) | Module name (e.g., 'adherent', 'user', 'facture') |
| `perms` | varchar(50) | Permission level 1 (e.g., 'read', 'write', 'delete') |
| `subperms` | varchar(50) | Permission level 2 (optional, e.g., 'all', 'own') |
| `label` | varchar(255) | Human-readable label for the permission |
| `enabled` | varchar(255) | Condition when permission is available |
| `bydefault` | tinyint | Whether permission is granted by default (0 or 1) |

### Permission Grant Tables

Title: Database Relationships for Permissions
```mermaid
erDiagram
    llx_rights_def ||--o{ llx_user_rights : "grants to user"
    llx_rights_def ||--o{ llx_usergroup_rights : "grants to group"
    llx_user ||--o{ llx_user_rights : "has rights"
    llx_usergroup ||--o{ llx_usergroup_rights : "has rights"
    llx_usergroup ||--o{ llx_usergroup_user : "has members"
    llx_user ||--o{ llx_usergroup_user : "member of"
    
    llx_rights_def {
        int id PK
        int entity
        varchar module
        varchar perms
        varchar subperms
        varchar label
        int bydefault
    }
    
    llx_user_rights {
        int fk_user FK
        int fk_id FK
        int entity
    }
    
    llx_usergroup_rights {
        int fk_usergroup FK
        int fk_id FK
        int entity
    }
    
    llx_usergroup_user {
        int fk_user FK
        int fk_usergroup FK
        int entity
    }
    
    llx_user {
        int rowid PK
        varchar login
        int admin
        int entity
    }
    
    llx_usergroup {
        int rowid PK
        varchar nom
        int entity
    }
```

**Sources:** [htdocs/user/class/user.class.php:1276-1523]()

---

## Permission Checking

### The `hasRight()` Method

The primary method for checking permissions is `User::hasRight($module, $permlevel1, $permlevel2 = '')`.

Title: User::hasRight Logic Flow
```mermaid
flowchart TD
    START["User::hasRight(module, perm1, perm2)"]
    NORMALIZE["Normalize module name (aliases)"]
    MODCHECK{"isModEnabled(module)?"}
    EXTERNAL{"$user->socid > 0?"}
    EXTRESTRICT["Apply external user restrictions"]
    ADMINCHECK{"$user->admin == 1?"}
    RIGHTSPATH["Traverse $user->rights hierarchy"]
    CHECKEXISTS{"Property exists?"}
    CHECKVALUE{"Value == 1?"}
    RETURNTRUE["return 1 (Granted)"]
    RETURNFALSE["return 0 (Denied)"]
    
    START --> NORMALIZE
    NORMALIZE --> MODCHECK
    MODCHECK -->|No| RETURNFALSE
    MODCHECK -->|Yes| EXTERNAL
    EXTERNAL -->|Yes| EXTRESTRICT
    EXTERNAL -->|No| ADMINCHECK
    EXTRESTRICT --> ADMINCHECK
    ADMINCHECK -->|Yes| RETURNTRUE
    ADMINCHECK -->|No| RIGHTSPATH
    RIGHTSPATH --> CHECKEXISTS
    CHECKEXISTS -->|No| RETURNFALSE
    CHECKEXISTS -->|Yes| CHECKVALUE
    CHECKVALUE -->|Yes| RETURNTRUE
    CHECKVALUE -->|No| RETURNFALSE
```

**Implementation details:**

1. **Module name normalization:** The method handles common aliases (e.g., `'member'` → `'adherent'`, `'invoice'` → `'facture'`).
2. **Module enabled check:** Returns `0` immediately if the module is not active via `isModEnabled()`.
3. **External user restrictions:** Users with `$user->socid > 0` are external users (linked to a third party) and have automatic restrictions:
   - Cannot have `societe->creer` (create third parties) [htdocs/user/class/user.class.php:968-970]()
   - Cannot have `societe->client->voir` (see all customers) [htdocs/user/class/user.class.php:971-973]()
   - Cannot have `societe->supprimer` (delete third parties) [htdocs/user/class/user.class.php:977-979]()
4. **Admin bypass:** If `$user->admin == 1`, the method returns `1` for most permissions. [htdocs/user/class/user.class.php:982-984]()
5. **Rights object traversal:** The method navigates the `$user->rights` object hierarchy. [htdocs/user/class/user.class.php:998-1025]()

**Sources:** [htdocs/user/class/user.class.php:884-1025]()

### Common Permission Patterns

| Permission Check | Module | Level 1 | Level 2 | Purpose |
|-----------------|--------|---------|---------|---------|
| `$user->hasRight('user', 'user', 'write')` | user | user | write | Modify other users [htdocs/user/card.php:131-133]() |
| `$user->hasRight('user', 'self', 'creer')` | user | self | creer | Modify own profile [htdocs/adherents/card.php:119-120]() |
| `$user->hasRight('societe', 'lire')` | societe | lire | - | Read third parties [htdocs/societe/card.php:164]() |
| `$user->hasRight('adherent', 'creer')` | adherent | creer | - | Create members [htdocs/adherents/card.php:127]() |

### The `restrictedArea()` Function

The `restrictedArea()` function provides page-level access control, typically called at the beginning of each page. It checks if the user has access to a specific object or module area.

```php
$result = restrictedArea($user, 'societe', $object->id, '&societe', '', 'fk_soc', 'rowid', 0);
```

**Sources:** [htdocs/societe/card.php:178](), [htdocs/user/card.php:128](), [htdocs/adherents/card.php:140]()

---

## Loading Permissions

### The `loadRights()` Method

Permissions are loaded from the database into the `$user->rights` object hierarchy via the `User::loadRights()` method.

Title: Permission Loading Sequence
```mermaid
sequenceDiagram
    participant Master as master.inc.php
    participant UserObj as User::loadRights()
    participant DB as llx_rights_def / llx_user_rights
    
    Master->>UserObj: Trigger loadRights()
    UserObj->>UserObj: Check $all_permissions_are_loaded flag
    
    alt Permissions not in cache
        UserObj->>DB: Query direct user rights
        DB-->>UserObj: Rights data
        UserObj->>DB: Query group inherited rights
        DB-->>UserObj: Rights data
        UserObj->>UserObj: Build $this->rights hierarchy
        UserObj->>UserObj: Set $all_permissions_are_loaded = 1
    end
    
    UserObj-->>Master: Return loaded User object
```

**Key implementation details:**

1. **Caching:** The `$all_permissions_are_loaded` flag prevents redundant database queries. [htdocs/user/class/user.class.php:1278-1281]()
2. **Direct grants:** Permissions granted directly to the user via `llx_user_rights` are loaded first. [htdocs/user/class/user.class.php:1310-1350]()
3. **Group inheritance:** Permissions granted to groups the user belongs to (via `llx_usergroup_user` and `llx_usergroup_rights`) are merged. [htdocs/user/class/user.class.php:1355-1410]()
4. **Object structure:** Permissions are stored as a nested `stdClass` hierarchy. [htdocs/user/class/user.class.php:1480-1510]()

**Sources:** [htdocs/user/class/user.class.php:1276-1523]()

---

## Advanced Permissions

When the global configuration `MAIN_USE_ADVANCED_PERMS` is enabled, Dolibarr provides additional granular permission controls, such as separating group management from user management.

```php
if (getDolGlobalString('MAIN_USE_ADVANCED_PERMS')) {
	$permissiontoreadgroup = (!empty($user->admin) || $user->hasRight("user", "group_advance", "read"));
	$permissiontoeditgroup = (!empty($user->admin) || $user->hasRight("user", "group_advance", "write"));
}
```

**Sources:** [htdocs/user/card.php:137-140]()

---

## Admin Users

Users with the `admin` flag set to `1` have elevated privileges.

Title: Admin Privilege Levels
```mermaid
flowchart TD
    USER["User Object"]
    ADMIN["$user->admin property"]
    ENTITY["$user->entity property"]
    
    SUPER["Super Admin (admin=1, entity=0)"]
    ENTITYADMIN["Entity Admin (admin=1, entity>0)"]
    REGULAR["Regular User (admin=0)"]
    
    USER --> ADMIN
    USER --> ENTITY
    ADMIN -->|1| ISADMIN{Check Entity}
    ISADMIN -->|0| SUPER
    ISADMIN -->|>0| ENTITYADMIN
    ADMIN -->|0| REGULAR
```

1. **Super Administrator** (`admin=1` and `entity=0`): Full system access across all entities. [htdocs/user/card.php:142-143]()
2. **Entity Administrator** (`admin=1` and `entity>0`): Full access restricted to their specific entity. [htdocs/user/card.php:131-134]()

**Sources:** [htdocs/user/class/user.class.php:179-180](), [htdocs/user/card.php:131-143]()

---

## Module-Specific Patterns

### Third Party (Societe)
- `lire`: Permission to view third party records. [htdocs/societe/card.php:164]()
- `creer`: Permission to create or modify third party records. [htdocs/societe/card.php:165]()
- `supprimer`: Permission to delete third party records. [htdocs/societe/card.php:166]()

### Members (Adherent)
- `creer`: Used for creating and editing members. [htdocs/adherents/card.php:127-132]()
- `configurer`: Permission to manage member types (AdherentType). [htdocs/adherents/type.php:172]()

**Sources:** [htdocs/societe/card.php:164-166](), [htdocs/adherents/card.php:127-132](), [htdocs/adherents/type.php:172]()

---

# Page: Multi-Company Support

# Multi-Company Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/comm/action/card.php](htdocs/comm/action/card.php)
- [htdocs/comm/action/class/actioncomm.class.php](htdocs/comm/action/class/actioncomm.class.php)
- [htdocs/comm/action/class/cactioncomm.class.php](htdocs/comm/action/class/cactioncomm.class.php)
- [htdocs/comm/action/document.php](htdocs/comm/action/document.php)
- [htdocs/comm/action/index.php](htdocs/comm/action/index.php)
- [htdocs/comm/action/info.php](htdocs/comm/action/info.php)
- [htdocs/comm/action/list.php](htdocs/comm/action/list.php)
- [htdocs/comm/action/pertype.php](htdocs/comm/action/pertype.php)
- [htdocs/comm/action/peruser.php](htdocs/comm/action/peruser.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/core/ajax/selectsearchbox.php](htdocs/core/ajax/selectsearchbox.php)
- [htdocs/core/bookmarks_page.php](htdocs/core/bookmarks_page.php)
- [htdocs/core/class/html.formactions.class.php](htdocs/core/class/html.formactions.class.php)
- [htdocs/core/lib/agenda.lib.php](htdocs/core/lib/agenda.lib.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/lib/company.lib.php](htdocs/core/lib/company.lib.php)
- [htdocs/core/multicompany_page.php](htdocs/core/multicompany_page.php)
- [htdocs/core/search_page.php](htdocs/core/search_page.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/langs/en_US/commercial.lang](htdocs/langs/en_US/commercial.lang)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/commercial.lang](htdocs/langs/fr_FR/commercial.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/resource/element_resource.php](htdocs/resource/element_resource.php)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)

</details>



## Purpose and Scope

This document describes Dolibarr's multi-company (multi-entity) architecture, which allows a single Dolibarr installation to manage data for multiple independent companies or business units. It covers the entity isolation system, data segregation via the `entity` field, core functions like `getEntity()`, and the directory structure for multi-entity file storage.

## Overview

Dolibarr's multi-company support is built around an **entity** concept. Each entity represents an independent company or business unit with its own:

- Database records (isolated via an `entity` field on tables).
- File storage directories (`multidir_output`, `multidir_temp`).
- Configuration settings (some shared, some per-entity).
- User and Contact assignments.

The system uses the global variable `$conf->entity` to track the current active entity. The core system provides basic isolation; an optional **Multicompany** module adds advanced UI and sharing features.

## Core Concepts

### The Entity Field

Almost all database tables in Dolibarr include an `entity` field (typically `INT`) that identifies which entity owns each record.

| Entity Value | Meaning |
|-------------|---------|
| 0 | Shared across all entities (e.g., dictionary data, some configuration). |
| 1 | Default entity (single-company mode). |
| 2+ | Additional entities (multi-company mode). |

The `CommonObject` base class, from which business objects like `Societe`, `User`, and `Contact` inherit, includes the `$entity` property and management flags.

```php
/**
 * @var int<0,1>|string|null
 * 0=No test on entity
 * 1=Test with field entity in local table
 * 'field@table'=Test entity into the field@table (example 'fk_soc@societe')
 */
public $ismultientitymanaged;
```

Sources:
- [htdocs/societe/class/societe.class.php:55-55]()
- [htdocs/user/class/user.class.php:49-49]()
- [htdocs/contact/class/contact.class.php:44-44]()
- [htdocs/adherents/class/adherent.class.php:48-48]()

### Entity Logic in Business Objects

Business objects explicitly define their entity relationship. For example, the `Contact` class defines the `entity` field in its `$fields` array:

```php
'entity' => array('type' => 'integer', 'label' => 'Entity', 'default' => '1', 'enabled' => 1, 'visible' => 3, 'notnull' => 1, 'position' => 30, 'index' => 1),
```

Sources:
- [htdocs/contact/class/contact.class.php:100-100]()

## Entity Functions

### getEntity() Function

The `getEntity()` function is the core of entity isolation. It returns a comma-separated list of entity IDs to include in SQL `WHERE` clauses. It is frequently used in tab generation and list views to filter contacts or linked elements.

**Usage Example in `societe_prepare_head`:**
The function is used to count contacts belonging to the current or shared entities for a specific third party.

```php
$sql = "SELECT COUNT(p.rowid) as nb";
$sql .= " FROM " . MAIN_DB_PREFIX . "socpeople as p";
// ...
$sql .= " WHERE p.fk_soc = " . ((int) $object->id);
$sql .= " AND p.entity IN (" . getEntity($object->element) . ")";
```

Sources:
- [htdocs/core/lib/company.lib.php:68-75]()

### setEntity() Function

The `setEntity()` function determines which entity to assign when creating a new object. It typically defaults to the current `$conf->entity` unless the object is being cloned or the Multicompany module overrides the logic.

## Entity Isolation Flow

The following diagram illustrates how the system transitions from a Natural Language request (e.g., "Show me my customers") to a filtered Code/Database operation.

### Request to Filtered Query Flow

```mermaid
sequenceDiagram
    participant User as "User/Browser"
    participant Main as "main.inc.php"
    participant Object as "Societe/Contact Class"
    participant DB as "DoliDB (SQL)"

    User->>Main: Request page (e.g. societe/list.php)
    Note over Main: Load $conf->entity from SESSION
    Main->>Object: fetch() or fetchAll()
    Object->>Object: Call getEntity('societe')
    Object->>DB: SELECT ... WHERE entity IN (0, 1)
    DB-->>Object: Return filtered rows
    Object-->>User: Render HTML List
```

Sources:
- [htdocs/societe/card.php:125-132]()
- [htdocs/core/lib/company.lib.php:75-75]()

## Directory Structure for Multi-Entity

Multi-entity installations isolate files by storing them in subdirectories named after the entity ID within the `documents` folder.

### Configuration Mapping

The `$conf` object manages these paths via `multidir_output` arrays. For the `Societe` module, the output directory is determined by the object's entity:

```php
$upload_dir = $conf->societe->multidir_output[isset($object->entity) ? $object->entity : 1];
```

Sources:
- [htdocs/societe/card.php:175-175]()

### Multi-Entity Storage Diagram

```mermaid
graph TD
    subgraph "Natural Language: Document Storage"
        DOCS["'Documents' Root"]
    end

    subgraph "Code Entity: File System Isolation"
        E1["/documents/entity1/"]
        E2["/documents/entity2/"]
        E3["/documents/entity3/"]
    end

    subgraph "Code Entity: $conf Object"
        MDIR["$conf->societe->multidir_output"]
    end

    DOCS --> E1
    DOCS --> E2
    DOCS --> E3
    MDIR -- "index [1]" --> E1
    MDIR -- "index [2]" --> E2
    MDIR -- "index [3]" --> E3
```

Sources:
- [htdocs/societe/card.php:175-175]()

## Multi-Entity Page and UI

Dolibarr provides a specialized page for multi-company management: `core/multicompany_page.php`. This page serves as a hub for managing multiple entities when the module is active.

### Public Entity Access
For public-facing pages (like member lists), the entity must be explicitly passed to maintain isolation:

```php
$linkofpubliclist = DOL_MAIN_URL_ROOT.'/public/members/public_list.php'.((isModEnabled('multicompany')) ? '?entity='.$conf->entity : '');
```

Sources:
- [htdocs/adherents/card.php:146-146]()
- [htdocs/core/multicompany_page.php:1-1]()

## Implementation in Core Modules

### Third Parties and Contacts
The `Societe` and `Contact` classes are fully multi-entity aware. Queries against `llx_socpeople` (contacts) always filter by the entity returned by `getEntity('contact')`.

### Members (Adherents)
The `Adherent` class manages members within the foundation. It uses `restrictedArea()` to ensure users only access members within their authorized entity.

```php
$result = restrictedArea($user, 'adherent', $object->id, '', '', 'socid', 'rowid', 0);
```

Sources:
- [htdocs/adherents/card.php:140-140]()
- [htdocs/adherents/list.php:135-135]()

### Agenda and Events
Events (`ActionComm`) support a restriction level where visibility can be limited to the company of an external user or filtered by entity.

```php
/**
 * @var int<0,2> 0=Default
 *               1=View may be restricted to sales representative...
 *               2=Same than 1 but accept record if fksoc is empty
 */
public $restrictiononfksoc = 2;
```

Sources:
- [htdocs/comm/action/class/actioncomm.class.php:74-74]()
- [htdocs/comm/action/card.php:118-125]()

## Summary of Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `getEntity()` | `functions.lib.php` | Returns SQL fragment `0, 1, ...` for `IN` clauses. |
| `setEntity()` | `functions.lib.php` | Determines entity ID for new records. |
| `restrictedArea()` | `common.lib.php` | Enforces entity and permission boundaries. |
| `societe_prepare_head()` | `company.lib.php` | Prepares UI tabs while respecting entity filtering for counts. |

Sources:
- [htdocs/core/lib/company.lib.php:43-43]()
- [htdocs/core/lib/company.lib.php:75-75]()
- [htdocs/societe/card.php:178-178]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [dev/translation/dynamic_translation_keys.lst](dev/translation/dynamic_translation_keys.lst)
- [dev/translation/ignore_translation_keys.lst](dev/translation/ignore_translation_keys.lst)
- [dev/translation/sanity_check_trans_missing_unused.sh](dev/translation/sanity_check_trans_missing_unused.sh)
- [htdocs/admin/notification.php](htdocs/admin/notification.php)
- [htdocs/blockedlog/ajax/block-add.php](htdocs/blockedlog/ajax/block-add.php)
- [htdocs/core/actions_printing.inc.php](htdocs/core/actions_printing.inc.php)
- [htdocs/core/class/google.class.php](htdocs/core/class/google.class.php)
- [htdocs/core/class/notify.class.php](htdocs/core/class/notify.class.php)
- [htdocs/core/class/translate.class.php](htdocs/core/class/translate.class.php)
- [htdocs/core/lib/functionsnumtoword.lib.php](htdocs/core/lib/functionsnumtoword.lib.php)
- [htdocs/core/modules/printing/modules_printing.php](htdocs/core/modules/printing/modules_printing.php)
- [htdocs/core/modules/printing/printgcp.modules.php](htdocs/core/modules/printing/printgcp.modules.php)
- [htdocs/core/modules/printing/printipp.modules.php](htdocs/core/modules/printing/printipp.modules.php)
- [htdocs/expedition/class/expeditionligne.class.php](htdocs/expedition/class/expeditionligne.class.php)
- [htdocs/expedition/class/expeditionlinebatch.class.php](htdocs/expedition/class/expeditionlinebatch.class.php)
- [htdocs/includes/OAuth/Common/Storage/DoliStorage.php](htdocs/includes/OAuth/Common/Storage/DoliStorage.php)
- [htdocs/langs/en_US/admin.lang](htdocs/langs/en_US/admin.lang)
- [htdocs/langs/en_US/bills.lang](htdocs/langs/en_US/bills.lang)
- [htdocs/langs/en_US/companies.lang](htdocs/langs/en_US/companies.lang)
- [htdocs/langs/en_US/errors.lang](htdocs/langs/en_US/errors.lang)
- [htdocs/langs/en_US/main.lang](htdocs/langs/en_US/main.lang)
- [htdocs/langs/en_US/members.lang](htdocs/langs/en_US/members.lang)
- [htdocs/langs/en_US/orders.lang](htdocs/langs/en_US/orders.lang)
- [htdocs/langs/en_US/other.lang](htdocs/langs/en_US/other.lang)
- [htdocs/langs/en_US/printing.lang](htdocs/langs/en_US/printing.lang)
- [htdocs/langs/en_US/propal.lang](htdocs/langs/en_US/propal.lang)
- [htdocs/langs/fr_FR/accountancy.lang](htdocs/langs/fr_FR/accountancy.lang)
- [htdocs/langs/fr_FR/admin.lang](htdocs/langs/fr_FR/admin.lang)
- [htdocs/langs/fr_FR/banks.lang](htdocs/langs/fr_FR/banks.lang)
- [htdocs/langs/fr_FR/bills.lang](htdocs/langs/fr_FR/bills.lang)
- [htdocs/langs/fr_FR/blockedlog.lang](htdocs/langs/fr_FR/blockedlog.lang)
- [htdocs/langs/fr_FR/cashdesk.lang](htdocs/langs/fr_FR/cashdesk.lang)
- [htdocs/langs/fr_FR/companies.lang](htdocs/langs/fr_FR/companies.lang)
- [htdocs/langs/fr_FR/compta.lang](htdocs/langs/fr_FR/compta.lang)
- [htdocs/langs/fr_FR/errors.lang](htdocs/langs/fr_FR/errors.lang)
- [htdocs/langs/fr_FR/mails.lang](htdocs/langs/fr_FR/mails.lang)
- [htdocs/langs/fr_FR/main.lang](htdocs/langs/fr_FR/main.lang)
- [htdocs/langs/fr_FR/members.lang](htdocs/langs/fr_FR/members.lang)
- [htdocs/langs/fr_FR/modulebuilder.lang](htdocs/langs/fr_FR/modulebuilder.lang)
- [htdocs/langs/fr_FR/other.lang](htdocs/langs/fr_FR/other.lang)
- [htdocs/langs/fr_FR/propal.lang](htdocs/langs/fr_FR/propal.lang)
- [htdocs/langs/fr_FR/website.lang](htdocs/langs/fr_FR/website.lang)
- [htdocs/modulebuilder/template/.editorconfig](htdocs/modulebuilder/template/.editorconfig)
- [htdocs/printing/admin/printing.php](htdocs/printing/admin/printing.php)
- [htdocs/printing/index.php](htdocs/printing/index.php)
- [htdocs/printing/lib/printing.lib.php](htdocs/printing/lib/printing.lib.php)
- [test/phpunit/test.php](test/phpunit/test.php)

</details>



## Purpose and Scope

This document describes Dolibarr's internationalization (i18n) system, which enables the application to support multiple languages and locales. It covers the `Translate` class, language file structure, translation methods, multi-language content storage, and the translation contribution workflow. This system ensures that all user-facing strings, date formats, and numeric separators adapt to the user's selected language.

---

## Translation System Architecture

Dolibarr uses a centralized translation system based on the `Translate` class and language files stored in the `htdocs/langs/` directory.

### Code Entity to System Name Mapping
The following diagram bridges the gap between code entities (classes, files) and the logical translation system.

```mermaid
graph TB
    subgraph "Code Entity Space (PHP Classes & Files)"
        T_CLASS["Translate Class<br/>htdocs/core/class/translate.class.php"]
        M_INC["master.inc.php<br/>htdocs/master.inc.php"]
        L_FILES["Language Files<br/>htdocs/langs/{lang_code}/*.lang"]
        F_LIB["functions.lib.php<br/>htdocs/core/lib/functions.lib.php"]
    end

    subgraph "Natural Language Space (System Names)"
        L_OBJ["Global $langs Object"]
        L_STR["Translation Strings"]
        L_DET["Language Detection"]
        L_FMT["Locale Formatting"]
    end

    M_INC -- "Instantiates" --> L_OBJ
    L_OBJ -- "Implemented by" --> T_CLASS
    T_CLASS -- "Parses" --> L_FILES
    L_FILES -- "Contains" --> L_STR
    F_LIB -- "Provides date/price helpers using" --> L_OBJ
    L_OBJ -- "Determines" --> L_DET
    L_OBJ -- "Provides" --> L_FMT
```

**Sources:**
- [htdocs/core/class/translate.class.php:32-33]()
- [htdocs/master.inc.php]()
- [htdocs/core/lib/functions.lib.php]()

---

## The Translate Class

The `Translate` class is the engine of the i18n system. It is instantiated as the global `$langs` variable during the bootstrap process.

### Key Properties and Methods

| Property/Method | Description |
|--- |--- |
| `$defaultlang` | The active language code (e.g., `en_US`). [htdocs/core/class/translate.class.php:42]() |
| `$tab_translate` | Associative array storing loaded `key => value` pairs. [htdocs/core/class/translate.class.php:58]() |
| `setDefaultLang()` | Detects and sets the user language based on browser, session, or config. [htdocs/core/class/translate.class.php:123]() |
| `load()` | Loads a specific `.lang` file into memory. [htdocs/core/class/translate.class.php:465]() |
| `trans()` | The primary method to retrieve a translated string. [htdocs/core/class/translate.class.php:605]() |

### Data Flow for Translation Request

```mermaid
sequenceDiagram
    participant App as PHP Page/Module
    participant Lang as $langs (Translate)
    participant File as .lang File (Disk)

    App->>Lang: load("bills")
    Lang->>File: Open htdocs/langs/en_US/bills.lang
    File-->>Lang: Return Key=Value pairs
    Lang->>Lang: Populate $this->tab_translate
    
    App->>Lang: trans("Invoice")
    Lang->>Lang: Search "Invoice" in $tab_translate
    Lang-->>App: Return "Invoice" (or "Facture" if fr_FR)
```

**Sources:**
- [htdocs/core/class/translate.class.php:465-550]()
- [htdocs/core/class/translate.class.php:605-650]()

---

## Language File Structure

Language files are plain text files using a `Key=Value` format. They are organized by language code (e.g., `en_US`, `fr_FR`).

### Common Files and Examples

- **`main.lang`**: Contains core UI strings and locale settings.
  - `DIRECTION=ltr` [htdocs/langs/en_US/main.lang:2]()
  - `SeparatorDecimal=.` [htdocs/langs/en_US/main.lang:15]()
  - `FormatDateShort=%m/%d/%Y` [htdocs/langs/en_US/main.lang:17]()
- **`admin.lang`**: Settings and configuration strings.
  - `Version=Version` [htdocs/langs/en_US/admin.lang:5]()
- **`errors.lang`**: Standardized error messages.
  - `ErrorFieldRequired=Field '%s' is required` [htdocs/langs/en_US/main.lang:49]()

### Translation with Parameters
Dolibarr supports dynamic substitutions using `%s`.
- **File**: `ErrorModuleRequirePHPVersion=Error, this module requires PHP version %s or higher` [htdocs/langs/en_US/admin.lang:79]()
- **Code**: `$langs->trans("ErrorModuleRequirePHPVersion", "8.1")`

**Sources:**
- [htdocs/langs/en_US/main.lang:1-32]()
- [htdocs/langs/en_US/admin.lang:1-15]()
- [htdocs/langs/en_US/errors.lang:1-20]()

---

## Multi-Language Support

Dolibarr allows storing business data (like product descriptions) in multiple languages. This is handled by the `ExtraLanguages` system.

### Database Interaction
When multi-language support is enabled for an entity (e.g., Products), translations are stored in a dedicated table suffixed with `_lang`.

| Entity | Main Table | Translation Table |
|--- |--- |--- |
| Product | `llx_product` | `llx_product_lang` |
| Category | `llx_categorie` | `llx_categorie_lang` |

### Code Implementation
The `CommonObject` class provides properties to manage these translations.
- `$array_languages`: Stores translated fields for the object. [htdocs/core/class/commonobject.class.php:200-205]()
- `Form::widgetForTranslation()`: Generates the UI flags/inputs for multi-lang fields. [htdocs/core/class/html.form.class.php:472-531]()

**Sources:**
- [htdocs/core/class/commonobject.class.php]()
- [htdocs/core/class/html.form.class.php]()

---

## Locale Handling

The `$langs` object provides helpers for locale-specific data formatting, such as dates and currencies.

### Key Functions
- **Date Formatting**: `dol_print_date()` uses strings like `FormatDateShort` from `main.lang`. [htdocs/langs/en_US/main.lang:17-22]()
- **Currency Symbols**: `getCurrencySymbol()` retrieves symbols based on ISO codes. [htdocs/core/class/translate.class.php:1150]()
- **Number to Words**: Handled by `functionsnumtoword.lib.php`. [htdocs/core/lib/functionsnumtoword.lib.php]()

### RTL (Right-to-Left) Support
The system detects if a language is RTL by checking the `DIRECTION` key in `main.lang`.
- `DIRECTION=rtl` (for Arabic/Hebrew).
- Themes use this to flip the UI layout. [htdocs/theme/eldy/style.css.php:176-177]()

**Sources:**
- [htdocs/core/class/translate.class.php]()
- [htdocs/langs/en_US/main.lang:2]()
- [htdocs/theme/eldy/style.css.php]()

---

## Translation Contribution Workflow

Dolibarr uses an automated process to manage translations across its global community.

### Key Components
1. **Source Files**: `en_US` is the reference language. All new keys must first be added to `htdocs/langs/en_US/`.
2. **Transifex Integration**: Dolibarr uses Transifex for community translations.
3. **Sanity Checks**: Scripts like `sanity_check_trans_missing_unused.sh` verify that keys used in code exist in `.lang` files. [dev/translation/sanity_check_trans_missing_unused.sh]()
4. **Ignore Lists**: Some keys are intentionally excluded from checks via `ignore_translation_keys.lst`. [dev/translation/ignore_translation_keys.lst]()

### Developer Workflow
When adding a new feature:
1. Identify the appropriate `.lang` file (e.g., `orders.lang`).
2. Add the `Key=Value` pair to the `en_US` version.
3. In PHP code, load the file: `$langs->load("orders")`.
4. Output the string: `echo $langs->trans("MyNewKey")`.

**Sources:**
- [dev/translation/ignore_translation_keys.lst]()
- [dev/translation/dynamic_translation_keys.lst]()
- [dev/translation/sanity_check_trans_missing_unused.sh]()

---

# Page: Specialized Modules

# Specialized Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/stock.php](htdocs/admin/stock.php)
- [htdocs/admin/ticket.php](htdocs/admin/ticket.php)
- [htdocs/admin/ticket_public.php](htdocs/admin/ticket_public.php)
- [htdocs/core/class/html.formother.class.php](htdocs/core/class/html.formother.class.php)
- [htdocs/core/class/html.formprojet.class.php](htdocs/core/class/html.formprojet.class.php)
- [htdocs/core/class/html.formticket.class.php](htdocs/core/class/html.formticket.class.php)
- [htdocs/core/lib/product.lib.php](htdocs/core/lib/product.lib.php)
- [htdocs/core/lib/project.lib.php](htdocs/core/lib/project.lib.php)
- [htdocs/core/modules/modStock.class.php](htdocs/core/modules/modStock.class.php)
- [htdocs/core/modules/modTicket.class.php](htdocs/core/modules/modTicket.class.php)
- [htdocs/expedition/ajax/searchfrombarcode.php](htdocs/expedition/ajax/searchfrombarcode.php)
- [htdocs/langs/en_US/projects.lang](htdocs/langs/en_US/projects.lang)
- [htdocs/langs/en_US/stocks.lang](htdocs/langs/en_US/stocks.lang)
- [htdocs/langs/en_US/ticket.lang](htdocs/langs/en_US/ticket.lang)
- [htdocs/langs/fr_FR/orders.lang](htdocs/langs/fr_FR/orders.lang)
- [htdocs/langs/fr_FR/stocks.lang](htdocs/langs/fr_FR/stocks.lang)
- [htdocs/langs/fr_FR/ticket.lang](htdocs/langs/fr_FR/ticket.lang)
- [htdocs/product/class/html.formproduct.class.php](htdocs/product/class/html.formproduct.class.php)
- [htdocs/product/inventory/ajax/searchfrombarcode.php](htdocs/product/inventory/ajax/searchfrombarcode.php)
- [htdocs/product/inventory/card.php](htdocs/product/inventory/card.php)
- [htdocs/product/inventory/class/inventory.class.php](htdocs/product/inventory/class/inventory.class.php)
- [htdocs/product/inventory/inventory.php](htdocs/product/inventory/inventory.php)
- [htdocs/product/stock/card.php](htdocs/product/stock/card.php)
- [htdocs/product/stock/class/entrepot.class.php](htdocs/product/stock/class/entrepot.class.php)
- [htdocs/product/stock/class/mouvementstock.class.php](htdocs/product/stock/class/mouvementstock.class.php)
- [htdocs/product/stock/class/productlot.class.php](htdocs/product/stock/class/productlot.class.php)
- [htdocs/product/stock/info.php](htdocs/product/stock/info.php)
- [htdocs/product/stock/list.php](htdocs/product/stock/list.php)
- [htdocs/product/stock/massstockmove.php](htdocs/product/stock/massstockmove.php)
- [htdocs/product/stock/movement_list.php](htdocs/product/stock/movement_list.php)
- [htdocs/product/stock/product.php](htdocs/product/stock/product.php)
- [htdocs/product/stock/productlot_card.php](htdocs/product/stock/productlot_card.php)
- [htdocs/product/stock/productlot_document.php](htdocs/product/stock/productlot_document.php)
- [htdocs/product/stock/productlot_list.php](htdocs/product/stock/productlot_list.php)
- [htdocs/product/stock/productlot_note.php](htdocs/product/stock/productlot_note.php)
- [htdocs/product/stock/replenish.php](htdocs/product/stock/replenish.php)
- [htdocs/product/stock/replenishorders.php](htdocs/product/stock/replenishorders.php)
- [htdocs/product/stock/stockatdate.php](htdocs/product/stock/stockatdate.php)
- [htdocs/product/stock/tpl/stockcorrection.tpl.php](htdocs/product/stock/tpl/stockcorrection.tpl.php)
- [htdocs/product/stock/tpl/stocktransfer.tpl.php](htdocs/product/stock/tpl/stocktransfer.tpl.php)
- [htdocs/product/stock/valo.php](htdocs/product/stock/valo.php)
- [htdocs/projet/activity/perday.php](htdocs/projet/activity/perday.php)
- [htdocs/projet/activity/permonth.php](htdocs/projet/activity/permonth.php)
- [htdocs/projet/activity/perweek.php](htdocs/projet/activity/perweek.php)
- [htdocs/projet/card.php](htdocs/projet/card.php)
- [htdocs/projet/class/project.class.php](htdocs/projet/class/project.class.php)
- [htdocs/projet/class/task.class.php](htdocs/projet/class/task.class.php)
- [htdocs/projet/contact.php](htdocs/projet/contact.php)
- [htdocs/projet/element.php](htdocs/projet/element.php)
- [htdocs/projet/tasks.php](htdocs/projet/tasks.php)
- [htdocs/projet/tasks/comment.php](htdocs/projet/tasks/comment.php)
- [htdocs/projet/tasks/contact.php](htdocs/projet/tasks/contact.php)
- [htdocs/projet/tasks/document.php](htdocs/projet/tasks/document.php)
- [htdocs/projet/tasks/list.php](htdocs/projet/tasks/list.php)
- [htdocs/projet/tasks/note.php](htdocs/projet/tasks/note.php)
- [htdocs/projet/tasks/task.php](htdocs/projet/tasks/task.php)
- [htdocs/projet/tasks/time.php](htdocs/projet/tasks/time.php)
- [htdocs/public/ticket/create_ticket.php](htdocs/public/ticket/create_ticket.php)
- [htdocs/public/ticket/index.php](htdocs/public/ticket/index.php)
- [htdocs/public/ticket/list.php](htdocs/public/ticket/list.php)
- [htdocs/public/ticket/view.php](htdocs/public/ticket/view.php)
- [htdocs/ticket/agenda.php](htdocs/ticket/agenda.php)
- [htdocs/ticket/card.php](htdocs/ticket/card.php)
- [htdocs/ticket/class/actions_ticket.class.php](htdocs/ticket/class/actions_ticket.class.php)
- [htdocs/ticket/class/ticket.class.php](htdocs/ticket/class/ticket.class.php)
- [htdocs/ticket/contact.php](htdocs/ticket/contact.php)
- [htdocs/ticket/document.php](htdocs/ticket/document.php)
- [htdocs/ticket/index.php](htdocs/ticket/index.php)
- [htdocs/ticket/list.php](htdocs/ticket/list.php)
- [htdocs/ticket/messaging.php](htdocs/ticket/messaging.php)

</details>



This section provides a high-level technical overview of the specialized business modules within Dolibarr. These modules extend the core ERP/CRM functionality into specific domains such as logistics, project management, customer support, and human resources.

### System Overview: Specialized Entities

The following diagram maps the high-level business concepts to their primary implementing classes and database tables.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Logistics"
        W["Warehouse (Entrepot)"] --> C1["Entrepot class"]
        C1 --> T1["llx_entrepot"]
        S["Stock Movement"] --> C2["MouvementStock class"]
        C2 --> T2["llx_stock_mouvement"]
    end

    subgraph "Collaboration"
        P["Project"] --> C3["Project class"]
        C3 --> T3["llx_projet"]
        TK["Task"] --> C4["Task class"]
        C4 --> T4["llx_projet_task"]
    end

    subgraph "Support"
        TC["Ticket"] --> C5["Ticket class"]
        C5 --> T5["llx_ticket"]
    end

    subgraph "Production"
        B["BOM"] --> C6["BOM class"]
        MO["Manufacturing Order"] --> C7["Mo class"]
    end
```
Sources: [htdocs/product/stock/class/mouvementstock.class.php:33-44](), [htdocs/projet/class/project.class.php:39-50](), [htdocs/projet/class/task.class.php:41-51](), [htdocs/ticket/class/ticket.class.php:40-55]().

---

### 10.1 Stock and Warehouse Management
The Stock module manages physical and virtual inventories across multiple locations. It relies on the `Entrepot` class to define storage areas and the `MouvementStock` class to record every inventory change.

*   **Key Entities**: `Entrepot` (Warehouses) and `MouvementStock` (Movements).
*   **Logic**: Stock can be increased or decreased automatically based on business rules (e.g., on invoice validation or shipment) defined in the module configuration [htdocs/langs/en_US/stocks.lang:75-85]().
*   **Tracking**: Supports lot and serial number tracking via the `batch` field in movements [htdocs/product/stock/class/mouvementstock.class.php:144-144]().

For details, see [Stock and Warehouse Management](#10.1).

### 10.2 Project and Task Management
The Project module allows for tracking complex business processes, opportunities, and internal workloads. It provides a hierarchical structure where `Project` objects contain multiple `Task` objects.

*   **Time Tracking**: Users record time spent on tasks, which is stored in the `llx_element_time` table and managed via `Task::addTimeSpent()` [htdocs/projet/class/task.class.php:190-210]().
*   **Views**: Supports per-day, per-week, and per-month activity views [htdocs/projet/tasks/time.php:30-33]().
*   **Interconnectivity**: Projects can be linked to almost any other Dolibarr element (Invoices, Orders, Proposals) to provide a 360-degree financial view [htdocs/core/lib/project.lib.php:131-175]().

For details, see [Project and Task Management](#10.2).

### 10.3 Ticket and Support System
The Ticket module provides a helpdesk interface for managing customer inquiries and technical issues.

*   **Lifecycle**: Tickets follow a status workflow from `STATUS_NOT_READ` (0) to `STATUS_CLOSED` (8) [htdocs/ticket/class/ticket.class.php:252-260]().
*   **Public Interface**: Includes a public-facing portal for ticket creation and tracking without requiring a full Dolibarr user account [htdocs/ticket/class/ticket.class.php:68-70]().
*   **Integration**: Tickets can be linked to Third Parties (`socid`) and Contracts (`fk_contract`) [htdocs/ticket/class/ticket.class.php:75-87]().

For details, see [Ticket and Support System](#10.3).

### 10.4 Point of Sale (TakePos)
The TakePos module provides a touch-optimized interface for retail operations. It interacts primarily with the `Facture` (Invoice) system but uses a specialized terminal UI.

*   **Terminal Logic**: Manages cash desk sessions, category-based product selection, and direct printing to receipt printers.
*   **Payment**: Integrated with standard Dolibarr payment methods but optimized for quick entry (Cash, Credit Card, Check).

For details, see [Point of Sale (TakePos)](#10.4).

### 10.5 Manufacturing (BOM and MRP)
The Manufacturing Resource Planning (MRP) system handles the production of finished goods from raw materials.

*   **BOM**: Defines the recipe or composition of a product.
*   **Manufacturing Order (MO)**: The execution entity that consumes components from stock and produces the finished product, managed by the `Mo` class.
*   **Workstations**: Integration for tracking production capacity and time per station.

For details, see [Manufacturing (BOM and MRP)](#10.5).

### 10.6 HR and Expense Management
This suite covers the internal management of employees and members.

*   **Expense Reports**: Managed by the `ExpenseReport` class, tracking employee reimbursements and IK (mileage) [htdocs/projet/element.php:80-82]().
*   **Leave Management**: Handling of holidays and leave requests with approval workflows.
*   **HRM**: Management of employee skills, jobs, and evaluations.

For details, see [HR and Expense Management](#10.6).

---

### Module Inter-Connectivity
Specialized modules frequently interact through the `CommonObject` linking system and shared library functions.

**Code Interaction Diagram**
```mermaid
sequenceDiagram
    participant P as Project (projet/class/project.class.php)
    participant T as Task (projet/class/task.class.php)
    participant S as Stock (product/stock/class/mouvementstock.class.php)

    Note over P,T: Project contains Tasks
    P->>T: fetch_lines()
    Note over T,S: Task execution can trigger stock use
    T->>S: _create(user, product, warehouse, qty, type=2)
    S-->>T: return movement_id
```
Sources: [htdocs/projet/class/project.class.php:54-54](), [htdocs/product/stock/class/mouvementstock.class.php:203-215](), [htdocs/projet/class/task.class.php:41-46]().

| Module | Primary Class | Table | Key Library |
| :--- | :--- | :--- | :--- |
| **Stock** | `MouvementStock` | `llx_stock_mouvement` | `product.lib.php` |
| **Project** | `Project` | `llx_projet` | `project.lib.php` |
| **Ticket** | `Ticket` | `llx_ticket` | `ticket.lib.php` |
| **Task** | `Task` | `llx_projet_task` | `project.lib.php` |

Sources: [htdocs/product/stock/class/mouvementstock.class.php:33-44](), [htdocs/projet/class/project.class.php:39-50](), [htdocs/ticket/class/ticket.class.php:40-55](), [htdocs/core/lib/project.lib.php:27-31]().

---

# Page: Stock and Warehouse Management

# Stock and Warehouse Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/stock.php](htdocs/admin/stock.php)
- [htdocs/admin/stocktransfer.php](htdocs/admin/stocktransfer.php)
- [htdocs/core/class/html.formother.class.php](htdocs/core/class/html.formother.class.php)
- [htdocs/core/lib/product.lib.php](htdocs/core/lib/product.lib.php)
- [htdocs/core/modules/asset/doc/pdf_standard_asset.modules.php](htdocs/core/modules/asset/doc/pdf_standard_asset.modules.php)
- [htdocs/core/modules/modStock.class.php](htdocs/core/modules/modStock.class.php)
- [htdocs/core/modules/stocktransfer/doc/pdf_eagle.modules.php](htdocs/core/modules/stocktransfer/doc/pdf_eagle.modules.php)
- [htdocs/core/modules/stocktransfer/doc/pdf_eagle_proforma.modules.php](htdocs/core/modules/stocktransfer/doc/pdf_eagle_proforma.modules.php)
- [htdocs/expedition/ajax/searchfrombarcode.php](htdocs/expedition/ajax/searchfrombarcode.php)
- [htdocs/langs/en_US/stocks.lang](htdocs/langs/en_US/stocks.lang)
- [htdocs/langs/fr_FR/orders.lang](htdocs/langs/fr_FR/orders.lang)
- [htdocs/langs/fr_FR/stocks.lang](htdocs/langs/fr_FR/stocks.lang)
- [htdocs/modulebuilder/template/core/modules/mymodule/doc/pdf_standard_myobject.modules.php](htdocs/modulebuilder/template/core/modules/mymodule/doc/pdf_standard_myobject.modules.php)
- [htdocs/product/class/html.formproduct.class.php](htdocs/product/class/html.formproduct.class.php)
- [htdocs/product/inventory/ajax/searchfrombarcode.php](htdocs/product/inventory/ajax/searchfrombarcode.php)
- [htdocs/product/inventory/card.php](htdocs/product/inventory/card.php)
- [htdocs/product/inventory/class/inventory.class.php](htdocs/product/inventory/class/inventory.class.php)
- [htdocs/product/inventory/inventory.php](htdocs/product/inventory/inventory.php)
- [htdocs/product/stock/card.php](htdocs/product/stock/card.php)
- [htdocs/product/stock/class/entrepot.class.php](htdocs/product/stock/class/entrepot.class.php)
- [htdocs/product/stock/class/mouvementstock.class.php](htdocs/product/stock/class/mouvementstock.class.php)
- [htdocs/product/stock/class/productlot.class.php](htdocs/product/stock/class/productlot.class.php)
- [htdocs/product/stock/info.php](htdocs/product/stock/info.php)
- [htdocs/product/stock/list.php](htdocs/product/stock/list.php)
- [htdocs/product/stock/massstockmove.php](htdocs/product/stock/massstockmove.php)
- [htdocs/product/stock/movement_list.php](htdocs/product/stock/movement_list.php)
- [htdocs/product/stock/product.php](htdocs/product/stock/product.php)
- [htdocs/product/stock/productlot_card.php](htdocs/product/stock/productlot_card.php)
- [htdocs/product/stock/productlot_document.php](htdocs/product/stock/productlot_document.php)
- [htdocs/product/stock/productlot_list.php](htdocs/product/stock/productlot_list.php)
- [htdocs/product/stock/productlot_note.php](htdocs/product/stock/productlot_note.php)
- [htdocs/product/stock/replenish.php](htdocs/product/stock/replenish.php)
- [htdocs/product/stock/replenishorders.php](htdocs/product/stock/replenishorders.php)
- [htdocs/product/stock/stockatdate.php](htdocs/product/stock/stockatdate.php)
- [htdocs/product/stock/stocktransfer/class/stocktransfer.class.php](htdocs/product/stock/stocktransfer/class/stocktransfer.class.php)
- [htdocs/product/stock/stocktransfer/class/stocktransferline.class.php](htdocs/product/stock/stocktransfer/class/stocktransferline.class.php)
- [htdocs/product/stock/stocktransfer/lib/stocktransfer_stocktransfer.lib.php](htdocs/product/stock/stocktransfer/lib/stocktransfer_stocktransfer.lib.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_agenda.php](htdocs/product/stock/stocktransfer/stocktransfer_agenda.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_card.php](htdocs/product/stock/stocktransfer/stocktransfer_card.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_contact.php](htdocs/product/stock/stocktransfer/stocktransfer_contact.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_document.php](htdocs/product/stock/stocktransfer/stocktransfer_document.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_list.php](htdocs/product/stock/stocktransfer/stocktransfer_list.php)
- [htdocs/product/stock/stocktransfer/stocktransfer_note.php](htdocs/product/stock/stocktransfer/stocktransfer_note.php)
- [htdocs/product/stock/tpl/stockcorrection.tpl.php](htdocs/product/stock/tpl/stockcorrection.tpl.php)
- [htdocs/product/stock/tpl/stocktransfer.tpl.php](htdocs/product/stock/tpl/stocktransfer.tpl.php)
- [htdocs/product/stock/valo.php](htdocs/product/stock/valo.php)
- [htdocs/recruitment/core/modules/recruitment/doc/pdf_standard_recruitmentjobposition.modules.php](htdocs/recruitment/core/modules/recruitment/doc/pdf_standard_recruitmentjobposition.modules.php)

</details>



The Stock and Warehouse Management system in Dolibarr handles the physical and virtual storage of products. It is centered around the management of storage locations (warehouses), the recording of inventory changes (movements), and the tracking of specific item batches (lots/serials).

## Core Classes and Entities

The system is built upon three primary data entities: Warehouses, Stock Movements, and Product Lots.

### Entrepot (Warehouse)
The `Entrepot` class represents a physical or logical storage location. Warehouses can be organized hierarchically using the `fk_parent` field [htdocs/product/stock/class/entrepot.class.php:118-118]().

*   **Key Attributes**:
    *   `label`: The name of the warehouse [htdocs/product/stock/class/entrepot.class.php:63-63]().
    *   `statut`: Status (Open/Closed) [htdocs/product/stock/class/entrepot.class.php:83-83]().
    *   `fk_project`: Association of a warehouse with a specific project [htdocs/product/stock/class/entrepot.class.php:123-123]().
*   **Implementation**: Defined in `htdocs/product/stock/class/entrepot.class.php` [htdocs/product/stock/class/entrepot.class.php:36-37]().

### MouvementStock (Stock Movement)
Every change in stock levels is recorded as a `MouvementStock`. This class tracks the "why" and "how" of stock changes.

*   **Movement Types**:
    *   `0`: Input (Manual/Correction/Inventory) [htdocs/product/stock/class/mouvementstock.class.php:70-70]().
    *   `1`: Output (Manual/Correction/Inventory) [htdocs/product/stock/class/mouvementstock.class.php:71-71]().
    *   `2`: Output (Business event: Sale, Shipment, Manufacturing) [htdocs/product/stock/class/mouvementstock.class.php:72-72]().
    *   `3`: Input (Business event: Purchase, Reception, Manufacturing) [htdocs/product/stock/class/mouvementstock.class.php:73-73]().
*   **Origin Tracking**: Movements store the source object via `origin_id` and `origin_type` (e.g., 'shipping', 'order') [htdocs/product/stock/class/mouvementstock.class.php:107-119]().

### ProductLot (Lot/Serial Tracking)
When the `productbatch` module is enabled, stock is tracked at the batch level using the `ProductLot` class. This includes tracking expiration dates (`eatby`) and sell-by dates (`sellby`) [htdocs/product/stock/class/mouvementstock.class.php:156-163]().

**Sources:** `htdocs/product/stock/class/entrepot.class.php`, `htdocs/product/stock/class/mouvementstock.class.php`.

## Data Flow: Stock Updates

Stock updates are triggered by business events or manual corrections. The system calculates two types of stock:
1.  **Real Stock**: Physical quantity currently in warehouses [htdocs/langs/en_US/stocks.lang:95-95]().
2.  **Virtual Stock**: Physical stock adjusted by pending actions (open sales orders, purchase orders, manufacturing orders) [htdocs/langs/en_US/stocks.lang:100-100]().

### Code Entity Mapping: Stock Actions

The following diagram maps the UI actions to the underlying code execution for stock movements.

Title: Stock Movement Execution Flow
```mermaid
graph TD
    subgraph "UI Layer"
        UI_CORR["Stock Correction (card.php)"]
        UI_TRANS["Stock Transfer (stocktransfer_card.php)"]
        UI_INV["Inventory (inventory.php)"]
    end

    subgraph "Logic Layer"
        M_ADD["MouvementStock::add()"]
        M_CREATE["MouvementStock::create()"]
        M_SET_ORIGIN["MouvementStock::setOrigin()"]
    end

    subgraph "Database Space"
        DB_MOV["llx_stock_mouvement"]
        DB_PROD_STOCK["llx_product_stock"]
    end

    UI_CORR --> M_ADD
    UI_TRANS --> M_ADD
    UI_INV --> M_SET_ORIGIN
    M_SET_ORIGIN --> M_ADD
    M_ADD --> DB_MOV
    M_ADD --> DB_PROD_STOCK
```
**Sources:** `htdocs/product/stock/card.php`, `htdocs/product/stock/class/mouvementstock.class.php`, `htdocs/product/inventory/inventory.php`.

## Inventory Management

Inventory is handled via the `Inventory` class [htdocs/product/inventory/class/inventory.class.php:39-39](). The workflow involves:
1.  **Creation**: A new inventory record is created for a specific warehouse [htdocs/product/inventory/class/inventory.class.php:96-96]().
2.  **Counting**: Users enter the "viewed" quantity (`qty_view`) [htdocs/product/inventory/inventory.php:193-193]().
3.  **Validation**: The system calculates the difference between `qty_stock` (theoretical) and `qty_view` (real) [htdocs/product/inventory/inventory.php:191-192]().
4.  **Recording**: Upon closing, `MouvementStock` records are generated to regulate the stock [htdocs/product/inventory/inventory.php:167-170]().

**Sources:** `htdocs/product/inventory/class/inventory.class.php`, `htdocs/product/inventory/inventory.php`.

## Stock Replenishment

The replenishment system identifies products where stock levels are below defined limits.

*   **Alert Limits**: Defined per product (`seuil_stock_alerte`) [htdocs/product/stock/product.php:79-79]().
*   **Desired Stock**: The target quantity to reach during replenishment [htdocs/product/stock/product.php:80-80]().
*   **Replenishment Rule**: Users can choose to calculate "To order" quantities based on either physical or virtual stock [htdocs/product/stock/replenish.php:134-143]().
*   **Automation**: The `replenish.php` page allows for the bulk creation of Purchase Orders (`CommandeFournisseur`) for suppliers based on these gaps [htdocs/product/stock/replenish.php:170-185]().

**Sources:** `htdocs/product/stock/replenish.php`, `htdocs/product/stock/product.php`.

## Barcode Integration

Dolibarr supports barcode scanning for stock operations. The `FormOther` class provides `getHTMLScannerForm()`, which generates a UI for mass scanning product or lot barcodes [htdocs/core/class/html.formother.class.php:73-81]().

*   **Modes**: Autodetect, Product Only, or Lot Only [htdocs/core/class/html.formother.class.php:83-91]().
*   **Action**: Scanned items can either "Add" to or "Replace" current quantities [htdocs/core/class/html.formother.class.php:93-93]().

**Sources:** `htdocs/core/class/html.formother.class.php`.

## Implementation Details: Warehouse Loading

The system uses a caching mechanism in `FormProduct` to load warehouses and their stock levels efficiently.

Title: Warehouse Loading Logic
```mermaid
graph TD
    subgraph "Class: FormProduct"
        FN_LOAD["loadWarehouses()"]
        CACHE["cache_warehouses"]
    end

    subgraph "SQL Query (htdocs/product/class/html.formproduct.class.php)"
        Q_BASE["SELECT e.rowid, e.ref, ps.reel"]
        Q_JOIN["LEFT JOIN llx_product_stock AS ps"]
        Q_BATCH["LEFT JOIN llx_product_batch AS pb"]
    end

    FN_LOAD --> Q_BASE
    Q_BASE --> Q_JOIN
    Q_JOIN --> Q_BATCH
    Q_BATCH --> CACHE
```

*   **Function**: `loadWarehouses($fk_product, $batch, ...)` [htdocs/product/class/html.formproduct.class.php:87-87]().
*   **Filtering**: Supports filtering by status (Open/Closed) and entity [htdocs/product/class/html.formproduct.class.php:97-105]().
*   **Hierarchical Paths**: The function `get_parent_path()` is used to build the full label for nested warehouses [htdocs/product/class/html.formproduct.class.php:177-177]().

**Sources:** `htdocs/product/class/html.formproduct.class.php`.

## Summary Table: Key Files

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Warehouse Logic** | `htdocs/product/stock/class/entrepot.class.php` | CRUD for storage locations |
| **Movement Logic** | `htdocs/product/stock/class/mouvementstock.class.php` | Core engine for stock increments/decrements |
| **Inventory UI** | `htdocs/product/inventory/inventory.php` | Interface for stock counting and regulation |
| **Replenishment** | `htdocs/product/stock/replenish.php` | Logic for calculating stock gaps and ordering |
| **UI Helpers** | `htdocs/product/class/html.formproduct.class.php` | HTML select lists and warehouse loaders |

**Sources:** `htdocs/product/stock/class/entrepot.class.php`, `htdocs/product/stock/class/mouvementstock.class.php`, `htdocs/product/inventory/inventory.php`, `htdocs/product/stock/replenish.php`, `htdocs/product/class/html.formproduct.class.php`.

---

# Page: Project and Task Management

# Project and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/core/class/html.formprojet.class.php](htdocs/core/class/html.formprojet.class.php)
- [htdocs/core/lib/project.lib.php](htdocs/core/lib/project.lib.php)
- [htdocs/langs/en_US/projects.lang](htdocs/langs/en_US/projects.lang)
- [htdocs/projet/activity/perday.php](htdocs/projet/activity/perday.php)
- [htdocs/projet/activity/permonth.php](htdocs/projet/activity/permonth.php)
- [htdocs/projet/activity/perweek.php](htdocs/projet/activity/perweek.php)
- [htdocs/projet/card.php](htdocs/projet/card.php)
- [htdocs/projet/class/project.class.php](htdocs/projet/class/project.class.php)
- [htdocs/projet/class/task.class.php](htdocs/projet/class/task.class.php)
- [htdocs/projet/contact.php](htdocs/projet/contact.php)
- [htdocs/projet/element.php](htdocs/projet/element.php)
- [htdocs/projet/tasks.php](htdocs/projet/tasks.php)
- [htdocs/projet/tasks/comment.php](htdocs/projet/tasks/comment.php)
- [htdocs/projet/tasks/contact.php](htdocs/projet/tasks/contact.php)
- [htdocs/projet/tasks/document.php](htdocs/projet/tasks/document.php)
- [htdocs/projet/tasks/list.php](htdocs/projet/tasks/list.php)
- [htdocs/projet/tasks/note.php](htdocs/projet/tasks/note.php)
- [htdocs/projet/tasks/task.php](htdocs/projet/tasks/task.php)
- [htdocs/projet/tasks/time.php](htdocs/projet/tasks/time.php)

</details>



The Project and Task management system in Dolibarr provides a robust framework for tracking business initiatives, structured work breakdowns, and human resource allocation. It supports both public and private visibility models, complex time tracking across different temporal views, and deep integration with commercial documents (invoices, orders, proposals) to track project profitability and progress.

## Core Business Objects

The architecture is centered around two primary classes: `Project` and `Task`.

### Project Class
The `Project` class ([htdocs/projet/class/project.class.php:39-40]()) handles high-level project metadata. It extends `CommonObject` to inherit standard Dolibarr features like ExtraFields, Triggers, and CRUD methods.

Key attributes include:
*   **Visibility**: Managed via the `public` property ([htdocs/projet/class/project.class.php:154-156]()). A value of `1` makes the project visible to all users with read permissions, while `0` restricts it to assigned contacts.
*   **Usage Flags**: Boolean flags like `usage_opportunity`, `usage_task`, and `usage_bill_time` determine which features are enabled for a specific project instance ([htdocs/projet/class/project.class.php:164-177]()).
*   **Opportunity Tracking**: Fields like `opp_status`, `opp_amount`, and `opp_percent` allow projects to function as a lead pipeline ([htdocs/projet/class/project.class.php:215-243]()).

### Task Class
The `Task` class ([htdocs/projet/class/task.class.php:41-42]()) represents a specific unit of work within a project. It extends `CommonObjectLine`.

Key attributes include:
*   **Hierarchy**: Tasks support parent-child relationships via `fk_task_parent` ([htdocs/projet/class/task.class.php:71-73]()).
*   **Workload**: Tracking of `planned_workload` (estimated) vs `duration_effective` (actual time spent) ([htdocs/projet/class/task.class.php:86-94]()).
*   **Progress**: Managed through `progress` (declared percentage) and calculated consumption ([htdocs/projet/class/task.class.php:102-104]()).

### Data Flow: Project and Task Interaction
The following diagram illustrates the relationship between the primary classes and the database tables.

**Project and Task Entity Relationship**
```mermaid
classDiagram
    class Project {
        +int id
        +string ref
        +int public
        +int usage_task
        +fetch()
        +create()
    }
    class Task {
        +int id
        +int fk_projet
        +int fk_task_parent
        +int planned_workload
        +addTimeSpent()
    }
    class TimeSpent {
        +int fk_task
        +int fk_user
        +int duration
        +date element_date
    }

    Project "1" -- "*" Task : contains
    Task "1" -- "*" TimeSpent : logs
    Task "1" -- "0..1" Task : parent
```
Sources: [htdocs/projet/class/project.class.php:39-64](), [htdocs/projet/class/task.class.php:41-73](), [htdocs/projet/class/task.class.php:190-210]()

---

## Time Tracking System

Dolibarr implements a multi-view time tracking system to allow users to log "Time Spent" on tasks.

### Time Spent Persistence
Time entries are stored in the `llx_element_time` table, managed primarily through the `Task::addTimeSpent()` logic and the `TimeSpent` class ([htdocs/projet/class/task.class.php:35](), [htdocs/projet/class/task.class.php:67-68]()).

### Temporal Views
The system provides three distinct entry interfaces:
1.  **Per Day View** (`perday.php`): Focuses on a specific date for a single user, showing all tasks active on that day ([htdocs/projet/activity/perday.php:24-27]()).
2.  **Per Week View** (`perweek.php`): A grid interface for a specific week, allowing rapid entry across multiple days and tasks ([htdocs/projet/activity/perweek.php:24-27]()).
3.  **Per Month View** (`permonth.php`): Provides a high-level monthly calendar of consumed time.

### Implementation Logic
When time is logged, the system calculates:
*   **Consumed Time**: Sum of all entries for a task ([htdocs/projet/class/task.class.php:175-176]()).
*   **Progress on Consumption**: A ratio of `duration_effective` / `planned_workload` ([htdocs/langs/en_US/projects.lang:89]()).

Sources: [htdocs/projet/tasks/time.php:30-33](), [htdocs/projet/activity/perday.php:1-27](), [htdocs/projet/activity/perweek.php:1-27]()

---

## Project Members and Contacts

Project visibility and permissions are often dictated by "Project Contacts."

*   **Internal Contacts**: Dolibarr users assigned to the project.
*   **External Contacts**: Third-party contacts (customers/suppliers) linked to the project.

The function `project_prepare_head()` handles the tab generation and includes a badge showing the count of assigned contacts using `liste_contact()` ([htdocs/core/lib/project.lib.php:41-70]()).

Sources: [htdocs/core/lib/project.lib.php:52-70](), [htdocs/projet/class/project.class.php:154-156]()

---

## Linked Elements and Integration

Projects serve as a "container" for other Dolibarr elements. The `element.php` page displays all objects linked to a project ([htdocs/projet/element.php:32-35]()).

### Supported Integrations
The project module can link to:
*   **Commercial**: Proposals (`propal`), Orders (`commande`), Invoices (`facture`) ([htdocs/projet/element.php:83-99]()).
*   **Operations**: Shipments (`expedition`), Interventions (`fichinter`), Manufacturing Orders (`mo`) ([htdocs/projet/element.php:77-96]()).
*   **Financial**: Expense Reports (`expensereport`), Salaries (`salary`), Various Payments ([htdocs/projet/element.php:80-112]()).

The linking is established via the `fk_project` field in the respective element tables. The `Project::getElementCount()` method is used to aggregate these counts for the UI tabs ([htdocs/core/lib/project.lib.php:143-175]()).

Sources: [htdocs/projet/element.php:56-122](), [htdocs/core/lib/project.lib.php:131-175]()

---

## Gantt Chart and UI Components

### Gantt Chart Integration
Dolibarr provides a Gantt view to visualize task timelines and dependencies. It utilizes the `date_start` and `date_end` fields of the `Task` class ([htdocs/projet/class/task.class.php:117-130]()).

### UI Form Helpers
The `FormProjets` class provides specialized methods for rendering project-related HTML:
*   `select_projects()`: Renders a dropdown or an AJAX autocompleter for project selection ([htdocs/core/class/html.formprojet.class.php:88-132]()).
*   `ajax_autocompleter()`: Used when `PROJECT_USE_SEARCH_TO_SELECT` is enabled to handle large volumes of projects ([htdocs/core/class/html.formprojet.class.php:116]()).

**UI to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Project Dropdown"]
        B["Time Entry Grid"]
        C["Task List"]
    end

    subgraph "Code Entity Space"
        A -->|calls| F1["FormProjets::select_projects()"]
        F1 -->|uses| T1["llx_projet"]
        B -->|processed by| P1["htdocs/projet/activity/perweek.php"]
        P1 -->|updates| T2["llx_element_time"]
        C -->|rendered by| P2["htdocs/projet/tasks/list.php"]
        P2 -->|fetches| O1["Task class"]
    end
```
Sources: [htdocs/core/class/html.formprojet.class.php:88-119](), [htdocs/projet/activity/perweek.php:1-27](), [htdocs/projet/tasks/list.php:25-38]()

---

## Opportunity and Lead Pipeline

When `usage_opportunity` is enabled, projects track a sales pipeline.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `opp_status` | Current stage (Lead, Proposal, Won, Lost) | [htdocs/projet/class/project.class.php:217-218]() |
| `opp_amount` | Potential revenue | [htdocs/projet/class/project.class.php:232-233]() |
| `opp_percent` | Probability of closing | [htdocs/projet/class/project.class.php:237-238]() |
| `opp_weighted_amount` | Amount * Probability | [htdocs/projet/class/project.class.php:242-243]() |

The status codes are stored in the dictionary table `llx_c_lead_status` ([htdocs/projet/class/project.class.php:217]()).

Sources: [htdocs/projet/class/project.class.php:164-166](), [htdocs/projet/class/project.class.php:215-243]()

---

# Page: Ticket and Support System

# Ticket and Support System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/emailcollector_card.php](htdocs/admin/emailcollector_card.php)
- [htdocs/admin/emailcollector_list.php](htdocs/admin/emailcollector_list.php)
- [htdocs/admin/mails_senderprofile_list.php](htdocs/admin/mails_senderprofile_list.php)
- [htdocs/admin/ticket.php](htdocs/admin/ticket.php)
- [htdocs/admin/ticket_public.php](htdocs/admin/ticket_public.php)
- [htdocs/asset/list.php](htdocs/asset/list.php)
- [htdocs/core/class/emailsenderprofile.class.php](htdocs/core/class/emailsenderprofile.class.php)
- [htdocs/core/class/html.formticket.class.php](htdocs/core/class/html.formticket.class.php)
- [htdocs/core/modules/modEmailCollector.class.php](htdocs/core/modules/modEmailCollector.class.php)
- [htdocs/core/modules/modTicket.class.php](htdocs/core/modules/modTicket.class.php)
- [htdocs/emailcollector/class/emailcollector.class.php](htdocs/emailcollector/class/emailcollector.class.php)
- [htdocs/emailcollector/class/emailcollectoraction.class.php](htdocs/emailcollector/class/emailcollectoraction.class.php)
- [htdocs/emailcollector/class/emailcollectorfilter.class.php](htdocs/emailcollector/class/emailcollectorfilter.class.php)
- [htdocs/langs/en_US/ticket.lang](htdocs/langs/en_US/ticket.lang)
- [htdocs/langs/fr_FR/ticket.lang](htdocs/langs/fr_FR/ticket.lang)
- [htdocs/public/ticket/create_ticket.php](htdocs/public/ticket/create_ticket.php)
- [htdocs/public/ticket/index.php](htdocs/public/ticket/index.php)
- [htdocs/public/ticket/list.php](htdocs/public/ticket/list.php)
- [htdocs/public/ticket/view.php](htdocs/public/ticket/view.php)
- [htdocs/ticket/agenda.php](htdocs/ticket/agenda.php)
- [htdocs/ticket/card.php](htdocs/ticket/card.php)
- [htdocs/ticket/class/actions_ticket.class.php](htdocs/ticket/class/actions_ticket.class.php)
- [htdocs/ticket/class/ticket.class.php](htdocs/ticket/class/ticket.class.php)
- [htdocs/ticket/contact.php](htdocs/ticket/contact.php)
- [htdocs/ticket/document.php](htdocs/ticket/document.php)
- [htdocs/ticket/index.php](htdocs/ticket/index.php)
- [htdocs/ticket/list.php](htdocs/ticket/list.php)
- [htdocs/ticket/messaging.php](htdocs/ticket/messaging.php)

</details>



The Ticket and Support System in Dolibarr provides a robust framework for managing customer issues, internal requests, and technical support. It centers around the `Ticket` business object, supporting a full lifecycle from creation (via internal forms, public portals, or email) to resolution and closure.

## Ticket Class and Data Model

The core of the system is the `Ticket` class, which inherits from `CommonObject`. It manages the persistence and business logic for support requests.

### Key Class Properties
- **Identification**: Each ticket has a standard reference (`ref`) and a public `track_id` (a unique hash) used for identification in the public portal [htdocs/ticket/class/ticket.class.php:70]().
- **Participants**: Tracks the creator (`fk_user_create`), the assigned staff member (`fk_user_assign`), and the associated third party (`fk_soc`) [htdocs/ticket/class/ticket.class.php:75-100]().
- **Classification**: Categorized by Type (`type_code`), Category (`category_code`), and Severity (`severity_code`), which are driven by system dictionaries [htdocs/ticket/class/ticket.class.php:145-157]().
- **Communication**: Stores the original email context including `origin_email`, `email_msgid`, and `origin_references` to maintain threading [htdocs/ticket/class/ticket.class.php:182-188]().

### Ticket Lifecycle (Statuses)
The lifecycle is managed via constant integer values:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `STATUS_NOT_READ` | 0 | Draft/New ticket, not yet acknowledged. |
| `STATUS_READ` | 1 | Ticket acknowledged by support. |
| `STATUS_ASSIGNED` | 2 | Assigned to a specific user. |
| `STATUS_IN_PROGRESS` | 3 | Work has started. |
| `STATUS_NEED_MORE_INFO` | 5 | Waiting for requester feedback. |
| `STATUS_WAITING` | 7 | On hold. |
| `STATUS_CLOSED` | 8 | Resolved and closed. |
| `STATUS_CANCELED` | 9 | Closed without resolution. |

Sources: [htdocs/ticket/class/ticket.class.php:40-260]()

## Implementation Flow: Creation to Management

The following diagram illustrates the flow from different entry points into the `Ticket` entity and the subsequent management via the backoffice.

### Ticket Entry and Management Flow
```mermaid
graph TD
    subgraph "Entry Points (Natural Language Space)"
        A["Public Web Form"]
        B["Email Inbox (IMAP)"]
        C["Internal User Input"]
    end

    subgraph "Code Entity Space (htdocs/)"
        A -->|POST| D["public/ticket/create_ticket.php"]
        B -->|Collect| E["EmailCollector::collect()"]
        C -->|POST| F["ticket/card.php"]

        D -->|instantiates| G["Ticket class"]
        E -->|triggers action| G
        F -->|instantiates| G

        G -->|persists to| H[("llx_ticket")]
        
        I["FormTicket::showForm()"] -->|renders UI| F
        J["ActionsTicket"] -->|hooks/logic| F
    end
```
Sources: [htdocs/public/ticket/create_ticket.php:198-205](), [htdocs/ticket/card.php:100-135](), [htdocs/emailcollector/class/emailcollector.class.php:60-90]()

## Public Ticket Portal

Dolibarr provides a public-facing interface for customers who do not have a login to the main ERP. This is controlled by the `TICKET_ENABLE_PUBLIC_INTERFACE` constant [htdocs/core/modules/modTicket.class.php:111]().

- **Creation**: Handled by `public/ticket/create_ticket.php`. It includes security features like CAPTCHA [htdocs/public/ticket/create_ticket.php:115-146]() and allows file attachments during submission [htdocs/public/ticket/create_ticket.php:169-182]().
- **Viewing**: Customers use their `email` and the `track_id` hash to view ticket status and message history via `public/ticket/view.php` [htdocs/public/ticket/view.php:108-135]().
- **Listing**: If enabled, customers can view all their active tickets by providing a valid tracking ID and email association [htdocs/public/ticket/list.php:134-160]().

Sources: [htdocs/public/ticket/create_ticket.php:23-40](), [htdocs/public/ticket/view.php:22-40](), [htdocs/public/ticket/list.php:21-40]()

## Email-to-Ticket via EmailCollector

The `EmailCollector` module allows Dolibarr to poll an IMAP mailbox and automatically perform actions based on incoming emails, such as creating or updating tickets.

### Data Flow: Email to Ticket
```mermaid
sequenceDiagram
    participant IMAP as "External Mail Server"
    participant EC as "EmailCollector.class.php"
    participant ECA as "EmailCollectorAction"
    participant T as "Ticket.class.php"

    EC->>IMAP: Fetch Unread Emails
    IMAP-->>EC: Email Data (Subject, Body, Headers)
    EC->>ECA: Execute "collect" operations
    Note over ECA: Matches "loadandcreatethirdparty"
    ECA->>T: create() or newMessage()
    T-->>ECA: Ticket ID / Ref
    ECA->>EC: Success
```
Sources: [htdocs/emailcollector/class/emailcollector.class.php:51-60](), [htdocs/admin/emailcollector_card.php:179-195]()

The collector uses `EmailCollectorFilter` to ignore spam or specific senders [htdocs/admin/emailcollector_card.php:149-163]() and `EmailCollectorAction` to define what happens (e.g., "Create Ticket" or "Record Message") [htdocs/admin/emailcollector_card.php:179-185]().

## Technical UI Components

The Ticket system utilizes specialized form classes to maintain a consistent UI across the backoffice and public portal.

- **FormTicket**: Located in `htdocs/core/class/html.formticket.class.php`, this class generates the HTML for ticket creation and editing. It handles the display of dictionaries (Type, Severity) and links to Third Parties or Contacts [htdocs/core/class/html.formticket.class.php:248-275]().
- **ActionsTicket**: A helper class (`htdocs/ticket/class/actions_ticket.class.php`) used to manage UI-related logic, such as rendering the status badges (`getLibStatut`) and viewing the initial message thread [htdocs/ticket/class/actions_ticket.class.php:147-152](), [htdocs/ticket/class/actions_ticket.class.php:201-220]().

### Key Functions
- `Ticket::create()`: Persists a new ticket and triggers notifications [htdocs/ticket/class/ticket.class.php:1200]().
- `Ticket::newMessage()`: Adds a message to the ticket thread, handling both internal and public communications [htdocs/public/ticket/view.php:194-196]().
- `Ticket::close()`: Transitions the ticket to `STATUS_CLOSED` [htdocs/public/ticket/view.php:182-184]().

Sources: [htdocs/core/class/html.formticket.class.php:47-100](), [htdocs/ticket/class/actions_ticket.class.php:43-60](), [htdocs/ticket/class/ticket.class.php:250-260]()

---

# Page: Point of Sale (TakePos)

# Point of Sale (TakePos)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/compta/cashcontrol/cashcontrol_card.php](htdocs/compta/cashcontrol/cashcontrol_card.php)
- [htdocs/compta/cashcontrol/cashcontrol_list.php](htdocs/compta/cashcontrol/cashcontrol_list.php)
- [htdocs/compta/cashcontrol/class/cashcontrol.class.php](htdocs/compta/cashcontrol/class/cashcontrol.class.php)
- [htdocs/compta/cashcontrol/report.php](htdocs/compta/cashcontrol/report.php)
- [htdocs/core/lib/takepos.lib.php](htdocs/core/lib/takepos.lib.php)
- [htdocs/core/tpl/list_print_total.tpl.php](htdocs/core/tpl/list_print_total.tpl.php)
- [htdocs/install/mysql/migration/22.0.0-23.0.0.sql](htdocs/install/mysql/migration/22.0.0-23.0.0.sql)
- [htdocs/install/mysql/migration/23.0.0-24.0.0.sql](htdocs/install/mysql/migration/23.0.0-24.0.0.sql)
- [htdocs/install/mysql/tables/llx_blockedlog.sql](htdocs/install/mysql/tables/llx_blockedlog.sql)
- [htdocs/install/mysql/tables/llx_facture.key.sql](htdocs/install/mysql/tables/llx_facture.key.sql)
- [htdocs/install/mysql/tables/llx_facture.sql](htdocs/install/mysql/tables/llx_facture.sql)
- [htdocs/install/mysql/tables/llx_facture_fourn.key.sql](htdocs/install/mysql/tables/llx_facture_fourn.key.sql)
- [htdocs/install/mysql/tables/llx_facture_fourn.sql](htdocs/install/mysql/tables/llx_facture_fourn.sql)
- [htdocs/install/mysql/tables/llx_pos_cash_fence.sql](htdocs/install/mysql/tables/llx_pos_cash_fence.sql)
- [htdocs/install/mysql/tables/llx_subscription.key.sql](htdocs/install/mysql/tables/llx_subscription.key.sql)
- [htdocs/install/mysql/tables/llx_subscription.sql](htdocs/install/mysql/tables/llx_subscription.sql)
- [htdocs/langs/en_US/cashdesk.lang](htdocs/langs/en_US/cashdesk.lang)
- [htdocs/takepos/admin/appearance.php](htdocs/takepos/admin/appearance.php)
- [htdocs/takepos/admin/bar.php](htdocs/takepos/admin/bar.php)
- [htdocs/takepos/admin/receipt.php](htdocs/takepos/admin/receipt.php)
- [htdocs/takepos/admin/setup.php](htdocs/takepos/admin/setup.php)
- [htdocs/takepos/admin/terminal.php](htdocs/takepos/admin/terminal.php)
- [htdocs/takepos/ajax/ajax.php](htdocs/takepos/ajax/ajax.php)
- [htdocs/takepos/css/colorbox.css](htdocs/takepos/css/colorbox.css)
- [htdocs/takepos/css/phone.css](htdocs/takepos/css/phone.css)
- [htdocs/takepos/css/pos.css.php](htdocs/takepos/css/pos.css.php)
- [htdocs/takepos/floors.php](htdocs/takepos/floors.php)
- [htdocs/takepos/freezone.php](htdocs/takepos/freezone.php)
- [htdocs/takepos/genimg/index.php](htdocs/takepos/genimg/index.php)
- [htdocs/takepos/genimg/qr.php](htdocs/takepos/genimg/qr.php)
- [htdocs/takepos/index.php](htdocs/takepos/index.php)
- [htdocs/takepos/invoice.php](htdocs/takepos/invoice.php)
- [htdocs/takepos/pay.php](htdocs/takepos/pay.php)
- [htdocs/takepos/phone.php](htdocs/takepos/phone.php)
- [htdocs/takepos/public/auto_order.php](htdocs/takepos/public/auto_order.php)
- [htdocs/takepos/receipt.php](htdocs/takepos/receipt.php)
- [htdocs/takepos/reduction.php](htdocs/takepos/reduction.php)
- [htdocs/takepos/send.php](htdocs/takepos/send.php)
- [htdocs/takepos/smpcb.php](htdocs/takepos/smpcb.php)
- [htdocs/takepos/split.php](htdocs/takepos/split.php)

</details>



The **TakePos** module provides a specialized point-of-sale interface for Dolibarr, designed for retail, bars, and restaurants. It operates as a lightweight front-end that interacts with the core Dolibarr business logic (Invoices, Products, Third Parties) while offering a touch-optimized UI and specific retail features like receipt printing and cash control.

## Overview and Terminal Architecture

TakePos is structured around the concept of **Terminals**. Each physical or logical POS station is assigned a terminal number, which dictates its specific configuration (default warehouse, bank accounts, and customer).

### Key Components
*   **Main Interface**: `htdocs/takepos/index.php` serves as the primary entry point, managing the category and product selection grid [htdocs/takepos/index.php:25-26]().
*   **Invoice Engine**: `htdocs/takepos/invoice.php` handles the backend logic for manipulating the current sale (adding lines, updating quantities, deleting items) [htdocs/takepos/invoice.php:23-26]().
*   **Payment Processing**: `htdocs/takepos/pay.php` manages the payment modal, supporting various methods including cash, card, and integrated Stripe terminals [htdocs/takepos/pay.php:22-25]().
*   **Receipt System**: `htdocs/takepos/receipt.php` generates the HTML/CSS view intended for thermal printers [htdocs/takepos/receipt.php:27-30]().

### Data Flow: Product Selection to Invoice
The following diagram illustrates the interaction between the frontend UI and the backend invoice management.

**TakePos Operation Flow**
```mermaid
sequenceDiagram
    participant UI as "index.php (Frontend)"
    participant AJAX as "ajax/ajax.php"
    participant INV as "invoice.php (Controller)"
    participant DB as "llx_facture (Database)"

    UI->>AJAX: getProducts(category_id)
    AJAX-->>UI: JSON Product List
    Note over UI: User clicks Product
    UI->>INV: action=addline&idproduct=XYZ
    INV->>INV: fetch(PROV-POS-Terminal-Place)
    alt Invoice exists
        INV->>DB: UPDATE llx_facture_det
    else New Sale
        INV->>DB: INSERT llx_facture (Draft)
    end
    INV-->>UI: Updated Invoice HTML Fragment
```
Sources: [htdocs/takepos/index.php:183-195](), [htdocs/takepos/ajax/ajax.php:81-111](), [htdocs/takepos/invoice.php:166-174]()

---

## Terminal and Configuration

TakePos configuration is heavily dependent on global constants prefixed with `TAKEPOS_` or `CASHDESK_`. Terminal-specific settings append the terminal ID to the constant name.

### Core Configuration Entities
| Code Entity | Description | File Source |
| :--- | :--- | :--- |
| `TAKEPOS_NUM_TERMINALS` | Total number of defined POS terminals. | [htdocs/takepos/admin/setup.php:90]() |
| `CASHDESK_ID_THIRDPARTY{n}` | Default customer for terminal {n} (e.g., "Generic Customer"). | [htdocs/takepos/invoice.php:176-183]() |
| `CASHDESK_ID_WAREHOUSE{n}` | Warehouse from which stock is decreased for terminal {n}. | [htdocs/takepos/admin/terminal.php:117-119]() |
| `TAKEPOS_ROOT_CATEGORY_ID` | The root product category displayed in the POS. | [htdocs/takepos/index.php:143-149]() |

**Configuration to Code Mapping**
```mermaid
graph TD
    subgraph "Global Settings"
        G1["TAKEPOS_ROOT_CATEGORY_ID"] -->|Filters| P["Product Selection"]
        G2["TAKEPOS_BARCODE_RULE_TO_INSERT_PRODUCT"] -->|Parses| B["Barcode Scanner"]
    end
    subgraph "Terminal-Specific (n)"
        T1["CASHDESK_ID_BANKACCOUNT_CASH{n}"] -->|Payment| C["Cash Account"]
        T2["CASHDESK_ID_WAREHOUSE{n}"] -->|Stock| W["Warehouse"]
        T3["TAKEPOS_PRINTER_TO_USE{n}"] -->|Output| R["Receipt Printer"]
    end
```
Sources: [htdocs/takepos/admin/setup.php:86-99](), [htdocs/takepos/admin/terminal.php:83-136]()

---

## Payment and Invoice Validation

TakePos uses the standard `Facture` class but manages a persistent "provisional" draft invoice for each "place" (table or active sale).

### Data Entity Space Mapping
*   **Provisional Reference**: Invoices are initially created with a reference like `(PROV-POS{terminal}-{place})` [htdocs/takepos/invoice.php:170]().
*   **Payment Codes**: Maps POS shorthand (`cash`, `card`) to Dolibarr core dictionary `c_paiement` codes (`LIQ`, `CB`) [htdocs/takepos/invoice.php:140-164]().
*   **Validation**: Upon successful payment in `pay.php`, the invoice is validated using `$invoice->validate()`, transitioning from draft to a final invoice number.

### Stripe Integration
TakePos supports Stripe Terminal for physical card readers. It utilizes the Stripe SDK to fetch connection tokens and process payments directly from the POS interface [htdocs/takepos/pay.php:126-156]().

Sources: [htdocs/takepos/invoice.php:140-174](), [htdocs/takepos/pay.php:95-161]()

---

## Cash Control (Cash Fence)

The Cash Control system (`compta/cashcontrol/`) provides the "Z-Report" functionality, allowing users to open and close the cash register and verify theoretical vs. real amounts.

### Implementation Details
*   **Class**: `CashControl` handles the lifecycle of a cash session [htdocs/compta/cashcontrol/class/cashcontrol.class.php]().
*   **Reporting**: `report.php` aggregates all payments processed through a specific terminal within the session's time range [htdocs/compta/cashcontrol/report.php:134-150]().
*   **Integrity**: In French "LNE" mode, the system uses the `blockedlog` table to ensure non-alterable records of every receipt printed and payment made [htdocs/compta/cashcontrol/report.php:126-131]().

**Cash Control Data Flow**
```mermaid
graph LR
    A["Facture (Validated)"] -->|Linked| B["Paiement"]
    B -->|Aggregated by| C["CashControl::fetch()"]
    C -->|Generates| D["Z-Report (report.php)"]
    D -->|Verified by| E["llx_blockedlog (Signature)"]
```
Sources: [htdocs/compta/cashcontrol/cashcontrol_card.php:93-103](), [htdocs/compta/cashcontrol/report.php:134-150]()

---

## Printing and Bar/Restaurant Features

### Receipt Printing
TakePos supports multiple printing methods defined in terminal setup:
1.  **Browser**: Uses standard `window.print()` [htdocs/langs/en_US/cashdesk.lang:97]().
2.  **ReceiptPrinter Module**: Uses the Dolibarr core `ReceiptPrinter` class for direct ESC/POS printing to network/local printers [htdocs/langs/en_US/cashdesk.lang:100]().

### Bar/Restaurant Mode
When `TAKEPOS_BAR_RESTAURANT` is enabled, the POS introduces:
*   **Floors and Tables**: Managed via `htdocs/takepos/floors.php` and `htdocs/takepos/admin/bar.php`.
*   **Place ID**: The `$place` variable (passed in most TakePos URLs) represents the table ID, allowing multiple concurrent open invoices [htdocs/takepos/invoice.php:70-71]().
*   **Order Printing**: Ability to send "orders" (draft lines) to kitchen printers without processing payment [htdocs/langs/en_US/cashdesk.lang:46]().

Sources: [htdocs/takepos/receipt.php:146-153](), [htdocs/takepos/admin/terminal.php:123-134](), [htdocs/langs/en_US/cashdesk.lang:117-127]()

---

# Page: Manufacturing (BOM and MRP)

# Manufacturing (BOM and MRP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/bom/ajax/ajax.php](htdocs/bom/ajax/ajax.php)
- [htdocs/bom/bom_card.php](htdocs/bom/bom_card.php)
- [htdocs/bom/bom_list.php](htdocs/bom/bom_list.php)
- [htdocs/bom/class/bom.class.php](htdocs/bom/class/bom.class.php)
- [htdocs/bom/tpl/objectline_create.tpl.php](htdocs/bom/tpl/objectline_create.tpl.php)
- [htdocs/bom/tpl/objectline_edit.tpl.php](htdocs/bom/tpl/objectline_edit.tpl.php)
- [htdocs/bom/tpl/objectline_title.tpl.php](htdocs/bom/tpl/objectline_title.tpl.php)
- [htdocs/bom/tpl/objectline_view.tpl.php](htdocs/bom/tpl/objectline_view.tpl.php)
- [htdocs/core/actions_addupdatedelete.inc.php](htdocs/core/actions_addupdatedelete.inc.php)
- [htdocs/core/class/cgenericdic.class.php](htdocs/core/class/cgenericdic.class.php)
- [htdocs/core/class/cproductnature.class.php](htdocs/core/class/cproductnature.class.php)
- [htdocs/core/class/ctyperesource.class.php](htdocs/core/class/ctyperesource.class.php)
- [htdocs/core/class/cunits.class.php](htdocs/core/class/cunits.class.php)
- [htdocs/core/lib/modulebuilder.lib.php](htdocs/core/lib/modulebuilder.lib.php)
- [htdocs/core/tpl/originproductline.tpl.php](htdocs/core/tpl/originproductline.tpl.php)
- [htdocs/langs/en_US/modulebuilder.lang](htdocs/langs/en_US/modulebuilder.lang)
- [htdocs/langs/en_US/mrp.lang](htdocs/langs/en_US/mrp.lang)
- [htdocs/langs/fr_FR/mrp.lang](htdocs/langs/fr_FR/mrp.lang)
- [htdocs/modulebuilder/index.php](htdocs/modulebuilder/index.php)
- [htdocs/modulebuilder/template/class/myobject.class.php](htdocs/modulebuilder/template/class/myobject.class.php)
- [htdocs/modulebuilder/template/core/modules/modMyModule.class.php](htdocs/modulebuilder/template/core/modules/modMyModule.class.php)
- [htdocs/modulebuilder/template/mymoduleindex.php](htdocs/modulebuilder/template/mymoduleindex.php)
- [htdocs/modulebuilder/template/myobject_agenda.php](htdocs/modulebuilder/template/myobject_agenda.php)
- [htdocs/modulebuilder/template/myobject_card.php](htdocs/modulebuilder/template/myobject_card.php)
- [htdocs/modulebuilder/template/myobject_contact.php](htdocs/modulebuilder/template/myobject_contact.php)
- [htdocs/modulebuilder/template/myobject_document.php](htdocs/modulebuilder/template/myobject_document.php)
- [htdocs/modulebuilder/template/myobject_list.php](htdocs/modulebuilder/template/myobject_list.php)
- [htdocs/modulebuilder/template/myobject_note.php](htdocs/modulebuilder/template/myobject_note.php)
- [htdocs/mrp/ajax/interface.php](htdocs/mrp/ajax/interface.php)
- [htdocs/mrp/class/mo.class.php](htdocs/mrp/class/mo.class.php)
- [htdocs/mrp/class/moline.class.php](htdocs/mrp/class/moline.class.php)
- [htdocs/mrp/js/lib_dispatch.js.php](htdocs/mrp/js/lib_dispatch.js.php)
- [htdocs/mrp/lib/mrp_mo.lib.php](htdocs/mrp/lib/mrp_mo.lib.php)
- [htdocs/mrp/mo_agenda.php](htdocs/mrp/mo_agenda.php)
- [htdocs/mrp/mo_card.php](htdocs/mrp/mo_card.php)
- [htdocs/mrp/mo_document.php](htdocs/mrp/mo_document.php)
- [htdocs/mrp/mo_list.php](htdocs/mrp/mo_list.php)
- [htdocs/mrp/mo_movements.php](htdocs/mrp/mo_movements.php)
- [htdocs/mrp/mo_note.php](htdocs/mrp/mo_note.php)
- [htdocs/mrp/mo_production.php](htdocs/mrp/mo_production.php)
- [htdocs/mrp/tpl/originproductline.tpl.php](htdocs/mrp/tpl/originproductline.tpl.php)
- [htdocs/product/inventory/list.php](htdocs/product/inventory/list.php)

</details>



The Manufacturing module in Dolibarr provides the infrastructure for managing production lifecycles through Bills of Materials (BOM) and Manufacturing Orders (MO). It handles the transformation of raw materials into finished goods, tracking stock consumption, production costs, and workstation utilization.

## 1. Bill of Materials (BOM)

The Bill of Materials defines the recipe for a product. It specifies the components (raw materials or semi-finished goods) required and the operations (workstations) involved in the manufacturing process.

### 1.1 Implementation Details
The core logic is encapsulated in the `BOM` class [htdocs/bom/class/bom.class.php:41](). It extends `CommonObject` and manages a collection of `BOMline` objects.

*   **BOM Type:** Supports different manufacturing strategies, such as standard manufacturing or disassembly [htdocs/bom/class/bom.class.php:115]().
*   **Cost Calculation:** The `calculateCosts()` function iterates through BOM lines to aggregate total material and service costs [htdocs/bom/bom_card.php:88-91]().
*   **Workstation Integration:** If the Workstation module is enabled, BOMs can link lines to specific workstations to track labor or machine time [htdocs/bom/class/bom.class.php:33-35]().

### 1.2 Data Flow: BOM Definition
The following diagram illustrates the relationship between the BOM entity and its components.

Title: BOM Entity Space
```mermaid
graph TD
    subgraph "Code Entity Space"
        BOM_CLASS["BOM Class (htdocs/bom/class/bom.class.php)"]
        BOMLINE_CLASS["BOMline Class (htdocs/bom/class/bomline.class.php)"]
        PRODUCT_CLASS["Product Class (htdocs/product/class/product.class.php)"]
        WORKSTATION_CLASS["Workstation Class (htdocs/workstation/class/workstation.class.php)"]
        TABLE_BOM["llx_bom_bom"]
        TABLE_BOMLINE["llx_bom_bomline"]
    end

    BOM_CLASS -- "manages" --> BOMLINE_CLASS
    BOM_CLASS -- "defines" --> PRODUCT_CLASS
    BOMLINE_CLASS -- "references" --> PRODUCT_CLASS
    BOMLINE_CLASS -- "assigned to" --> WORKSTATION_CLASS
    BOM_CLASS -- "persists to" --> TABLE_BOM
    BOMLINE_CLASS -- "persists to" --> TABLE_BOMLINE
```
Sources: [htdocs/bom/class/bom.class.php:41-72](), [htdocs/bom/class/bomline.class.php:1-30]()

## 2. Manufacturing Orders (MO)

Manufacturing Orders represent the execution phase of production. An MO is typically created from a BOM to produce a specific quantity of a product.

### 2.1 Production Lifecycle
The `Mo` class [htdocs/mrp/class/mo.class.php:34]() manages the lifecycle states:
1.  **Draft (`STATUS_DRAFT = 0`):** Initial creation, editable [htdocs/mrp/class/mo.class.php:52]().
2.  **Validated (`STATUS_VALIDATED = 1`):** Production is planned [htdocs/mrp/class/mo.class.php:53]().
3.  **In Progress (`STATUS_INPROGRESS = 2`):** Raw materials are being consumed [htdocs/mrp/class/mo.class.php:54]().
4.  **Produced (`STATUS_PRODUCED = 3`):** Finished goods are received into stock [htdocs/mrp/class/mo.class.php:55]().
5.  **Canceled (`STATUS_CANCELED = 9`):** Order aborted [htdocs/mrp/class/mo.class.php:56]().

### 2.2 Stock Consumption and Production
The production process is handled in `htdocs/mrp/mo_production.php`. This page facilitates:
*   **Consumption:** Decrementing stock for "To Consume" lines (`mrp_moline`).
*   **Production:** Incrementing stock for the "To Produce" product.
*   **Batch/Lot Tracking:** Integration with `ProductLot` for traceability during consumption/production [htdocs/mrp/mo_production.php:42]().

Title: MO Production Flow
```mermaid
sequenceDiagram
    participant User
    participant MO_Page as mo_production.php
    participant MO_Class as Mo (mrp/class/mo.class.php)
    participant Stock as MouvementStock

    User->>MO_Page: Submit Production
    MO_Page->>MO_Class: fetch($id)
    MO_Page->>MO_Class: validate()
    loop For each Line
        MO_Page->>Stock: _create($user, $product_id, $warehouse_id, $qty, ...)
        Note over Stock: Updates llx_stock_mouvement
    end
    MO_Class->>MO_Class: setStatut(STATUS_PRODUCED)
```
Sources: [htdocs/mrp/mo_production.php:144-164](), [htdocs/mrp/class/mo.class.php:34-57]()

## 3. Workstation Integration

Workstations represent physical locations or machines where manufacturing steps occur.
*   **Capacity Planning:** Workstations define available hours and resources.
*   **Costing:** BOM lines assigned to workstations include a "labor cost" based on the workstation's hourly rate [htdocs/bom/class/bom.class.php:182-183]().
*   **MO Execution:** When production is recorded, the time spent on a workstation can be logged to calculate the actual cost of manufacturing.

Sources: [htdocs/bom/class/bom.class.php:33-35](), [htdocs/mrp/mo_production.php:44]()

## 4. Technical Implementation Summary

### Key Classes and Files
| Class | File | Responsibility |
| :--- | :--- | :--- |
| `BOM` | [htdocs/bom/class/bom.class.php]() | CRUD for Bill of Materials and cost aggregation. |
| `BOMLine` | [htdocs/bom/class/bomline.class.php]() | Individual components/services within a BOM. |
| `Mo` | [htdocs/mrp/class/mo.class.php]() | CRUD and state management for Manufacturing Orders. |
| `MoLine` | [htdocs/mrp/class/moline.class.php]() | Tracking required vs. actual consumption in an MO. |

### Dispatch Operations
Dispatching involves the movement of stock from a warehouse to the virtual "production" area and back. This is managed via `MouvementStock` calls within the MO action handlers [htdocs/mrp/mo_production.php:43](). The system supports partial production, where only a subset of the total MO quantity is produced in a single transaction.

Sources: [htdocs/mrp/mo_production.php:25-45](), [htdocs/mrp/class/mo.class.php:88-100]()

---

# Page: HR and Expense Management

# HR and Expense Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/core/lib/ftp.lib.php](htdocs/core/lib/ftp.lib.php)
- [htdocs/core/lib/holiday.lib.php](htdocs/core/lib/holiday.lib.php)
- [htdocs/core/lib/salaries.lib.php](htdocs/core/lib/salaries.lib.php)
- [htdocs/core/modules/modExpenseReport.class.php](htdocs/core/modules/modExpenseReport.class.php)
- [htdocs/core/modules/modHRM.class.php](htdocs/core/modules/modHRM.class.php)
- [htdocs/core/modules/modHoliday.class.php](htdocs/core/modules/modHoliday.class.php)
- [htdocs/core/modules/modSalaries.class.php](htdocs/core/modules/modSalaries.class.php)
- [htdocs/expensereport/card.php](htdocs/expensereport/card.php)
- [htdocs/expensereport/class/expensereport.class.php](htdocs/expensereport/class/expensereport.class.php)
- [htdocs/expensereport/list.php](htdocs/expensereport/list.php)
- [htdocs/ftp/admin/ftpclient.php](htdocs/ftp/admin/ftpclient.php)
- [htdocs/ftp/index.php](htdocs/ftp/index.php)
- [htdocs/holiday/card.php](htdocs/holiday/card.php)
- [htdocs/holiday/card_group.php](htdocs/holiday/card_group.php)
- [htdocs/holiday/class/holiday.class.php](htdocs/holiday/class/holiday.class.php)
- [htdocs/holiday/define_holiday.php](htdocs/holiday/define_holiday.php)
- [htdocs/holiday/document.php](htdocs/holiday/document.php)
- [htdocs/holiday/info.php](htdocs/holiday/info.php)
- [htdocs/holiday/list.php](htdocs/holiday/list.php)
- [htdocs/holiday/month_report.php](htdocs/holiday/month_report.php)
- [htdocs/holiday/view_log.php](htdocs/holiday/view_log.php)
- [htdocs/hrm/class/evaluation.class.php](htdocs/hrm/class/evaluation.class.php)
- [htdocs/hrm/class/evaluationdet.class.php](htdocs/hrm/class/evaluationdet.class.php)
- [htdocs/hrm/class/job.class.php](htdocs/hrm/class/job.class.php)
- [htdocs/hrm/class/position.class.php](htdocs/hrm/class/position.class.php)
- [htdocs/hrm/class/skill.class.php](htdocs/hrm/class/skill.class.php)
- [htdocs/hrm/class/skilldet.class.php](htdocs/hrm/class/skilldet.class.php)
- [htdocs/hrm/class/skillrank.class.php](htdocs/hrm/class/skillrank.class.php)
- [htdocs/hrm/compare.php](htdocs/hrm/compare.php)
- [htdocs/hrm/core/tpl/objectline_title.tpl.php](htdocs/hrm/core/tpl/objectline_title.tpl.php)
- [htdocs/hrm/core/tpl/objectline_view.tpl.php](htdocs/hrm/core/tpl/objectline_view.tpl.php)
- [htdocs/hrm/core/tpl/skilldet.fiche.tpl.php](htdocs/hrm/core/tpl/skilldet.fiche.tpl.php)
- [htdocs/hrm/evaluation_card.php](htdocs/hrm/evaluation_card.php)
- [htdocs/hrm/evaluation_list.php](htdocs/hrm/evaluation_list.php)
- [htdocs/hrm/job_card.php](htdocs/hrm/job_card.php)
- [htdocs/hrm/job_list.php](htdocs/hrm/job_list.php)
- [htdocs/hrm/lib/hrm_evaluation.lib.php](htdocs/hrm/lib/hrm_evaluation.lib.php)
- [htdocs/hrm/lib/hrm_job.lib.php](htdocs/hrm/lib/hrm_job.lib.php)
- [htdocs/hrm/lib/hrm_position.lib.php](htdocs/hrm/lib/hrm_position.lib.php)
- [htdocs/hrm/lib/hrm_skill.lib.php](htdocs/hrm/lib/hrm_skill.lib.php)
- [htdocs/hrm/lib/hrm_skillrank.lib.php](htdocs/hrm/lib/hrm_skillrank.lib.php)
- [htdocs/hrm/position.php](htdocs/hrm/position.php)
- [htdocs/hrm/position_list.php](htdocs/hrm/position_list.php)
- [htdocs/hrm/skill_card.php](htdocs/hrm/skill_card.php)
- [htdocs/hrm/skill_list.php](htdocs/hrm/skill_list.php)
- [htdocs/hrm/skill_tab.php](htdocs/hrm/skill_tab.php)
- [htdocs/langs/en_US/holiday.lang](htdocs/langs/en_US/holiday.lang)
- [htdocs/langs/en_US/hrm.lang](htdocs/langs/en_US/hrm.lang)
- [htdocs/langs/en_US/salaries.lang](htdocs/langs/en_US/salaries.lang)
- [htdocs/langs/en_US/trips.lang](htdocs/langs/en_US/trips.lang)
- [htdocs/langs/fr_FR/holiday.lang](htdocs/langs/fr_FR/holiday.lang)
- [htdocs/langs/fr_FR/hrm.lang](htdocs/langs/fr_FR/hrm.lang)
- [htdocs/langs/fr_FR/salaries.lang](htdocs/langs/fr_FR/salaries.lang)
- [htdocs/salaries/admin/salaries.php](htdocs/salaries/admin/salaries.php)
- [htdocs/salaries/card.php](htdocs/salaries/card.php)
- [htdocs/salaries/class/paymentsalary.class.php](htdocs/salaries/class/paymentsalary.class.php)
- [htdocs/salaries/class/salariesstats.class.php](htdocs/salaries/class/salariesstats.class.php)
- [htdocs/salaries/class/salary.class.php](htdocs/salaries/class/salary.class.php)
- [htdocs/salaries/document.php](htdocs/salaries/document.php)
- [htdocs/salaries/info.php](htdocs/salaries/info.php)
- [htdocs/salaries/list.php](htdocs/salaries/list.php)
- [htdocs/salaries/payment_salary/card.php](htdocs/salaries/payment_salary/card.php)
- [htdocs/salaries/payments.php](htdocs/salaries/payments.php)
- [htdocs/salaries/virement_request.php](htdocs/salaries/virement_request.php)

</details>



The HR and Expense Management subsystem in Dolibarr provides a comprehensive suite for managing employee-related financial and administrative workflows. This includes tracking business expenses, managing leave requests (holidays), processing salary payments, and a dedicated Human Resource Management (HRM) module for skills, jobs, and evaluations.

## Expense Report Management

The Expense Report module allows employees to submit claims for professional expenses. It supports various types of fees, including fixed costs and mileage (IK - Indemnités Kilométriques) reimbursement.

### Implementation and Data Flow
The core logic resides in the `ExpenseReport` class [htdocs/expensereport/class/expensereport.class.php:40](). It extends `CommonObject` and manages a collection of `ExpenseReportLine` objects [htdocs/expensereport/class/expensereport.class.php:60]().

*   **Lifecycle Statuses**:
    *   `STATUS_DRAFT` (0): Initial state [htdocs/expensereport/class/expensereport.class.php:273]().
    *   `STATUS_VALIDATED` (2): Submitted for approval [htdocs/expensereport/class/expensereport.class.php:278]().
    *   `STATUS_APPROVED` (5): Approved by a supervisor [htdocs/expensereport/class/expensereport.class.php:288]().
    *   `STATUS_CLOSED` (6): Paid [htdocs/expensereport/class/expensereport.class.php:293]().
    *   `STATUS_REFUSED` (99): Denied [htdocs/expensereport/class/expensereport.class.php:298]().

### Mileage (IK) Reimbursement
The system calculates mileage reimbursements based on vehicle power and distance using the `ExpenseReportIk` class [htdocs/expensereport/class/expensereport_ik.class.php]().

### Technical Mapping: Expense Reports
The following diagram bridges the functional UI actions to the underlying PHP classes and database interactions.

**Diagram: Expense Report Entity Mapping**
```mermaid
graph TD
    subgraph "UI Layer (card.php)"
        A["Expense Report Card"] -- "action=add" --> B["ExpenseReport::create()"]
        A -- "action=approve" --> C["ExpenseReport::approve()"]
    end

    subgraph "Logic Layer (expensereport.class.php)"
        B --> D["ExpenseReport Object"]
        D --> E["ExpenseReportLine Objects"]
        D --> F["ExpenseReportIk (Mileage)"]
    end

    subgraph "Database Layer (llx_ tables)"
        D -- "INSERT/UPDATE" --> G["llx_expensereport"]
        E -- "INSERT/UPDATE" --> H["llx_expensereport_det"]
        F -- "IK Rules" --> I["llx_c_expensereport_ik"]
    end
```
**Sources:** [htdocs/expensereport/card.php:117](), [htdocs/expensereport/class/expensereport.class.php:40-60](), [htdocs/expensereport/class/expensereport.class.php:273-298]().

---

## Holiday and Leave Management

The `Holiday` module manages the lifecycle of leave requests and tracks user balances.

### Key Classes and Functions
*   **Holiday Class**: Located in `htdocs/holiday/class/holiday.class.php` [htdocs/holiday/class/holiday.class.php:36](). It handles the CRUD operations for leave requests.
*   **Balance Management**: The `updateSoldeCP()` method [htdocs/holiday/define_holiday.php:191]() is used to adjust the remaining leave days for a specific user and leave type.
*   **Logging**: Every change to a user's balance is recorded via `addLogCP()` [htdocs/holiday/define_holiday.php:182](), ensuring auditability in `llx_holiday_logs`.

### Leave Statuses
The module uses constants to define the workflow:
*   `STATUS_DRAFT` (1) [htdocs/holiday/class/holiday.class.php:186]()
*   `STATUS_VALIDATED` (2) [htdocs/holiday/class/holiday.class.php:190]()
*   `STATUS_APPROVED` (3) [htdocs/holiday/class/holiday.class.php:194]()
*   `STATUS_CANCELED` (4) [htdocs/holiday/class/holiday.class.php:198]()
*   `STATUS_REFUSED` (5) [htdocs/holiday/class/holiday.class.php:202]()

### Workflow Diagram: Leave Request
This diagram illustrates the transition between code states and the actors involved.

**Diagram: Leave Lifecycle Workflow**
```mermaid
stateDiagram-v2
    [*] --> STATUS_DRAFT: "User creates request (card.php)"
    STATUS_DRAFT --> STATUS_VALIDATED: "User sends for validation (Holiday::validate())"
    STATUS_VALIDATED --> STATUS_APPROVED: "Supervisor approves (Holiday::approve())"
    STATUS_VALIDATED --> STATUS_REFUSED: "Supervisor denies (Holiday::refuse())"
    STATUS_APPROVED --> STATUS_CANCELED: "User/Admin cancels (Holiday::cancel())"
    
    STATUS_APPROVED --> BalanceUpdate: "Triggers updateSoldeCP()"
```
**Sources:** [htdocs/holiday/class/holiday.class.php:186-202](), [htdocs/holiday/card.php:181](), [htdocs/holiday/define_holiday.php:191]().

---

## Salary Management

Salary management tracks payments made to employees. It is integrated with the accounting and bank modules.

### Implementation Details
*   **Salary Class**: `htdocs/salaries/class/salary.class.php` [htdocs/salaries/class/salary.class.php:36](). Represents the salary record (e.g., a monthly slip).
*   **PaymentSalary Class**: `htdocs/salaries/class/paymentsalary.class.php` [htdocs/salaries/class/paymentsalary.class.php:36](). Manages the actual financial transaction linked to a bank account.

### Key Fields
The `Salary` object uses the `$fields` metadata array to define its structure [htdocs/salaries/class/salary.class.php:179]():
*   `fk_user`: Link to the employee [htdocs/salaries/class/salary.class.php:187]().
*   `amount`: The monetary value of the salary [htdocs/salaries/class/salary.class.php:190]().
*   `datesp` / `dateep`: Start and end period of the salary [htdocs/salaries/class/salary.class.php:194-195]().

**Sources:** [htdocs/salaries/class/salary.class.php:36](), [htdocs/salaries/class/paymentsalary.class.php:36](), [htdocs/salaries/class/salary.class.php:179-200]().

---

## HRM Module (Skills, Jobs, Evaluations)

The HRM (Human Resource Management) module extends basic user management to include professional development tracking.

### Core Entities
| Entity | Class | Purpose |
| :--- | :--- | :--- |
| **Skill** | `Skill` | Defines a competency (e.g., "PHP Development") [htdocs/hrm/class/skill.class.php](). |
| **Job** | `Job` | Defines a position or role within the organization [htdocs/hrm/class/job.class.php](). |
| **Evaluation** | `Evaluation` | Tracks employee performance reviews [htdocs/hrm/class/evaluation.class.php](). |
| **Position** | `Position` | Links users to specific jobs over time [htdocs/hrm/class/position.class.php](). |

### Data Schema Association
The following diagram shows how the HRM entities are linked to the core `User` system.

**Diagram: HRM Code Entity Relationships**
```mermaid
erDiagram
    USER ||--o{ POSITION : "occupies"
    JOB ||--o{ POSITION : "defines"
    USER ||--o{ EVALUATION : "reviewed_in"
    EVALUATION ||--|{ EVALUATION_DET : "contains"
    SKILL ||--|{ SKILL_RANK : "has_levels"
    EVALUATION_DET }|--|| SKILL : "rates"

    USER {
        int rowid
        string lastname
    }
    JOB {
        int rowid
        string label
    }
    SKILL {
        int rowid
        string label
    }
```
**Sources:** [htdocs/hrm/class/skill.class.php](), [htdocs/hrm/class/job.class.php](), [htdocs/hrm/class/evaluation.class.php](), [htdocs/hrm/class/position.class.php]().

---

## Summary of Key Files

| Path | Description |
| :--- | :--- |
| `htdocs/expensereport/class/expensereport.class.php` | Main business logic for Expense Reports [htdocs/expensereport/class/expensereport.class.php:1](). |
| `htdocs/holiday/class/holiday.class.php` | Logic for Leave/Holiday management [htdocs/holiday/class/holiday.class.php:1](). |
| `htdocs/salaries/class/salary.class.php` | Logic for Salary records [htdocs/salaries/class/salary.class.php:1](). |
| `htdocs/core/lib/holiday.lib.php` | Helper functions for holiday calculations and UI heads [htdocs/holiday/card.php:51](). |
| `htdocs/core/lib/expensereport.lib.php` | Helper functions for expense report processing [htdocs/expensereport/card.php:51](). |

**Sources:** [htdocs/expensereport/class/expensereport.class.php:1](), [htdocs/holiday/class/holiday.class.php:1](), [htdocs/salaries/class/salary.class.php:1]().

---

# Page: API and Integrations

# API and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/class/api_members.class.php](htdocs/adherents/class/api_members.class.php)
- [htdocs/adherents/class/api_memberstypes.class.php](htdocs/adherents/class/api_memberstypes.class.php)
- [htdocs/adherents/class/api_subscriptions.class.php](htdocs/adherents/class/api_subscriptions.class.php)
- [htdocs/admin/dav.php](htdocs/admin/dav.php)
- [htdocs/admin/system/modules.php](htdocs/admin/system/modules.php)
- [htdocs/admin/triggers.php](htdocs/admin/triggers.php)
- [htdocs/api/admin/index.php](htdocs/api/admin/index.php)
- [htdocs/api/class/api.class.php](htdocs/api/class/api.class.php)
- [htdocs/api/class/api_access.class.php](htdocs/api/class/api_access.class.php)
- [htdocs/api/class/api_login.class.php](htdocs/api/class/api_login.class.php)
- [htdocs/api/class/api_status.class.php](htdocs/api/class/api_status.class.php)
- [htdocs/api/index.php](htdocs/api/index.php)
- [htdocs/bom/class/api_boms.class.php](htdocs/bom/class/api_boms.class.php)
- [htdocs/categories/class/api_categories.class.php](htdocs/categories/class/api_categories.class.php)
- [htdocs/comm/action/class/api_agendaevents.class.php](htdocs/comm/action/class/api_agendaevents.class.php)
- [htdocs/comm/propal/class/api_proposals.class.php](htdocs/comm/propal/class/api_proposals.class.php)
- [htdocs/commande/class/api_orders.class.php](htdocs/commande/class/api_orders.class.php)
- [htdocs/compta/bank/class/api_bankaccounts.class.php](htdocs/compta/bank/class/api_bankaccounts.class.php)
- [htdocs/compta/facture/class/api_invoices.class.php](htdocs/compta/facture/class/api_invoices.class.php)
- [htdocs/contrat/class/api_contracts.class.php](htdocs/contrat/class/api_contracts.class.php)
- [htdocs/core/class/interfaces.class.php](htdocs/core/class/interfaces.class.php)
- [htdocs/core/lib/functions2.lib.php](htdocs/core/lib/functions2.lib.php)
- [htdocs/core/lib/ws.lib.php](htdocs/core/lib/ws.lib.php)
- [htdocs/core/modules/modDav.class.php](htdocs/core/modules/modDav.class.php)
- [htdocs/core/tpl/onlinepaymentlinks.tpl.php](htdocs/core/tpl/onlinepaymentlinks.tpl.php)
- [htdocs/dav/dav.class.php](htdocs/dav/dav.class.php)
- [htdocs/dav/dav.lib.php](htdocs/dav/dav.lib.php)
- [htdocs/dav/fileserver.php](htdocs/dav/fileserver.php)
- [htdocs/debugbar/class/autoloader.php](htdocs/debugbar/class/autoloader.php)
- [htdocs/don/class/api_donations.class.php](htdocs/don/class/api_donations.class.php)
- [htdocs/expedition/class/api_shipments.class.php](htdocs/expedition/class/api_shipments.class.php)
- [htdocs/expensereport/class/api_expensereports.class.php](htdocs/expensereport/class/api_expensereports.class.php)
- [htdocs/fichinter/class/api_interventions.class.php](htdocs/fichinter/class/api_interventions.class.php)
- [htdocs/fourn/class/api_supplier_invoices.class.php](htdocs/fourn/class/api_supplier_invoices.class.php)
- [htdocs/fourn/class/api_supplier_orders.class.php](htdocs/fourn/class/api_supplier_orders.class.php)
- [htdocs/holiday/class/api_holidays.class.php](htdocs/holiday/class/api_holidays.class.php)
- [htdocs/modulebuilder/template/class/api_mymodule.class.php](htdocs/modulebuilder/template/class/api_mymodule.class.php)
- [htdocs/mrp/class/api_mos.class.php](htdocs/mrp/class/api_mos.class.php)
- [htdocs/multicurrency/class/api_multicurrencies.class.php](htdocs/multicurrency/class/api_multicurrencies.class.php)
- [htdocs/partnership/class/api_partnerships.class.php](htdocs/partnership/class/api_partnerships.class.php)
- [htdocs/product/admin/price_rules.php](htdocs/product/admin/price_rules.php)
- [htdocs/product/class/api_products.class.php](htdocs/product/class/api_products.class.php)
- [htdocs/projet/class/api_projects.class.php](htdocs/projet/class/api_projects.class.php)
- [htdocs/projet/class/api_tasks.class.php](htdocs/projet/class/api_tasks.class.php)
- [htdocs/reception/class/api_receptions.class.php](htdocs/reception/class/api_receptions.class.php)
- [htdocs/societe/class/api_contacts.class.php](htdocs/societe/class/api_contacts.class.php)
- [htdocs/societe/class/api_thirdparties.class.php](htdocs/societe/class/api_thirdparties.class.php)
- [htdocs/supplier_proposal/class/api_supplier_proposals.class.php](htdocs/supplier_proposal/class/api_supplier_proposals.class.php)
- [htdocs/ticket/class/api_tickets.class.php](htdocs/ticket/class/api_tickets.class.php)
- [htdocs/user/class/api_users.class.php](htdocs/user/class/api_users.class.php)
- [htdocs/webservices/admin/index.php](htdocs/webservices/admin/index.php)

</details>



Dolibarr provides a comprehensive suite of external-facing interfaces to facilitate integration with third-party ecosystems, mobile applications, and automated workflows. The primary modern interface is the **REST API**, supplemented by specialized **Payment Gateways**, and legacy or protocol-specific services like **SOAP** and **WebDAV**.

### Architecture Overview

The integration layer acts as a wrapper around the [CommonObject Architecture](#3.1). Most API endpoints instantiate a core class (e.g., `Societe`, `Facture`, `Product`) and map HTTP methods to the corresponding CRUD operations in the business logic layer.

#### Integration Landscape
```mermaid
graph TD
    subgraph "External Clients"
        A["Mobile/Web Apps"]
        B["Zapier/n8n"]
        C["Payment Providers"]
    end

    subgraph "Dolibarr Integration Layer"
        D["htdocs/api/index.php (REST)"]
        E["htdocs/webservices/ (SOAP)"]
        F["htdocs/dav/ (WebDAV)"]
        G["htdocs/core/lib/payments.lib.php"]
    end

    subgraph "Core Business Logic"
        H["CommonObject"]
        I["DoliDB"]
    end

    A --> D
    B --> D
    C --> G
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
```
Sources: [htdocs/api/index.php:27-28](), [htdocs/api/class/api.class.php:32-42](), [htdocs/core/lib/functions2.lib.php:84-90]()

---

### REST API

The REST API is the recommended interface for all new integrations. It is built on the **Restler** framework and provides a Swagger-based explorer for interactive documentation.

*   **Entry Point**: All requests are routed through `htdocs/api/index.php`, which initializes the `Restler` engine and loads resource-specific classes [htdocs/api/index.php:1-130]().
*   **Base Class**: Every API resource inherits from `DolibarrApi`, providing standard methods for data cleaning (`_cleanObjectDatas`) and property filtering (`_filterObjectProperties`) [htdocs/api/class/api.class.php:32-156]().
*   **Authentication**: Managed via `DolibarrApiAccess`, requiring a `DOLAPIKEY` provided in the HTTP header [htdocs/api/index.php:58-60]().

| Resource | API Class | Core Class |
| :--- | :--- | :--- |
| Third Parties | `Thirdparties` [htdocs/societe/class/api_thirdparties.class.php:37]() | `Societe` |
| Invoices | `Invoices` [htdocs/compta/facture/class/api_invoices.class.php:36]() | `Facture` |
| Products | `Products` [htdocs/product/class/api_products.class.php:41]() | `Product` |
| Orders | `Orders` [htdocs/commande/class/api_orders.class.php:33]() | `Commande` |

For details, see [REST API](#11.1).

---

### Payment Gateways

Dolibarr integrates with global payment providers to allow customers to pay invoices or orders online.

*   **Core Logic**: The system uses `htdocs/core/lib/payments.lib.php` to generate secure payment URLs [htdocs/compta/facture/class/api_invoices.class.php:187-188]().
*   **Workflow**: When a payment is initiated, the system redirects to `newpayment.php`, which handles the handoff to providers like **Stripe**, **PayPal**, or **Paybox**.
*   **Online Signature**: Integration with signature providers allows for the legal validation of proposals and contracts before payment.

For details, see [Payment Gateways](#11.2).

---

### Web Portal and External Access

Beyond standard APIs, Dolibarr provides specialized access methods for different protocols and automation needs.

*   **WebPortal Module**: A self-service interface for customers and suppliers to view their own documents (invoices, orders) without full ERP access.
*   **WebDAV**: Implemented via `htdocs/core/modules/modDav.class.php`, allowing users to mount the Dolibarr document repository as a network drive [htdocs/admin/dav.php:1-20]().
*   **SOAP Web Services**: Legacy XML-based services located in `htdocs/webservices/`, maintained for backward compatibility.
*   **Webhooks**: A trigger-based system that can send outgoing HTTP POST requests to external services (like Zapier) when events occur within the ERP [htdocs/core/class/interfaces.class.php:1-50]().

For details, see [Web Portal and External Access](#11.3).

---

### Code Mapping: API Resource Resolution

The following diagram shows how a natural language request (e.g., "Get Invoice #123") maps to specific code entities within the integration layer.

```mermaid
sequenceDiagram
    participant Client as "REST Client"
    participant Router as "htdocs/api/index.php"
    participant API as "Invoices (api_invoices.class.php)"
    participant Core as "Facture (facture.class.php)"
    participant DB as "DoliDB (llx_facture)"

    Client->>Router: GET /api/index.php/invoices/123
    Router->>API: instantiate Invoices()
    API->>API: call get(123)
    API->>Core: call fetch(123)
    Core->>DB: SELECT * FROM llx_facture WHERE rowid = 123
    DB-->>Core: row data
    Core-->>API: Facture object
    API->>API: call _cleanObjectDatas()
    API-->>Client: JSON Response
```
Sources: [htdocs/api/index.php:126-170](), [htdocs/compta/facture/class/api_invoices.class.php:59-91](), [htdocs/api/class/api.class.php:198-210]()

### Key Integration Files

| File Path | Role |
| :--- | :--- |
| `htdocs/api/index.php` | Main entry point for all RESTful requests. |
| `htdocs/api/class/api.class.php` | Base logic for all REST API endpoints. |
| `htdocs/api/class/api_access.class.php` | Handles API security and token validation. |
| `htdocs/core/lib/payments.lib.php` | Utility functions for external payment links. |
| `htdocs/dav/fileserver.php` | Entry point for WebDAV file access. |

Sources: [htdocs/api/index.php:1-50](), [htdocs/api/class/api.class.php:32-40](), [htdocs/compta/facture/class/api_invoices.class.php:187-189]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/tmp/.gitkeep](.github/tmp/.gitkeep)
- [dev/setup/qodana/README.md](dev/setup/qodana/README.md)
- [htdocs/adherents/class/api_members.class.php](htdocs/adherents/class/api_members.class.php)
- [htdocs/adherents/class/api_memberstypes.class.php](htdocs/adherents/class/api_memberstypes.class.php)
- [htdocs/adherents/class/api_subscriptions.class.php](htdocs/adherents/class/api_subscriptions.class.php)
- [htdocs/admin/dav.php](htdocs/admin/dav.php)
- [htdocs/admin/system/modules.php](htdocs/admin/system/modules.php)
- [htdocs/admin/system/phpinfo.php](htdocs/admin/system/phpinfo.php)
- [htdocs/admin/triggers.php](htdocs/admin/triggers.php)
- [htdocs/api/admin/index.php](htdocs/api/admin/index.php)
- [htdocs/api/class/api.class.php](htdocs/api/class/api.class.php)
- [htdocs/api/class/api_access.class.php](htdocs/api/class/api_access.class.php)
- [htdocs/api/class/api_login.class.php](htdocs/api/class/api_login.class.php)
- [htdocs/api/class/api_setup.class.php](htdocs/api/class/api_setup.class.php)
- [htdocs/api/class/api_status.class.php](htdocs/api/class/api_status.class.php)
- [htdocs/api/index.php](htdocs/api/index.php)
- [htdocs/bom/class/api_boms.class.php](htdocs/bom/class/api_boms.class.php)
- [htdocs/categories/class/api_categories.class.php](htdocs/categories/class/api_categories.class.php)
- [htdocs/comm/action/class/api_agendaevents.class.php](htdocs/comm/action/class/api_agendaevents.class.php)
- [htdocs/comm/propal/class/api_proposals.class.php](htdocs/comm/propal/class/api_proposals.class.php)
- [htdocs/commande/class/api_orders.class.php](htdocs/commande/class/api_orders.class.php)
- [htdocs/compta/bank/class/api_bankaccounts.class.php](htdocs/compta/bank/class/api_bankaccounts.class.php)
- [htdocs/compta/facture/class/api_invoices.class.php](htdocs/compta/facture/class/api_invoices.class.php)
- [htdocs/contrat/class/api_contracts.class.php](htdocs/contrat/class/api_contracts.class.php)
- [htdocs/core/antispamimage.php](htdocs/core/antispamimage.php)
- [htdocs/core/class/interfaces.class.php](htdocs/core/class/interfaces.class.php)
- [htdocs/core/class/lessc.class.php](htdocs/core/class/lessc.class.php)
- [htdocs/core/lib/functions2.lib.php](htdocs/core/lib/functions2.lib.php)
- [htdocs/core/lib/ws.lib.php](htdocs/core/lib/ws.lib.php)
- [htdocs/core/modules/modDav.class.php](htdocs/core/modules/modDav.class.php)
- [htdocs/core/tpl/onlinepaymentlinks.tpl.php](htdocs/core/tpl/onlinepaymentlinks.tpl.php)
- [htdocs/dav/dav.class.php](htdocs/dav/dav.class.php)
- [htdocs/dav/dav.lib.php](htdocs/dav/dav.lib.php)
- [htdocs/dav/fileserver.php](htdocs/dav/fileserver.php)
- [htdocs/debugbar/class/autoloader.php](htdocs/debugbar/class/autoloader.php)
- [htdocs/don/class/api_donations.class.php](htdocs/don/class/api_donations.class.php)
- [htdocs/expedition/class/api_shipments.class.php](htdocs/expedition/class/api_shipments.class.php)
- [htdocs/expensereport/class/api_expensereports.class.php](htdocs/expensereport/class/api_expensereports.class.php)
- [htdocs/fichinter/class/api_interventions.class.php](htdocs/fichinter/class/api_interventions.class.php)
- [htdocs/fourn/class/api_supplier_invoices.class.php](htdocs/fourn/class/api_supplier_invoices.class.php)
- [htdocs/fourn/class/api_supplier_orders.class.php](htdocs/fourn/class/api_supplier_orders.class.php)
- [htdocs/holiday/class/api_holidays.class.php](htdocs/holiday/class/api_holidays.class.php)
- [htdocs/modulebuilder/template/class/api_mymodule.class.php](htdocs/modulebuilder/template/class/api_mymodule.class.php)
- [htdocs/mrp/class/api_mos.class.php](htdocs/mrp/class/api_mos.class.php)
- [htdocs/multicurrency/class/api_multicurrencies.class.php](htdocs/multicurrency/class/api_multicurrencies.class.php)
- [htdocs/partnership/class/api_partnerships.class.php](htdocs/partnership/class/api_partnerships.class.php)
- [htdocs/product/admin/price_rules.php](htdocs/product/admin/price_rules.php)
- [htdocs/product/class/api_products.class.php](htdocs/product/class/api_products.class.php)
- [htdocs/projet/class/api_projects.class.php](htdocs/projet/class/api_projects.class.php)
- [htdocs/projet/class/api_tasks.class.php](htdocs/projet/class/api_tasks.class.php)
- [htdocs/reception/class/api_receptions.class.php](htdocs/reception/class/api_receptions.class.php)
- [htdocs/societe/class/api_contacts.class.php](htdocs/societe/class/api_contacts.class.php)
- [htdocs/societe/class/api_thirdparties.class.php](htdocs/societe/class/api_thirdparties.class.php)
- [htdocs/supplier_proposal/class/api_supplier_proposals.class.php](htdocs/supplier_proposal/class/api_supplier_proposals.class.php)
- [htdocs/ticket/class/api_tickets.class.php](htdocs/ticket/class/api_tickets.class.php)
- [htdocs/user/class/api_users.class.php](htdocs/user/class/api_users.class.php)
- [htdocs/webservices/admin/index.php](htdocs/webservices/admin/index.php)
- [test/acceptance/nightwatch.conf.js](test/acceptance/nightwatch.conf.js)
- [test/phpunit/LesscTest.php](test/phpunit/LesscTest.php)

</details>



The Dolibarr REST API provides a modern interface for external systems to interact with the ERP/CRM. It is built upon the **Restler** framework and exposes business objects (Invoices, Orders, Third Parties, etc.) as JSON resources. The architecture is designed to wrap existing core business classes, ensuring that API calls respect the same business logic, triggers, and permissions as the graphical user interface.

### Architecture and Data Flow

The API entry point is located at `htdocs/api/index.php`. This script initializes the Restler environment, loads the Dolibarr database handler, and dynamically registers resource routes based on active modules.

#### Request Lifecycle
1.  **Bootstrap**: `index.php` defines constants like `NOCSRFCHECK` and `NOSESSION` to bypass standard web UI protections and session overhead [htdocs/api/index.php:32-52]().
2.  **Authentication**: The `DolibarrApiAccess` class handles security by checking the `DOLAPIKEY` header or `api_key` parameter [htdocs/api/index.php:62-82]().
3.  **Routing**: Restler maps the URI (e.g., `/api/index.php/invoices/123`) to a specific method in a resource class (e.g., `Invoices::get($id)`) [htdocs/api/index.php:126-170]().
4.  **Business Logic**: The API class (e.g., `Invoices`) instantiates the core business object (e.g., `Facture`), calls its `fetch()` method, and uses `_cleanObjectDatas()` to remove sensitive or internal-only properties [htdocs/compta/facture/class/api_invoices.class.php:59-65]().
5.  **Response**: Restler serializes the resulting object into JSON and returns it to the client.

#### System Architecture Diagram
The following diagram illustrates the bridge between the HTTP request and the internal PHP class structure.

**REST API Routing and Entity Mapping**
```mermaid
graph TD
    subgraph "HTTP Layer"
        Request["HTTP Request (GET /api/invoices/1)"]
        Headers["Headers: DOLAPIKEY"]
    end

    subgraph "Framework Layer (htdocs/api/index.php)"
        Restler["Luracast\Restler\Restler"]
        Auth["DolibarrApiAccess (api_access.class.php)"]
    end

    subgraph "API Resource Layer"
        InvoicesAPI["class Invoices extends DolibarrApi"]
        ThirdpartiesAPI["class Thirdparties extends DolibarrApi"]
    end

    subgraph "Core Business Layer"
        Facture["class Facture (facture.class.php)"]
        Societe["class Societe (societe.class.php)"]
    end

    Request --> Restler
    Headers --> Auth
    Auth -- "Validates User" --> Restler
    Restler -- "Routes to" --> InvoicesAPI
    InvoicesAPI -- "Uses" --> Facture
    Facture -- "SQL" --> DB[("llx_facture")]
```
Sources: [htdocs/api/index.php:103-117](), [htdocs/compta/facture/class/api_invoices.class.php:36-48](), [htdocs/api/class/api.class.php:32-42]()

---

### Core Base Classes

#### DolibarrApi
The parent class for all API endpoints. It provides utility methods for data cleaning and permission checking.
*   `__construct()`: Initializes the Restler instance and sets up the cache directory [htdocs/api/class/api.class.php:51-87]().
*   `_cleanObjectDatas()`: Recursively removes properties starting with `_` and other internal metadata before returning the object to the client [htdocs/api/class/api.class.php:198-210]().
*   `_checkAccessToResource()`: Verifies if the authenticated user has permission to view a specific record [htdocs/compta/facture/class/api_invoices.class.php:165-167]().

#### Setup (api_setup.class.php)
Exposes dictionaries and configuration data, such as:
*   **Action Triggers**: `getListOfActionTriggers()` returns available events for the notification system [htdocs/api/class/api_setup.class.php:79-130]().
*   **Dictionaries**: Methods like `getOrderingMethods()` and `getPaymentTerms()` allow clients to retrieve valid IDs for dropdown fields [htdocs/api/class/api_setup.class.php:152-197]().

Sources: [htdocs/api/class/api.class.php:32-33](), [htdocs/api/class/api_setup.class.php:44-45]()

---

### Resource Endpoints

Each major business module provides its own API class, typically named `api_<module>.class.php`.

| Resource | API Class | Core Class | Key Methods |
| :--- | :--- | :--- | :--- |
| **Invoices** | `Invoices` | `Facture` | `get()`, `index()`, `getByRef()`, `create()` |
| **Third Parties** | `Thirdparties` | `Societe` | `get()`, `getByEmail()`, `getByBarcode()`, `index()` |
| **Orders** | `Orders` | `Commande` | `get()`, `index()`, `getByRef()` |
| **Products** | `Products` | `Product` | `get()`, `getByRef()`, `includestockdata` |
| **Users** | `Users` | `User` | `get()`, `index()`, `getLogin()` |

#### Data Retrieval Patterns
Most resources implement an `index()` method for listing with support for:
*   **Pagination**: Parameters `limit` and `page` [htdocs/societe/class/api_thirdparties.class.php:155]().
*   **Filtering**: `sqlfilters` allows complex queries like `(t.nom:like:'Company%')` [htdocs/societe/class/api_thirdparties.class.php:143]().
*   **Field Selection**: `properties` allows returning only a subset of object fields [htdocs/api/class/api.class.php:156-194]().

**Object Fetching Flow**
```mermaid
sequenceDiagram
    participant Client
    participant API as api_invoices.class.php
    participant Core as facture.class.php
    participant DB as Database

    Client->>API: GET /invoices/123
    API->>API: _fetch(123)
    API->>Core: fetch(123)
    Core->>DB: SELECT FROM llx_facture
    DB-->>Core: Data rows
    Core-->>API: Facture Object
    API->>API: _cleanObjectDatas(object)
    API-->>Client: JSON Response
```
Sources: [htdocs/compta/facture/class/api_invoices.class.php:146-191](), [htdocs/societe/class/api_thirdparties.class.php:155-170]()

---

### Authentication and Security

Dolibarr uses an API Key system for authentication. The key is managed at the user level (User Card -> HP -> API Key).

1.  **DOLAPIKEY**: Must be sent in the HTTP header `DOLAPIKEY` or as a query parameter `api_key`.
2.  **User Context**: Once the key is validated, the system populates the global `$user` object. All subsequent `hasRight()` calls use this context [htdocs/compta/facture/class/api_invoices.class.php:148-150]().
3.  **Entity Isolation**: If Multi-Company is active, the `DOLAPIENTITY` header can be used to switch between entities [htdocs/api/index.php:58-60]().
4.  **CORS**: The API handles `OPTIONS` preflight requests, allowing cross-origin calls if configured [htdocs/api/index.php:63-69]().

Sources: [htdocs/api/index.php:32-83](), [htdocs/api/class/api_access.class.php:1-30]()

---

### API Explorer (Swagger)

Dolibarr includes a built-in API Explorer based on Swagger UI.
*   **Location**: Accessible at `yoursite/api/index.php/explorer/`.
*   **Functionality**: It parses the PHP DocBlock comments in the API classes to generate the documentation and interactive "Try it out" forms.
*   **Disabling**: The explorer can be disabled by setting the global constant `API_EXPLORER_DISABLED` to `1` [htdocs/api/index.php:146-152]().

Sources: [htdocs/api/index.php:146-152](), [htdocs/api/index.php:72-76]()

---

# Page: Payment Gateways

# Payment Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/core/actions_builddoc.inc.php](htdocs/core/actions_builddoc.inc.php)
- [htdocs/core/ajax/onlineSign.php](htdocs/core/ajax/onlineSign.php)
- [htdocs/core/class/openid.class.php](htdocs/core/class/openid.class.php)
- [htdocs/core/lib/payments.lib.php](htdocs/core/lib/payments.lib.php)
- [htdocs/core/lib/signature.lib.php](htdocs/core/lib/signature.lib.php)
- [htdocs/core/modules/bank/doc/pdf_ban.modules.php](htdocs/core/modules/bank/doc/pdf_ban.modules.php)
- [htdocs/core/modules/bank/doc/pdf_sepamandate.modules.php](htdocs/core/modules/bank/doc/pdf_sepamandate.modules.php)
- [htdocs/langs/en_US/recruitment.lang](htdocs/langs/en_US/recruitment.lang)
- [htdocs/langs/en_US/stripe.lang](htdocs/langs/en_US/stripe.lang)
- [htdocs/langs/en_US/suppliers.lang](htdocs/langs/en_US/suppliers.lang)
- [htdocs/langs/fr_FR/suppliers.lang](htdocs/langs/fr_FR/suppliers.lang)
- [htdocs/mailmanspip/class/mailmanspip.class.php](htdocs/mailmanspip/class/mailmanspip.class.php)
- [htdocs/paybox/admin/paybox.php](htdocs/paybox/admin/paybox.php)
- [htdocs/paybox/lib/paybox.lib.php](htdocs/paybox/lib/paybox.lib.php)
- [htdocs/paypal/admin/paypal.php](htdocs/paypal/admin/paypal.php)
- [htdocs/paypal/lib/paypal.lib.php](htdocs/paypal/lib/paypal.lib.php)
- [htdocs/public/members/new.php](htdocs/public/members/new.php)
- [htdocs/public/onlinesign/newonlinesign.php](htdocs/public/onlinesign/newonlinesign.php)
- [htdocs/public/payment/newpayment.php](htdocs/public/payment/newpayment.php)
- [htdocs/public/payment/paymentko.php](htdocs/public/payment/paymentko.php)
- [htdocs/public/payment/paymentok.php](htdocs/public/payment/paymentok.php)
- [htdocs/public/recruitment/index.php](htdocs/public/recruitment/index.php)
- [htdocs/public/recruitment/view.php](htdocs/public/recruitment/view.php)
- [htdocs/public/stripe/ipn.php](htdocs/public/stripe/ipn.php)
- [htdocs/recruitment/lib/recruitment_recruitmentjobposition.lib.php](htdocs/recruitment/lib/recruitment_recruitmentjobposition.lib.php)
- [htdocs/societe/class/companybankaccount.class.php](htdocs/societe/class/companybankaccount.class.php)
- [htdocs/societe/class/companypaymentmode.class.php](htdocs/societe/class/companypaymentmode.class.php)
- [htdocs/societe/class/societeaccount.class.php](htdocs/societe/class/societeaccount.class.php)
- [htdocs/societe/paymentmodes.php](htdocs/societe/paymentmodes.php)
- [htdocs/societe/website.php](htdocs/societe/website.php)
- [htdocs/stripe/admin/stripe.php](htdocs/stripe/admin/stripe.php)
- [htdocs/stripe/charge.php](htdocs/stripe/charge.php)
- [htdocs/stripe/class/actions_stripe.class.php](htdocs/stripe/class/actions_stripe.class.php)
- [htdocs/stripe/class/stripe.class.php](htdocs/stripe/class/stripe.class.php)
- [htdocs/stripe/payout.php](htdocs/stripe/payout.php)
- [htdocs/stripe/transaction.php](htdocs/stripe/transaction.php)

</details>



The Payment Gateways system in Dolibarr provides a public-facing infrastructure for processing online payments, managing digital signatures, and handling asynchronous notifications (Webhooks/IPN) from providers like Stripe, PayPal, and Paybox.

## Overview and Public Portal

The core of the online payment system is located in `htdocs/public/payment/`. This area is designed to be accessible without a standard Dolibarr login, governed by constants such as `NOLOGIN` and `NOCSRFCHECK` to allow external redirects from payment providers.

### Data Flow: Payment Initiation
The entry point for most online payments is `newpayment.php`. It handles various source objects including invoices, orders, contracts, and event registrations.

1.  **Validation**: The script identifies the source object (e.g., `invoiceid`, `orderid`) and calculates the `amount` [htdocs/public/payment/newpayment.php:100-133]().
2.  **Method Selection**: It retrieves valid payment methods using `getValidOnlinePaymentMethods()` [htdocs/core/lib/payments.lib.php:162-197]().
3.  **Redirection**: Based on the selected gateway (Stripe, PayPal, etc.), the user is redirected to the provider's hosted checkout or a local payment intent page.

### Payment Portal Architecture
| File | Role |
| :--- | :--- |
| `newpayment.php` | Main entry point to initiate a payment for an object [htdocs/public/payment/newpayment.php:36-39](). |
| `paymentok.php` | Success callback page after a provider confirms payment [htdocs/public/payment/paymentok.php:26-32](). |
| `paymentko.php` | Failure/Cancellation callback page [htdocs/public/payment/paymentko.php:23-28](). |

**Sources:** [htdocs/public/payment/newpayment.php](), [htdocs/public/payment/paymentok.php](), [htdocs/public/payment/paymentko.php](), [htdocs/core/lib/payments.lib.php]()

## Stripe Integration

Stripe is the most deeply integrated gateway, supporting PaymentIntents, Checkout API, and automated Webhook processing.

### Key Classes and Logic
The `Stripe` class manages API keys, customer mapping, and OAuth Connect accounts.

*   **Customer Mapping**: Dolibarr links `Societe` (Third Party) objects to Stripe Customer IDs (`cus_...`) using the `llx_societe_account` table [htdocs/stripe/class/stripe.class.php:154-160]().
*   **API Configuration**: Keys are retrieved based on the environment (Test vs Live) via `getValidOnlinePaymentMethods()` and global configurations [htdocs/stripe/class/stripe.class.php:184-186]().

### Webhook Handling (IPN)
The file `htdocs/public/stripe/ipn.php` acts as the listener for Stripe events.

1.  **Signature Verification**: Uses `\Stripe\Webhook::constructEvent` with the `endpoint_secret` to verify the request authenticity [htdocs/public/stripe/ipn.php:133-148]().
2.  **Event Processing**: It processes various events like `payment_intent.succeeded` or `charge.dispute.created`.
3.  **Automatic Recording**: For successful payments, it triggers the creation of a `Paiement` object in Dolibarr and associates it with the relevant invoice [htdocs/public/stripe/ipn.php:58-65]().

### Natural Language to Code Entity Space: Stripe Payment
The following diagram maps the conceptual payment flow to specific code entities.

```mermaid
graph TD
    subgraph "Public Space"
        User["Customer Browser"]
        NP["newpayment.php"]
    end

    subgraph "Code Entity Space"
        StripeClass["Stripe Class (stripe.class.php)"]
        IPN["ipn.php (Webhook Listener)"]
        SocAcc["SocieteAccount (societeaccount.class.php)"]
        Paiement["Paiement (paiement.class.php)"]
    end

    subgraph "External"
        StripeAPI["Stripe API / Gateway"]
    end

    User -- "Selects Stripe" --> NP
    NP -- "getStripeCustomerAccount()" --> StripeClass
    StripeClass -- "Queries llx_societe_account" --> SocAcc
    NP -- "Redirects" --> StripeAPI
    StripeAPI -- "HTTP POST (Webhook)" --> IPN
    IPN -- "Validates & Records" --> Paiement
```

**Sources:** [htdocs/stripe/class/stripe.class.php:31-160](), [htdocs/public/stripe/ipn.php:1-150](), [htdocs/stripe/admin/stripe.php:39-49]()

## Online Signature System

Dolibarr allows public users to sign documents (Proposals, Contracts, Interventions) online. This is primarily handled via `newonlinesign.php` and an AJAX backend.

### Implementation Details
*   **Security**: Signatures are protected by a `SECUREKEY` generated using a seed (e.g., `PROPOSAL_ONLINE_SIGNATURE_SECURITY_TOKEN`) combined with the object reference [htdocs/public/onlinesign/newonlinesign.php:147-159]().
*   **Storage**: When a signature is submitted, the `htdocs/core/ajax/onlineSign.php` script decodes the base64 image and saves it to the document's `signatures/` directory [htdocs/core/ajax/onlineSign.php:112-148]().
*   **PDF Generation**: The system uses `TCPDF` (via `pdf_getInstance()`) to import the original document and overlay the signature image on a new page or a specific location [htdocs/core/ajax/onlineSign.php:170-196]().

**Sources:** [htdocs/public/onlinesign/newonlinesign.php](), [htdocs/core/ajax/onlineSign.php]()

## Configuration and Management

### Payment Gateway Setup
Gateway settings are managed through module-specific admin pages (e.g., `htdocs/stripe/admin/stripe.php`). Key configurations include:
*   **Creditor Name**: `ONLINE_PAYMENT_CREDITOR` [htdocs/stripe/admin/stripe.php:115-118]().
*   **Accounting**: `STRIPE_BANK_ACCOUNT_FOR_PAYMENTS` defines which Dolibarr bank account receives the recorded payments [htdocs/stripe/admin/stripe.php:119-122]().
*   **Workflow**: `STRIPE_USER_ACCOUNT_FOR_ACTIONS` defines the system user context for automated actions triggered by webhooks [htdocs/public/stripe/ipn.php:98-105]().

### Third Party Payment Modes
The `htdocs/societe/paymentmodes.php` page allows administrators to manage a customer's stored payment methods, such as Stripe customer profiles or bank details for withdrawals [htdocs/societe/paymentmodes.php:30-45]().

### Entity Space: Configuration Mapping

```mermaid
graph LR
    subgraph "Configuration Entities"
        C_Cred["ONLINE_PAYMENT_CREDITOR"]
        C_Bank["STRIPE_BANK_ACCOUNT_FOR_PAYMENTS"]
        C_User["STRIPE_USER_ACCOUNT_FOR_ACTIONS"]
    end

    subgraph "Functional Logic"
        Admin["stripe/admin/stripe.php"]
        IPN_Logic["public/stripe/ipn.php"]
        NewPay["public/payment/newpayment.php"]
    end

    Admin -- "Sets" --> C_Cred
    Admin -- "Sets" --> C_Bank
    IPN_Logic -- "Reads User Context" --> C_User
    IPN_Logic -- "Records to Account" --> C_Bank
    NewPay -- "Displays Creditor" --> C_Cred
```

**Sources:** [htdocs/stripe/admin/stripe.php:78-175](), [htdocs/societe/paymentmodes.php:107-121](), [htdocs/core/lib/payments.lib.php:162-191]()

## Key Functions Reference

| Function | Location | Description |
| :--- | :--- | :--- |
| `getValidOnlinePaymentMethods()` | `core/lib/payments.lib.php` | Returns enabled gateways (PayPal, Stripe, Paybox) [htdocs/core/lib/payments.lib.php:162]() |
| `getStripeCustomerAccount()` | `stripe/class/stripe.class.php` | Retrieves the `cus_...` reference for a third party [htdocs/stripe/class/stripe.class.php:154]() |
| `payment_prepare_head()` | `core/lib/payments.lib.php` | Generates the tab bar for payment objects [htdocs/core/lib/payments.lib.php:31]() |
| `customerStripe()` | `stripe/class/stripe.class.php` | Retrieves or creates a Stripe customer profile [htdocs/stripe/class/stripe.class.php:172]() |

**Sources:** [htdocs/core/lib/payments.lib.php](), [htdocs/stripe/class/stripe.class.php]()

---

# Page: Web Portal and External Access

# Web Portal and External Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/admin/dav.php](htdocs/admin/dav.php)
- [htdocs/admin/system/modules.php](htdocs/admin/system/modules.php)
- [htdocs/admin/triggers.php](htdocs/admin/triggers.php)
- [htdocs/api/admin/index.php](htdocs/api/admin/index.php)
- [htdocs/api/class/api_access.class.php](htdocs/api/class/api_access.class.php)
- [htdocs/api/class/api_login.class.php](htdocs/api/class/api_login.class.php)
- [htdocs/api/class/api_status.class.php](htdocs/api/class/api_status.class.php)
- [htdocs/api/index.php](htdocs/api/index.php)
- [htdocs/bookcal/lib/bookcal_availabilities.lib.php](htdocs/bookcal/lib/bookcal_availabilities.lib.php)
- [htdocs/bookcal/lib/bookcal_calendar.lib.php](htdocs/bookcal/lib/bookcal_calendar.lib.php)
- [htdocs/core/class/interfaces.class.php](htdocs/core/class/interfaces.class.php)
- [htdocs/core/lib/functions2.lib.php](htdocs/core/lib/functions2.lib.php)
- [htdocs/core/lib/ws.lib.php](htdocs/core/lib/ws.lib.php)
- [htdocs/core/modules/modDav.class.php](htdocs/core/modules/modDav.class.php)
- [htdocs/core/tpl/onlinepaymentlinks.tpl.php](htdocs/core/tpl/onlinepaymentlinks.tpl.php)
- [htdocs/dav/dav.class.php](htdocs/dav/dav.class.php)
- [htdocs/dav/dav.lib.php](htdocs/dav/dav.lib.php)
- [htdocs/dav/fileserver.php](htdocs/dav/fileserver.php)
- [htdocs/debugbar/class/autoloader.php](htdocs/debugbar/class/autoloader.php)
- [htdocs/product/admin/price_rules.php](htdocs/product/admin/price_rules.php)
- [htdocs/projet/admin/website.php](htdocs/projet/admin/website.php)
- [htdocs/public/bookcal/bookcalAjax.php](htdocs/public/bookcal/bookcalAjax.php)
- [htdocs/public/bookcal/index.php](htdocs/public/bookcal/index.php)
- [htdocs/public/company/new.php](htdocs/public/company/new.php)
- [htdocs/public/eventorganization/attendee_new.php](htdocs/public/eventorganization/attendee_new.php)
- [htdocs/public/eventorganization/subscriptionok.php](htdocs/public/eventorganization/subscriptionok.php)
- [htdocs/public/partnership/new.php](htdocs/public/partnership/new.php)
- [htdocs/public/project/index.php](htdocs/public/project/index.php)
- [htdocs/public/project/new.php](htdocs/public/project/new.php)
- [htdocs/public/project/suggestbooth.php](htdocs/public/project/suggestbooth.php)
- [htdocs/public/project/suggestconference.php](htdocs/public/project/suggestconference.php)
- [htdocs/public/project/viewandvote.php](htdocs/public/project/viewandvote.php)
- [htdocs/recruitment/admin/public_interface.php](htdocs/recruitment/admin/public_interface.php)
- [htdocs/webservices/admin/index.php](htdocs/webservices/admin/index.php)

</details>



The Web Portal and External Access infrastructure in Dolibarr provides mechanisms for third parties (customers, prospects, members, partners) to interact with the ERP/CRM without requiring back-office user accounts. This includes public-facing self-service pages, integration APIs (REST and legacy SOAP), WebDAV for file access, and a webhook/trigger system for real-time synchronization with external tools like Zapier.

## Public-Facing Pages and Self-Service

Dolibarr includes a suite of public pages located in `htdocs/public/`. these pages are designed to be accessible without a standard login (`NOLOGIN` defined as 1) and often bypass standard CSRF checks for external entry points (`NOCSRFCHECK` defined as 1).

### Key Public Interfaces
*   **Project/Lead Registration**: Allows prospects to submit leads or messages directly into the Project module. [htdocs/public/project/new.php:27-30]().
*   **Event Organization**: Specialized pages for suggesting conferences or booths for a project/event. [htdocs/public/project/suggestconference.php:21-24](), [htdocs/public/project/suggestbooth.php:21-24]().
*   **Attendee Subscription**: Public form for users to register as attendees for specific events or conferences. [htdocs/public/eventorganization/attendee_new.php:22-25]().
*   **Partnership Management**: Public interface for partnership requests and registration. [htdocs/public/partnership/new.php:27-30]().

### Security for Public Access
Public pages use a `securekey` mechanism to prevent unauthorized access to specific object IDs. This key is typically a hash of a global secret and the object ID.
*   Verification logic: `dol_hash(getDolGlobalString('EVENTORGANIZATION_SECUREKEY') . 'conferenceorbooth' . $id, 'md5')`. [htdocs/public/project/suggestconference.php:97-103](), [htdocs/public/project/index.php:79-85]().

**Sources:** [htdocs/public/project/new.php](), [htdocs/public/project/suggestconference.php](), [htdocs/public/eventorganization/attendee_new.php](), [htdocs/public/partnership/new.php]().

## REST API Architecture

The REST API is built on the **Restler** framework. It serves as the primary integration point for modern external applications.

### Request Flow and Authentication
The entry point is `htdocs/api/index.php`. It initializes the Dolibarr environment with `NOSESSION` and `NOLOGIN` set to 1, as the API uses token-based authentication. [htdocs/api/index.php:47-52]().

1.  **Loader**: Uses `Luracast\Restler\AutoLoader` to map REST resources. [htdocs/api/index.php:103-114]().
2.  **Authentication**: Handled by `DolibarrApiAccess`. It checks for an API key in the `DOLAPIKEY` header or `api_key` GET parameter. [htdocs/api/class/api_access.class.php:107-125]().
3.  **Token Verification**: The key is checked against `llx_user.api_key` or the `llx_oauth_token` table if `API_IN_TOKEN_TABLE` is enabled. [htdocs/api/class/api_access.class.php:137-150]().

### API Diagram: Request to Entity Mapping

This diagram bridges the REST URL space to the internal PHP class structure.

```mermaid
graph TD
    subgraph "External Request Space"
        A["HTTP GET /api/index.php/thirdparties/123"]
        B["HTTP POST /api/index.php/login"]
    end

    subgraph "Code Entity Space"
        C["htdocs/api/index.php"]
        D["DolibarrApiAccess::__isAllowed()"]
        E["Login::index()"]
        F["Thirdparties::get()"]
    end

    A --> C
    B --> C
    C --> D
    D -- "Success" --> F
    C -- "Login Request" --> E
    
    style C stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [htdocs/api/index.php](), [htdocs/api/class/api_access.class.php](), [htdocs/api/class/api_login.class.php]().

## Webhooks and Triggers (External Sync)

Dolibarr uses an event-driven system to notify external applications of internal changes. This is managed via the `Interfaces` class and the trigger system.

### Trigger Execution
When a business event occurs (e.g., `BILL_VALIDATE`), the `run_triggers` function is called. [htdocs/core/class/interfaces.class.php:78-79]().
1.  It scans directories defined in `$conf->modules_parts['triggers']`. [htdocs/core/class/interfaces.class.php:139-142]().
2.  It loads classes following the pattern `interface_NN_all_XXX.class.php`. [htdocs/core/class/interfaces.class.php:156-160]().
3.  **Zapier/Webhooks**: Modules like `modWebhooks` (if enabled) implement these triggers to send POST requests to external URLs.

### External Access Flow Diagram

```mermaid
sequenceDiagram
    participant User as "Backoffice User"
    participant Core as "CommonObject::update()"
    participant Trig as "Interfaces::run_triggers()"
    participant Ext as "External Webhook (Zapier/Custom)"

    User->>Core: Save Changes
    Core->>Trig: call_trigger('OBJECT_MODIFY', $object)
    loop For each Trigger File
        Trig->>Trig: Load interface_XX_modWebhook_...
        Trig->>Ext: HTTP POST (JSON Payload)
    end
```
**Sources:** [htdocs/core/class/interfaces.class.php](), [htdocs/core/lib/functions2.lib.php]().

## WebDAV and File Access

The DAV server provides a way to mount Dolibarr document storage as a network drive.

*   **Server Implementation**: Handled in `htdocs/dav/fileserver.php`.
*   **Module Descriptor**: `htdocs/core/modules/modDav.class.php`.
*   **Configuration**: Administrators can restrict DAV access by IP or specific directories via the `htdocs/admin/dav.php` setup page.

**Sources:** [htdocs/core/modules/modDav.class.php](), [htdocs/admin/dav.php]().

## Legacy SOAP Web Services

While the REST API is preferred, Dolibarr maintains legacy SOAP services for older integrations.
*   **Location**: `htdocs/webservices/`.
*   **Setup**: Configured via `htdocs/webservices/admin/index.php`.
*   **Library**: Uses `htdocs/core/lib/ws.lib.php` for common SOAP response formatting and authentication.

**Sources:** [htdocs/core/lib/ws.lib.php](), [htdocs/webservices/admin/index.php]().

## Configuration Summary

| Feature | Key Constant / Setting | File Path |
| :--- | :--- | :--- |
| **REST API** | `MAIN_MODULE_API` | `htdocs/api/index.php` |
| **Public Projects** | `PROJECT_ENABLE_PUBLIC` | `htdocs/public/project/new.php` |
| **Public Events** | `EVENTORGANIZATION_SECUREKEY` | `htdocs/public/eventorganization/attendee_new.php` |
| **Production Mode** | `API_PRODUCTION_MODE` | `htdocs/api/admin/index.php` |
| **IP Restriction** | `API_RESTRICT_ON_IP` | `htdocs/api/admin/index.php` |

**Sources:** [htdocs/api/admin/index.php](), [htdocs/public/project/new.php]().

---

# Page: Installation and Maintenance

# Installation and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/install/check.php](htdocs/install/check.php)
- [htdocs/install/default.css](htdocs/install/default.css)
- [htdocs/install/fileconf.php](htdocs/install/fileconf.php)
- [htdocs/install/inc.php](htdocs/install/inc.php)
- [htdocs/install/repair.php](htdocs/install/repair.php)
- [htdocs/install/step1.php](htdocs/install/step1.php)
- [htdocs/install/step2.php](htdocs/install/step2.php)
- [htdocs/install/step4.php](htdocs/install/step4.php)
- [htdocs/install/step5.php](htdocs/install/step5.php)
- [htdocs/install/upgrade.php](htdocs/install/upgrade.php)
- [htdocs/install/upgrade2.php](htdocs/install/upgrade2.php)
- [htdocs/langs/en_US/install.lang](htdocs/langs/en_US/install.lang)

</details>



This section covers the lifecycle of a Dolibarr instance from initial deployment through routine maintenance and version upgrades. The system provides a web-based wizard and command-line scripts to manage configuration generation, database schema creation, and data migration.

### Installation and Upgrade Process
The installation process is a multi-step wizard that transitions the application from a raw codebase to a functional ERP/CRM. It handles prerequisite checks, configuration file generation, and database initialization.

*   **Prerequisites**: The `check.php` script verifies the environment, including PHP version, required extensions (e.g., `mbstring`, `json`), and folder permissions [htdocs/install/check.php:108-182]().
*   **Configuration**: `fileconf.php` and `step1.php` gather system parameters to generate the `conf.php` file, which stores database credentials and file paths [htdocs/install/fileconf.php:28-31](); [htdocs/install/step1.php:26-29]().
*   **Database Setup**: `step2.php` executes SQL scripts to create tables, primary keys, and foreign keys [htdocs/install/step2.php:23-26]().
*   **Migrations**: For existing installations, `upgrade.php` (structure) and `upgrade2.php` (data) handle the transition between versions by executing sequential migration scripts [htdocs/install/upgrade.php:37-39](); [htdocs/install/upgrade2.php:40-42]().

For details, see [Installation and Upgrade](#12.1).

### Database Schema and Migrations
Dolibarr uses a structured SQL migration path. Every version bump involves running `.sql` files that alter the schema (DDL) and `.php` scripts that transform data (DML). The system supports multiple database drivers, primarily MySQL/MariaDB and PostgreSQL, through a database abstraction layer.

*   **Naming Conventions**: Tables typically use the `llx_` prefix by default [htdocs/langs/en_US/install.lang:50]().
*   **Reference Data**: The installation loads mandatory reference data such as countries, currencies, and VAT rates during the `step2.php` phase [htdocs/install/step2.php:192-198]().

For details, see [Database Schema and Migrations](#12.2).

### System Maintenance and Repair
Beyond installation, the codebase includes tools for system health and troubleshooting.
*   **Repair Tool**: `repair.php` provides a dedicated interface to fix common database inconsistencies or structural issues [htdocs/install/repair.php:27-29]().
*   **Security Locking**: After installation or upgrade, the system requires the creation of an `install.lock` file in the documents directory to disable the install scripts for security [htdocs/install/step5.php:30-38](); [htdocs/langs/en_US/install.lang:90]().

### Testing and Quality Assurance
Maintenance is supported by a comprehensive testing suite to prevent regressions during upgrades.
*   **Unit Testing**: Uses PHPUnit to test core libraries and database functions.
*   **Static Analysis**: Employs tools like PHPStan and Phan to ensure code quality and type safety.

For details, see [Testing and Quality Assurance](#12.3).

### Installation Workflow
The following diagram illustrates the transition from the installation wizard's natural language steps to the underlying PHP entities.

**Wizard to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Step_Check["Prerequisites Check"]
        Step_Conf["Configuration Setup"]
        Step_DB["Database Creation"]
        Step_Admin["Admin Account"]
        Step_Final["Finish"]
    end

    subgraph "Code Entity Space"
        check_php["check.php"]
        fileconf_php["fileconf.php"]
        step1_php["step1.php"]
        step2_php["step2.php"]
        step4_php["step4.php"]
        step5_php["step5.php"]
        conf_class["Conf class"]
        DoliDB["DoliDBInstance"]
    end

    Step_Check --> check_php
    Step_Conf --> fileconf_php
    Step_Conf --> step1_php
    Step_DB --> step2_php
    Step_Admin --> step4_php
    Step_Final --> step5_php

    step1_php -.->|"Writes"| conf_class
    step2_php -.->|"Initializes"| DoliDB
```
Sources: [htdocs/install/check.php:26-30](), [htdocs/install/fileconf.php:28-31](), [htdocs/install/step1.php:26-29](), [htdocs/install/step2.php:23-26](), [htdocs/install/step4.php:24-27](), [htdocs/install/step5.php:25-28]()

### Upgrade Execution Logic
Upgrades can be performed via the web UI or the Command Line Interface (CLI).

**Upgrade Script Execution Flow**
```mermaid
flowchart TD
    CLI["CLI: php upgrade.php"] --> inc_php["inc.php (Environment)"]
    Web["Web: install/upgrade.php"] --> inc_php
    
    inc_php --> LoadConf["Load conf.php"]
    LoadConf --> GetDB["getDoliDBInstance()"]
    
    GetDB --> UpgradeSQL["upgrade.php (Structure Migration)"]
    UpgradeSQL --> UpgradeData["upgrade2.php (Data Migration)"]
    UpgradeData --> Step5["step5.php (Finalize & Lock)"]

    subgraph "Core Components"
        admin_lib["admin.lib.php"]
        functions_lib["functions.lib.php"]
    end
    
    UpgradeSQL -.-> admin_lib
    UpgradeData -.-> admin_lib
```
Sources: [htdocs/install/upgrade.php:22-34](), [htdocs/install/upgrade2.php:24-37](), [htdocs/install/inc.php:27-30](), [htdocs/install/step5.php:69-72]()

### Summary of Installation Files

| File | Role | Key Functionality |
| :--- | :--- | :--- |
| `inc.php` | Bootstrap | Sets up the environment for all install scripts [htdocs/install/inc.php:27-30](). |
| `check.php` | Validator | Checks PHP version and server capabilities [htdocs/install/check.php:94-121](). |
| `fileconf.php` | Collector | Form to collect DB and path settings [htdocs/install/fileconf.php:28-31](). |
| `step1.php` | Generator | Writes the `conf.php` file to disk [htdocs/install/step1.php:26-29](). |
| `step2.php` | Schema | Creates tables and loads reference data [htdocs/install/step2.php:23-26](). |
| `upgrade.php` | Migrator | Runs `.sql` files for structural updates [htdocs/install/upgrade.php:125-131](). |
| `upgrade2.php` | Migrator | Runs PHP logic for data transformation [htdocs/install/upgrade2.php:40-42](). |
| `repair.php` | Maintenance | Interface for database repair actions [htdocs/install/repair.php:27-29](). |

Sources: [htdocs/install/inc.php:1-30](), [htdocs/install/check.php:1-30](), [htdocs/install/fileconf.php:1-31](), [htdocs/install/step1.php:1-29](), [htdocs/install/step2.php:1-26](), [htdocs/install/upgrade.php:1-39](), [htdocs/install/upgrade2.php:1-42](), [htdocs/install/repair.php:1-29]()

---

# Page: Installation and Upgrade

# Installation and Upgrade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/install/check.php](htdocs/install/check.php)
- [htdocs/install/default.css](htdocs/install/default.css)
- [htdocs/install/fileconf.php](htdocs/install/fileconf.php)
- [htdocs/install/inc.php](htdocs/install/inc.php)
- [htdocs/install/repair.php](htdocs/install/repair.php)
- [htdocs/install/step1.php](htdocs/install/step1.php)
- [htdocs/install/step2.php](htdocs/install/step2.php)
- [htdocs/install/step4.php](htdocs/install/step4.php)
- [htdocs/install/step5.php](htdocs/install/step5.php)
- [htdocs/install/upgrade.php](htdocs/install/upgrade.php)
- [htdocs/install/upgrade2.php](htdocs/install/upgrade2.php)
- [htdocs/langs/en_US/install.lang](htdocs/langs/en_US/install.lang)

</details>



This page details the technical implementation of the Dolibarr installation wizard, the database migration runners, and system maintenance utilities. These systems manage the transition from a bare server environment to a functional ERP/CRM instance and handle schema evolution across versions.

## 1. Installation Wizard Lifecycle

The installation process is a multi-step wizard that transitions through configuration generation, database object creation, and administrative account setup. Each step is a standalone PHP script located in `htdocs/install/`.

### 1.1. Prerequisites and Environment Check (`check.php`)
Before installation or upgrade, `check.php` validates the server environment. It checks for:
*   **PHP Version**: Minimum (7.1.0) and recommended (7.2.0+) versions [htdocs/install/check.php:108-117]().
*   **PHP Extensions**: Required modules like `mbstring`, `json`, `GD`, and database drivers (`mysqli`, `pgsql`) [htdocs/install/check.php:166-186]().
*   **Session Support**: Verification of `session_id()` availability [htdocs/install/check.php:154-161]().
*   **File Permissions**: Checks if `conf/conf.php` exists and is writable [htdocs/install/check.php:29-30]().

### 1.2. Configuration Generation (`fileconf.php` & `step1.php`)
`fileconf.php` provides the UI for entering database credentials and directory paths [htdocs/install/fileconf.php:28-31](). 
*   **Data Flow**: Inputs are POSTed to `step1.php`, which writes the physical `htdocs/conf/conf.php` file [htdocs/install/step1.php:26-29]().
*   **Forced Values**: If `install.forced.php` exists, it overrides user inputs to facilitate automated deployments (e.g., DoliWamp) [htdocs/install/step1.php:101-108]().

### 1.3. Database Initialization (`step2.php`)
This step populates the database structure.
*   **Table Creation**: It iterates through `htdocs/install/mysql/tables/*.sql` to create the base schema [htdocs/install/step2.php:192-198]().
*   **Reference Data**: Loads mandatory data (countries, currencies) from `htdocs/install/mysql/data/*.sql` [htdocs/install/step2.php:25-26]().
*   **Driver Abstraction**: Uses `getDoliDBInstance()` to obtain a database handler based on `$dolibarr_main_db_type` [htdocs/install/step2.php:136-141]().

### 1.4. Admin Account & Finalization (`step4.php` & `step5.php`)
*   **Step 4**: Collects the primary administrator login and password [htdocs/install/step4.php:97-103]().
*   **Step 5**: Persists the admin user to the `llx_user` table, sets `MAIN_SECURITY_SALT`, and generates the `install.lock` file to prevent unauthorized access to the wizard [htdocs/install/step5.php:29-38]().

**Sources:**
* [htdocs/install/check.php]()
* [htdocs/install/fileconf.php]()
* [htdocs/install/step1.php]()
* [htdocs/install/step2.php]()
* [htdocs/install/step4.php]()
* [htdocs/install/step5.php]()

---

## 2. Upgrade and Migration Runners

Dolibarr handles version upgrades through two primary runners: `upgrade.php` (Structure/SQL) and `upgrade2.php` (Data/Logic).

### 2.1. Structural Migration (`upgrade.php`)
This script executes SQL migration files found in `htdocs/install/mysql/migration/`.
*   **Version Detection**: Compares `$versionfrom` and `$versionto` to determine the sequence of `.sql` files to run [htdocs/install/upgrade.php:88-91]().
*   **Hook Integration**: Instantiates `HookManager` to allow modules to intercept the migration process [htdocs/install/upgrade.php:170-173]().

### 2.2. Data Migration (`upgrade2.php`)
After the SQL structure is updated, `upgrade2.php` handles complex data transformations that cannot be performed in pure SQL.
*   **Core Logic**: It loads business classes (e.g., `Facture`, `Propal`, `Commande`) to recalculate totals or migrate document paths [htdocs/install/upgrade2.php:74-83]().
*   **Module Activation**: Can be used to programmatically enable modules during the upgrade process [htdocs/install/upgrade2.php:35-37]().

### Code Entity Space: Migration Workflow
The following diagram maps the natural language "Upgrade Process" to the specific PHP entities and file locations.

Title: Migration Execution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Start Upgrade"] --> B["Update Schema"]
        B --> C["Migrate Data"]
        C --> D["Finalize Version"]
    end

    subgraph "Code_Entity_Space"
        B1["upgrade.php"]
        B2["/install/mysql/migration/"]
        C1["upgrade2.php"]
        C2["DoliDB::query()"]
        D1["step5.php"]
        D2["MAIN_VERSION_LAST_UPGRADE"]
        
        B1 -.->|"executes"| B2
        B1 ==> C1
        C1 -.->|"uses"| C2
        C1 ==> D1
        D1 -.->|"updates"| D2
    end

    B --- B1
    C --- C1
    D --- D1
```

**Sources:**
* [htdocs/install/upgrade.php]()
* [htdocs/install/upgrade2.php]()
* [htdocs/install/step5.php]()

---

## 3. Configuration and Environment Support

### 3.1. The `inc.php` Bootstrap
Every install script includes `inc.php`, which sets up the minimal environment needed before the full Dolibarr `master.inc.php` is available.
*   **CLI Support**: It parses command-line arguments (e.g., `-c` for config file) using `getopt()` [htdocs/install/inc.php:136-141]().
*   **Path Definitions**: Defines `DOL_DOCUMENT_ROOT` and initializes the `$conf` object [htdocs/install/inc.php:39-44]().

### 3.2. Maintenance and Repair (`repair.php`)
The `repair.php` utility provides tools for database integrity and system health.
*   **Database Connectivity**: Validates that the application can still reach the database server [htdocs/install/repair.php:141-150]().
*   **Reparation Logic**: Utilizes `lib/repair.lib.php` to perform actions like rebuilding search indexes or fixing orphaned extrafields [htdocs/install/repair.php:63-65]().

### Code Entity Space: Installation Configuration
This diagram associates configuration concepts with the variables and files used during the bootstrap process.

Title: Installation Configuration Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Config["Configuration File"]
        DbCreds["Database Credentials"]
        Paths["Root Directories"]
    end

    subgraph "Code_Entity_Space"
        F1["htdocs/conf/conf.php"]
        V1["$dolibarr_main_db_host"]
        V2["$dolibarr_main_db_user"]
        V3["$dolibarr_main_document_root"]
        V4["$dolibarr_main_data_root"]
        
        F1 --- V1
        F1 --- V2
        F1 --- V3
        F1 --- V4
    end

    Config --- F1
    DbCreds --- V1
    Paths --- V3
```

**Sources:**
* [htdocs/install/inc.php]()
* [htdocs/install/repair.php]()
* [htdocs/install/fileconf.php]()

---

## 4. Key Functions and Classes

| File | Entity | Purpose |
| :--- | :--- | :--- |
| `inc.php` | `install_usage()` | Displays CLI help for installation scripts [htdocs/install/inc.php:96-100](). |
| `step5.php` | `targetversion` | Logic to determine if `MAIN_VERSION_LAST_INSTALL` or `UPGRADE` is updated [htdocs/install/step5.php:89-100](). |
| `upgrade.php` | `getDoliDBInstance()` | Factory method to create the database driver instance [htdocs/install/upgrade.php:166-167](). |
| `repair.php` | `$dolibarr_main_db_pass` | Decodes encrypted passwords for database maintenance [htdocs/install/repair.php:113-125](). |

**Sources:**
* [htdocs/install/inc.php]()
* [htdocs/install/step5.php]()
* [htdocs/install/upgrade.php]()
* [htdocs/install/repair.php]()

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/comm/action/class/actioncommreminder.class.php](htdocs/comm/action/class/actioncommreminder.class.php)
- [htdocs/install/mysql/data/llx_00_c_country.sql](htdocs/install/mysql/data/llx_00_c_country.sql)
- [htdocs/install/mysql/data/llx_10_c_regions.sql](htdocs/install/mysql/data/llx_10_c_regions.sql)
- [htdocs/install/mysql/data/llx_20_c_departements.sql](htdocs/install/mysql/data/llx_20_c_departements.sql)
- [htdocs/install/mysql/data/llx_accounting_account_jp.sql](htdocs/install/mysql/data/llx_accounting_account_jp.sql)
- [htdocs/install/mysql/data/llx_c_availability.sql](htdocs/install/mysql/data/llx_c_availability.sql)
- [htdocs/install/mysql/data/llx_c_civilite.sql](htdocs/install/mysql/data/llx_c_civilite.sql)
- [htdocs/install/mysql/data/llx_c_email_templates.sql](htdocs/install/mysql/data/llx_c_email_templates.sql)
- [htdocs/install/mysql/data/llx_c_forme_juridique.sql](htdocs/install/mysql/data/llx_c_forme_juridique.sql)
- [htdocs/install/mysql/data/llx_c_product_nature.sql](htdocs/install/mysql/data/llx_c_product_nature.sql)
- [htdocs/install/mysql/data/llx_c_shipment_mode.sql](htdocs/install/mysql/data/llx_c_shipment_mode.sql)
- [htdocs/install/mysql/data/llx_c_tva.sql](htdocs/install/mysql/data/llx_c_tva.sql)
- [htdocs/install/mysql/data/llx_c_type_contact.sql](htdocs/install/mysql/data/llx_c_type_contact.sql)
- [htdocs/install/mysql/migration/12.0.0-13.0.0.sql](htdocs/install/mysql/migration/12.0.0-13.0.0.sql)
- [htdocs/install/mysql/migration/13.0.0-14.0.0.sql](htdocs/install/mysql/migration/13.0.0-14.0.0.sql)
- [htdocs/install/mysql/migration/14.0.0-15.0.0.sql](htdocs/install/mysql/migration/14.0.0-15.0.0.sql)
- [htdocs/install/mysql/migration/15.0.0-16.0.0.sql](htdocs/install/mysql/migration/15.0.0-16.0.0.sql)
- [htdocs/install/mysql/migration/16.0.0-17.0.0.sql](htdocs/install/mysql/migration/16.0.0-17.0.0.sql)
- [htdocs/install/mysql/migration/19.0.0-20.0.0.sql](htdocs/install/mysql/migration/19.0.0-20.0.0.sql)
- [htdocs/install/mysql/migration/3.4.0-3.5.0.sql](htdocs/install/mysql/migration/3.4.0-3.5.0.sql)
- [htdocs/install/mysql/migration/4.0.0-5.0.0.sql](htdocs/install/mysql/migration/4.0.0-5.0.0.sql)
- [htdocs/install/mysql/migration/5.0.0-6.0.0.sql](htdocs/install/mysql/migration/5.0.0-6.0.0.sql)
- [htdocs/install/mysql/migration/8.0.0-9.0.0.sql](htdocs/install/mysql/migration/8.0.0-9.0.0.sql)
- [htdocs/install/mysql/migration/repair.sql](htdocs/install/mysql/migration/repair.sql)
- [htdocs/install/mysql/tables/llx_accounting_account.key.sql](htdocs/install/mysql/tables/llx_accounting_account.key.sql)
- [htdocs/install/mysql/tables/llx_accounting_account.sql](htdocs/install/mysql/tables/llx_accounting_account.sql)
- [htdocs/install/mysql/tables/llx_accounting_journal.key.sql](htdocs/install/mysql/tables/llx_accounting_journal.key.sql)
- [htdocs/install/mysql/tables/llx_accounting_journal.sql](htdocs/install/mysql/tables/llx_accounting_journal.sql)
- [htdocs/install/mysql/tables/llx_actioncomm.key.sql](htdocs/install/mysql/tables/llx_actioncomm.key.sql)
- [htdocs/install/mysql/tables/llx_actioncomm.sql](htdocs/install/mysql/tables/llx_actioncomm.sql)
- [htdocs/install/mysql/tables/llx_adherent.sql](htdocs/install/mysql/tables/llx_adherent.sql)
- [htdocs/install/mysql/tables/llx_bank.sql](htdocs/install/mysql/tables/llx_bank.sql)
- [htdocs/install/mysql/tables/llx_c_availability.sql](htdocs/install/mysql/tables/llx_c_availability.sql)
- [htdocs/install/mysql/tables/llx_c_barcode_type.sql](htdocs/install/mysql/tables/llx_c_barcode_type.sql)
- [htdocs/install/mysql/tables/llx_c_chargesociales.sql](htdocs/install/mysql/tables/llx_c_chargesociales.sql)
- [htdocs/install/mysql/tables/llx_c_civility.sql](htdocs/install/mysql/tables/llx_c_civility.sql)
- [htdocs/install/mysql/tables/llx_c_country.sql](htdocs/install/mysql/tables/llx_c_country.sql)
- [htdocs/install/mysql/tables/llx_c_currencies.sql](htdocs/install/mysql/tables/llx_c_currencies.sql)
- [htdocs/install/mysql/tables/llx_c_effectif.sql](htdocs/install/mysql/tables/llx_c_effectif.sql)
- [htdocs/install/mysql/tables/llx_c_hrm_department.sql](htdocs/install/mysql/tables/llx_c_hrm_department.sql)
- [htdocs/install/mysql/tables/llx_c_product_nature.key.sql](htdocs/install/mysql/tables/llx_c_product_nature.key.sql)
- [htdocs/install/mysql/tables/llx_c_product_nature.sql](htdocs/install/mysql/tables/llx_c_product_nature.sql)
- [htdocs/install/mysql/tables/llx_chargesociales.sql](htdocs/install/mysql/tables/llx_chargesociales.sql)
- [htdocs/install/mysql/tables/llx_commande.sql](htdocs/install/mysql/tables/llx_commande.sql)
- [htdocs/install/mysql/tables/llx_commande_fournisseur.sql](htdocs/install/mysql/tables/llx_commande_fournisseur.sql)
- [htdocs/install/mysql/tables/llx_contrat.sql](htdocs/install/mysql/tables/llx_contrat.sql)
- [htdocs/install/mysql/tables/llx_emailcollector_emailcollector.sql](htdocs/install/mysql/tables/llx_emailcollector_emailcollector.sql)
- [htdocs/install/mysql/tables/llx_expedition.sql](htdocs/install/mysql/tables/llx_expedition.sql)
- [htdocs/install/mysql/tables/llx_expensereport_det_extrafields.key.sql](htdocs/install/mysql/tables/llx_expensereport_det_extrafields.key.sql)
- [htdocs/install/mysql/tables/llx_expensereport_det_extrafields.sql](htdocs/install/mysql/tables/llx_expensereport_det_extrafields.sql)
- [htdocs/install/mysql/tables/llx_fichinter.sql](htdocs/install/mysql/tables/llx_fichinter.sql)
- [htdocs/install/mysql/tables/llx_hrm_evaluation-hrm.sql](htdocs/install/mysql/tables/llx_hrm_evaluation-hrm.sql)
- [htdocs/install/mysql/tables/llx_menu.key.sql](htdocs/install/mysql/tables/llx_menu.key.sql)
- [htdocs/install/mysql/tables/llx_paiementcharge.sql](htdocs/install/mysql/tables/llx_paiementcharge.sql)
- [htdocs/install/mysql/tables/llx_paiementfourn.sql](htdocs/install/mysql/tables/llx_paiementfourn.sql)
- [htdocs/install/mysql/tables/llx_partnership-partnership.sql](htdocs/install/mysql/tables/llx_partnership-partnership.sql)
- [htdocs/install/mysql/tables/llx_payment_donation.sql](htdocs/install/mysql/tables/llx_payment_donation.sql)
- [htdocs/install/mysql/tables/llx_prelevement_bons.sql](htdocs/install/mysql/tables/llx_prelevement_bons.sql)
- [htdocs/install/mysql/tables/llx_product.key.sql](htdocs/install/mysql/tables/llx_product.key.sql)
- [htdocs/install/mysql/tables/llx_propal.sql](htdocs/install/mysql/tables/llx_propal.sql)
- [htdocs/install/mysql/tables/llx_societe.sql](htdocs/install/mysql/tables/llx_societe.sql)
- [htdocs/install/mysql/tables/llx_societe_commerciaux.key.sql](htdocs/install/mysql/tables/llx_societe_commerciaux.key.sql)
- [htdocs/install/mysql/tables/llx_societe_commerciaux.sql](htdocs/install/mysql/tables/llx_societe_commerciaux.sql)
- [htdocs/install/mysql/tables/llx_socpeople.sql](htdocs/install/mysql/tables/llx_socpeople.sql)
- [htdocs/install/mysql/tables/llx_ticket-ticket.sql](htdocs/install/mysql/tables/llx_ticket-ticket.sql)
- [htdocs/install/mysql/tables/llx_user.sql](htdocs/install/mysql/tables/llx_user.sql)
- [htdocs/install/pgsql/functions/functions.sql](htdocs/install/pgsql/functions/functions.sql)
- [htdocs/langs/en_US/boxes.lang](htdocs/langs/en_US/boxes.lang)
- [htdocs/product/contact.php](htdocs/product/contact.php)
- [htdocs/ticket/note.php](htdocs/ticket/note.php)

</details>



Dolibarr ERP/CRM utilizes a relational database architecture designed for high portability between MySQL/MariaDB and PostgreSQL. The system employs a strict naming convention and a structured migration pipeline to ensure schema evolution remains consistent across thousands of installations worldwide.

## Table Naming Conventions

All core Dolibarr tables are prefixed with `llx_`. This prefix is mandatory and is often abstracted in code using the `$db->prefix()` method or by hardcoding `main_db_prefix` during installation.

### Standard Table Patterns
*   **Business Entities**: Tables representing primary objects (e.g., `llx_societe` for Third Parties [htdocs/install/mysql/tables/llx_societe.sql:1](), `llx_commande` for Orders [htdocs/install/mysql/tables/llx_commande.sql:1]()).
*   **Dictionaries (Reference Data)**: Tables prefixed with `llx_c_` contain reference data like countries, currencies, and VAT rates (e.g., `llx_c_country` [htdocs/install/mysql/tables/llx_c_country.sql:1](), `llx_c_tva` [htdocs/install/mysql/data/llx_c_tva.sql:1]()).
*   **ExtraFields**: Tables suffixed with `_extrafields` store user-defined attributes for a specific entity (e.g., `llx_adherent_extrafields` [htdocs/install/mysql/migration/19.0.0-20.0.0.sql:65-66]()).
*   **Links/Join Tables**: Tables representing many-to-many relationships often combine entity names (e.g., `llx_categorie_project` [htdocs/install/mysql/migration/4.0.0-5.0.0.sql:96-101]()).

### Mapping Business Logic to Schema
The following diagram illustrates how core business classes interact with the underlying `llx_` tables.

**Title: Entity-to-Table Mapping Architecture**
```mermaid
graph TD
    subgraph "Code Entity Space (PHP Classes)"
        Societe["Societe Class"]
        Propal["Propal Class"]
        ActionComm["ActionComm Class"]
        User["User Class"]
    end

    subgraph "Database Space (llx_ tables)"
        llx_societe["llx_societe"]
        llx_propal["llx_propal"]
        llx_actioncomm["llx_actioncomm"]
        llx_user["llx_user"]
        llx_extrafields["llx_extrafields (Metadata)"]
    end

    Societe -->|CRUD| llx_societe
    Propal -->|CRUD| llx_propal
    ActionComm -->|CRUD| llx_actioncomm
    User -->|CRUD| llx_user
    
    llx_societe -.->|Custom Attributes| llx_extrafields
    llx_propal -.->|Custom Attributes| llx_extrafields
```
Sources: [htdocs/install/mysql/tables/llx_societe.sql:1](), [htdocs/install/mysql/tables/llx_propal.sql:1](), [htdocs/install/mysql/tables/llx_actioncomm.sql:1](), [htdocs/install/mysql/tables/llx_user.sql:1](), [htdocs/install/mysql/migration/12.0.0-13.0.0.sql:50-56]()

## SQL Migration System

Dolibarr manages schema evolution through version-specific SQL migration files located in `htdocs/install/mysql/migration/`. These files are executed sequentially during the upgrade process.

### Migration File Structure
Migration files (e.g., `13.0.0-14.0.0.sql`) contain standard SQL commands along with specialized comments used as directives for different database engines:
*   `-- VMYSQLx.y`: Only executes if the MySQL version is at least x.y [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:6]().
*   `-- VPGSQLx.y`: Only executes if the PostgreSQL version is at least x.y [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:7]().

### Evolution Patterns
Common operations found in migrations include:
1.  **Adding Columns**: `ALTER TABLE llx_table ADD COLUMN newcol...` [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:9]().
2.  **Type Modification**: Using `MODIFY COLUMN` for MySQL and `ALTER COLUMN ... TYPE` (often via specialized sequences) for PostgreSQL [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:12-21]().
3.  **Data Repair**: Migrations often include `UPDATE` statements to fix data corruption or normalize values (e.g., fixing signs on multicurrency columns) [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:97-101]().

**Title: Migration Execution Flow**
```mermaid
flowchart LR
    Start(["Upgrade Process"]) --> CheckVersion{"Check Current Version"}
    CheckVersion -->|e.g. 15.0| File16["Load 15.0.0-16.0.0.sql"]
    File16 --> File17["Load 16.0.0-17.0.0.sql"]
    File17 --> Finish(["Schema Up to Date"])

    subgraph "File Processing"
        SQL["SQL Statements"]
        Directives["-- VMYSQL / -- VPGSQL"]
    end
    File16 --- SQL
    SQL --- Directives
```
Sources: [htdocs/install/mysql/migration/15.0.0-16.0.0.sql:1-4](), [htdocs/install/mysql/migration/16.0.0-17.0.0.sql:1-4]()

## PostgreSQL Support

While MySQL is the primary target, Dolibarr maintains compatibility with PostgreSQL through:
1.  **Abstracted SQL**: Avoiding engine-specific syntax in core PHP where possible.
2.  **Compatibility Triggers**: For example, PostgreSQL uses triggers to emulate MySQL's `ON UPDATE CURRENT_TIMESTAMP` behavior (e.g., `update_modified_column_tms()`) [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:40-43]().
3.  **Sequence Management**: PostgreSQL auto-incrementing fields are handled via `CREATE SEQUENCE` and `setval` directives in migration files [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:18-22]().
4.  **Stored Functions**: Specialized functions like `dol_util_rebuild_sequences()` are defined for PostgreSQL maintenance [htdocs/install/pgsql/functions/functions.sql:1](), [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:30]().

## Reference Data (Dictionaries)

The system relies on "dictionary tables" (`llx_c_*`) to provide standardized reference data. These are populated during installation and updated via migrations.

| Table Name | Purpose | Key Fields |
| :--- | :--- | :--- |
| `llx_c_country` | ISO Country codes and labels | `code`, `label`, `eec` [htdocs/install/mysql/data/llx_00_c_country.sql:1]() |
| `llx_c_regions` | Administrative regions | `code_region`, `nom` [htdocs/install/mysql/data/llx_10_c_regions.sql:1]() |
| `llx_c_departements` | States/Provinces | `code_departement`, `nom` [htdocs/install/mysql/data/llx_20_c_departements.sql:1]() |
| `llx_c_tva` | VAT/Tax rates per country | `taux`, `recuperableonly` [htdocs/install/mysql/data/llx_c_tva.sql:1]() |
| `llx_c_currencies` | ISO Currency codes | `code`, `label` [htdocs/install/mysql/migration/15.0.0-16.0.0.sql:77]() |

Sources: [htdocs/install/mysql/migration/13.0.0-14.0.0.sql:75-80](), [htdocs/install/mysql/migration/12.0.0-13.0.0.sql:120-135]()

## Schema Maintenance and Repair

Dolibarr includes a `repair.sql` utility script designed to fix common database issues such as:
*   **Charset/Collation Mismatches**: Converting tables to `utf8_unicode_ci` or `utf8mb4` [htdocs/install/mysql/migration/repair.sql:16-25]().
*   **Orphaned Records**: Deleting entries in child tables where the parent no longer exists (e.g., `llx_user_rights` without a valid `fk_user`) [htdocs/install/mysql/migration/repair.sql:105-107]().
*   **Corrupted Dates**: Cleaning up "zero dates" (0000-00-00) which are invalid in modern SQL modes [htdocs/install/mysql/migration/repair.sql:52-60]().
*   **Constraint Cleanup**: Removing legacy foreign keys that interfere with modern business logic [htdocs/install/mysql/migration/repair.sql:81-84]().

Sources: [htdocs/install/mysql/migration/repair.sql:1-110]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-cache-clean-pr.yml](.github/workflows/ci-cache-clean-pr.yml)
- [.github/workflows/ci-on-pull_request.yml](.github/workflows/ci-on-pull_request.yml)
- [.github/workflows/ci-on-push.yml](.github/workflows/ci-on-push.yml)
- [.github/workflows/ci-phpstan_baseline.yml](.github/workflows/ci-phpstan_baseline.yml)
- [.github/workflows/ci-stale-issues-safe.yml](.github/workflows/ci-stale-issues-safe.yml)
- [.github/workflows/gh-travis.yml.disabled](.github/workflows/gh-travis.yml.disabled)
- [.github/workflows/phan.yml](.github/workflows/phan.yml)
- [.github/workflows/phpstan.yml](.github/workflows/phpstan.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/windows-ci.yml](.github/workflows/windows-ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.travis.yml](.travis.yml)
- [dev/build/phpstan/phpstan-baseline.neon](dev/build/phpstan/phpstan-baseline.neon)
- [dev/setup/codesniffer/ruleset.xml](dev/setup/codesniffer/ruleset.xml)
- [dev/tools/codespell/addCodespellIgnores.sh](dev/tools/codespell/addCodespellIgnores.sh)
- [dev/tools/codespell/codespell-dict.txt](dev/tools/codespell/codespell-dict.txt)
- [dev/tools/codespell/codespell-ignore.txt](dev/tools/codespell/codespell-ignore.txt)
- [dev/tools/codespell/codespell-lines-ignore.txt](dev/tools/codespell/codespell-lines-ignore.txt)
- [htdocs/api/class/api_documents.class.php](htdocs/api/class/api_documents.class.php)
- [htdocs/compta/paiement/class/cpaiement.class.php](htdocs/compta/paiement/class/cpaiement.class.php)
- [htdocs/compta/sociales/class/cchargesociales.class.php](htdocs/compta/sociales/class/cchargesociales.class.php)
- [htdocs/core/class/commondict.class.php](htdocs/core/class/commondict.class.php)
- [htdocs/core/class/cregion.class.php](htdocs/core/class/cregion.class.php)
- [htdocs/core/class/link.class.php](htdocs/core/class/link.class.php)
- [htdocs/core/db/Database.interface.php](htdocs/core/db/Database.interface.php)
- [htdocs/core/db/DoliDB.class.php](htdocs/core/db/DoliDB.class.php)
- [htdocs/core/db/mysqli.class.php](htdocs/core/db/mysqli.class.php)
- [htdocs/core/db/pgsql.class.php](htdocs/core/db/pgsql.class.php)
- [htdocs/core/db/sqlite3.class.php](htdocs/core/db/sqlite3.class.php)
- [htdocs/core/lib/date.lib.php](htdocs/core/lib/date.lib.php)
- [htdocs/core/lib/geturl.lib.php](htdocs/core/lib/geturl.lib.php)
- [htdocs/core/lib/price.lib.php](htdocs/core/lib/price.lib.php)
- [htdocs/debugbar/class/TraceableDB.php](htdocs/debugbar/class/TraceableDB.php)
- [htdocs/install/pgsql/.sqlfluff](htdocs/install/pgsql/.sqlfluff)
- [htdocs/install/sqlite3/.sqlfluff](htdocs/install/sqlite3/.sqlfluff)
- [pyproject.toml](pyproject.toml)
- [test/phpunit/AccountingAccountTest.php](test/phpunit/AccountingAccountTest.php)
- [test/phpunit/ActionCommTest.php](test/phpunit/ActionCommTest.php)
- [test/phpunit/AdherentTest.php](test/phpunit/AdherentTest.php)
- [test/phpunit/AdminLibTest.php](test/phpunit/AdminLibTest.php)
- [test/phpunit/AllTests.php](test/phpunit/AllTests.php)
- [test/phpunit/BankAccountTest.php](test/phpunit/BankAccountTest.php)
- [test/phpunit/BlockedLogAndLNETest.php](test/phpunit/BlockedLogAndLNETest.php)
- [test/phpunit/BuildDocTest.php](test/phpunit/BuildDocTest.php)
- [test/phpunit/CodingPhpTest.php](test/phpunit/CodingPhpTest.php)
- [test/phpunit/CommandeFournisseurTest.php](test/phpunit/CommandeFournisseurTest.php)
- [test/phpunit/CommandeTest.php](test/phpunit/CommandeTest.php)
- [test/phpunit/CommonClassTest.class.php](test/phpunit/CommonClassTest.class.php)
- [test/phpunit/CompanyLibTest.php](test/phpunit/CompanyLibTest.php)
- [test/phpunit/ContratTest.php](test/phpunit/ContratTest.php)
- [test/phpunit/CoreTest.php](test/phpunit/CoreTest.php)
- [test/phpunit/DateLibTest.php](test/phpunit/DateLibTest.php)
- [test/phpunit/DoliDBTest.php](test/phpunit/DoliDBTest.php)
- [test/phpunit/EntrepotTest.php](test/phpunit/EntrepotTest.php)
- [test/phpunit/ExampleTest.php](test/phpunit/ExampleTest.php)
- [test/phpunit/ExpeditionTest.php](test/phpunit/ExpeditionTest.php)
- [test/phpunit/ExpenseReportTest.php](test/phpunit/ExpenseReportTest.php)
- [test/phpunit/FactureFournisseurTest.php](test/phpunit/FactureFournisseurTest.php)
- [test/phpunit/FactureRecTest.php](test/phpunit/FactureRecTest.php)
- [test/phpunit/FactureTest.php](test/phpunit/FactureTest.php)
- [test/phpunit/FichinterTest.php](test/phpunit/FichinterTest.php)
- [test/phpunit/FilesLibTest.php](test/phpunit/FilesLibTest.php)
- [test/phpunit/FunctionsLibTest.php](test/phpunit/FunctionsLibTest.php)
- [test/phpunit/GetUrlLibTest.php](test/phpunit/GetUrlLibTest.php)
- [test/phpunit/ImagesLibTest.php](test/phpunit/ImagesLibTest.php)
- [test/phpunit/LangTest.php](test/phpunit/LangTest.php)
- [test/phpunit/MarginsLibTest.php](test/phpunit/MarginsLibTest.php)
- [test/phpunit/ModulesTest.php](test/phpunit/ModulesTest.php)
- [test/phpunit/MouvementStockTest.php](test/phpunit/MouvementStockTest.php)
- [test/phpunit/NumberingModulesTest.php](test/phpunit/NumberingModulesTest.php)
- [test/phpunit/PaypalTest.php](test/phpunit/PaypalTest.php)
- [test/phpunit/PdfDocTest.php](test/phpunit/PdfDocTest.php)
- [test/phpunit/PgsqlTest.php](test/phpunit/PgsqlTest.php)
- [test/phpunit/PricesTest.php](test/phpunit/PricesTest.php)
- [test/phpunit/ProductTest.php](test/phpunit/ProductTest.php)
- [test/phpunit/PropalTest.php](test/phpunit/PropalTest.php)
- [test/phpunit/ReceptionTest.php](test/phpunit/ReceptionTest.php)
- [test/phpunit/RestAPIContactTest.php](test/phpunit/RestAPIContactTest.php)
- [test/phpunit/RestAPIDocumentTest.php](test/phpunit/RestAPIDocumentTest.php)
- [test/phpunit/RestAPIUserTest.php](test/phpunit/RestAPIUserTest.php)
- [test/phpunit/SecurityGETPOSTTest.php](test/phpunit/SecurityGETPOSTTest.php)
- [test/phpunit/SecurityLoginTest.php](test/phpunit/SecurityLoginTest.php)
- [test/phpunit/SocieteTest.php](test/phpunit/SocieteTest.php)
- [test/phpunit/StripeTest.php](test/phpunit/StripeTest.php)
- [test/phpunit/SupplierProposalTest.php](test/phpunit/SupplierProposalTest.php)
- [test/phpunit/TicketTest.php](test/phpunit/TicketTest.php)
- [test/phpunit/UserGroupTest.php](test/phpunit/UserGroupTest.php)
- [test/phpunit/UserTest.php](test/phpunit/UserTest.php)
- [test/phpunit/UtilsTest.php](test/phpunit/UtilsTest.php)

</details>



Testing and Quality Assurance (QA) in Dolibarr is managed through a multi-layered approach involving automated unit/integration testing, static analysis, and strict code style enforcement. The infrastructure is designed to support both local development via `pre-commit` hooks and continuous integration (CI) through GitHub Actions and Travis CI.

## PHPUnit Test Suite Structure

Dolibarr uses **PHPUnit** for its automated testing suite. The tests are located in the `test/phpunit/` directory and are organized by functional area.

### Core Test Classes
Most tests inherit from a common base to ensure the Dolibarr environment (database, configurations, and languages) is correctly bootstrapped.

*   **CommonClassTest**: The base class for most PHPUnit tests in Dolibarr. It handles the setup of global variables like `$db`, `$conf`, and `$user` `[test/phpunit/CommonClassTest.class.php:1-100]()`.
*   **FunctionsLibTest**: Validates core utility functions from `htdocs/core/lib/functions.lib.php`. It includes tests for SQL filter forging and criteria parsing `[test/phpunit/FunctionsLibTest.php:81-224]()`.
*   **CodingPhpTest**: A specialized test that scans the codebase for anti-patterns, such as using `$db->` inside class files instead of `$this->db->`, or direct access to global configuration when a helper function should be used `[test/phpunit/CodingPhpTest.php:83-190]()`.

### Database and Library Testing
*   **DoliDBTest**: Validates the database abstraction layer (`DoliDB`). It ensures that drivers for `mysqli`, `pgsql`, and `sqlite3` behave consistently for standard operations like `ifsql()` or `idate()` `[htdocs/core/db/DoliDB.class.php:33-165]()`.
*   **DateLibTest**: Tests date manipulation logic found in `htdocs/core/lib/date.lib.php`, including timezone offsets and duration additions `[htdocs/core/lib/date.lib.php:31-206]()`.

### Business Logic and API Testing
*   **Entity Tests**: Classes like `FactureTest`, `SocieteTest`, and `UserTest` validate CRUD operations and status transitions for business objects.
*   **REST API Tests**: Tests located in `test/phpunit/RestAPI...Test.php` use the Restler framework to verify API endpoints, including document downloads and object creation `[htdocs/api/class/api_documents.class.php:40-141]()`.

**Code Entity Mapping: PHPUnit Bootstrap**

```mermaid
graph TD
    subgraph "PHPUnit Execution"
        A["phpunit command"] --> B["AllTests.php"]
        B --> C["CommonClassTest::setUpBeforeClass()"]
    end

    subgraph "Dolibarr Environment"
        C --> D["master.inc.php"]
        D --> E["$db (DoliDB)"]
        D --> F["$conf (Conf)"]
        D --> G["$user (User)"]
    end

    subgraph "Test Suites"
        B --> H["FunctionsLibTest.php"]
        B --> I["SocieteTest.php"]
        B --> J["CodingPhpTest.php"]
    end
```
Sources: `[test/phpunit/FunctionsLibTest.php:30-81]()`, `[test/phpunit/CommonClassTest.class.php:1-50]()`, `[test/phpunit/CodingPhpTest.php:23-40]()`

## Static Analysis

Dolibarr employs multiple static analysis tools to detect bugs without code execution.

### PHPStan
PHPStan is used to find type mismatches and unreachable code. The project maintains a `phpstan-baseline.neon` file to manage existing technical debt while preventing new issues `[dev/build/phpstan/phpstan-baseline.neon:1-100]()`.

### Phan
Phan provides deep analysis, particularly for checking compatibility and identifying unused variables. It is configured via `.github/workflows/phan.yml`.

### Codespell
To maintain documentation and comment quality, `codespell` is used to catch common typos, with a custom dictionary and ignore list maintained in `dev/tools/codespell/` `[dev/tools/codespell/codespell-dict.txt:1-50]()`.

## CI/CD Workflows

Continuous Integration is primarily handled via **GitHub Actions**, with legacy support for **Travis CI**.

### GitHub Actions
Workflows are defined in `.github/workflows/` and trigger on push or pull request:
*   **ci-on-push.yml**: Runs the main PHPUnit suite across different PHP versions.
*   **phpstan.yml / phan.yml**: Execute static analysis.
*   **pre-commit.yml**: Runs the same checks as the local pre-commit hook to ensure server-side compliance `[.github/workflows/pre-commit.yml:1-50]()`.

### Travis CI
The `.travis.yml` configuration manages a matrix of PHP versions (7.2 to 8.4) and database backends (MySQL/MariaDB and PostgreSQL) `[.travis.yml:37-60]()`. It automates the installation of system dependencies like `pgloader` and `memcached` `[.travis.yml:17-25]()`.

**Data Flow: CI Pipeline**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as GitHub Repo
    participant GHA as GitHub Actions
    participant PHPUnit as PHPUnit Suite
    participant Static as Static Analysis (PHPStan/Phan)

    Dev->>Git: git push
    Git->>GHA: Trigger Workflows
    par Run Tests
        GHA->>PHPUnit: Run Unit Tests (MySQL/PostgreSQL)
    and Run Analysis
        GHA->>Static: Check Types & Syntax
    end
    PHPUnit-->>GHA: Result (Success/Fail)
    Static-->>GHA: Result (Success/Fail)
    GHA-->>Git: Update PR Status
```
Sources: `[.github/workflows/ci-on-push.yml:1-30]()`, `[.travis.yml:41-60]()`

## Code Style and Enforcement

Dolibarr enforces a strict coding standard based on a customized version of the PSR rules, managed via **PHP_CodeSniffer**.

### PHP_CodeSniffer (phpcs)
The project uses a custom `ruleset.xml` located in `dev/setup/codesniffer/`. Key enforcements include:
*   **Indentation**: Tabs are used for indentation with a width of 4 `[dev/setup/codesniffer/ruleset.xml:5-6]()`.
*   **Forbidden Functions**: Discourages the use of legacy or dangerous PHP functions `[dev/setup/codesniffer/ruleset.xml:186-187]()`.
*   **Dolibarr Specific Rules**: Includes custom sniffs like `CheckIsModEnabledArgument` to ensure module checks are performed correctly `[dev/setup/codesniffer/ruleset.xml:26-28]()`.

### Pre-commit Hooks
The `.pre-commit-config.yaml` file defines the local checks developers should run before committing code `[.pre-commit-config.yaml:1-20]()`:
1.  **php-lint**: Checks for syntax errors.
2.  **php-cbf**: Automatically fixes simple style violations.
3.  **check-yaml / check-json**: Validates configuration files.
4.  **gitleaks**: Scans for hardcoded secrets `[.pre-commit-config.yaml:62-65]()`.

### Code Style Summary Table

| Category | Tool | Configuration File |
| :--- | :--- | :--- |
| **Linting** | PHP Parallel Lint | `.travis.yml` |
| **Code Style** | PHP_CodeSniffer | `dev/setup/codesniffer/ruleset.xml` |
| **Static Analysis** | PHPStan | `dev/build/phpstan/phpstan-baseline.neon` |
| **Git Hygiene** | Pre-commit | `.pre-commit-config.yaml` |
| **Spell Check** | Codespell | `pyproject.toml` |

Sources: `[dev/setup/codesniffer/ruleset.xml:1-50]()`, `[.pre-commit-config.yaml:136-170]()`, `[.travis.yml:165-180]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/card.php](htdocs/adherents/card.php)
- [htdocs/adherents/class/adherent.class.php](htdocs/adherents/class/adherent.class.php)
- [htdocs/adherents/class/adherent_type.class.php](htdocs/adherents/class/adherent_type.class.php)
- [htdocs/adherents/class/subscription.class.php](htdocs/adherents/class/subscription.class.php)
- [htdocs/adherents/list.php](htdocs/adherents/list.php)
- [htdocs/adherents/subscription.php](htdocs/adherents/subscription.php)
- [htdocs/adherents/subscription/card.php](htdocs/adherents/subscription/card.php)
- [htdocs/adherents/subscription/list.php](htdocs/adherents/subscription/list.php)
- [htdocs/adherents/type.php](htdocs/adherents/type.php)
- [htdocs/adherents/type_translation.php](htdocs/adherents/type_translation.php)
- [htdocs/admin/notification.php](htdocs/admin/notification.php)
- [htdocs/api/admin/token_list.php](htdocs/api/admin/token_list.php)
- [htdocs/bookmarks/bookmarks.lib.php](htdocs/bookmarks/bookmarks.lib.php)
- [htdocs/comm/propal/card.php](htdocs/comm/propal/card.php)
- [htdocs/comm/propal/class/propal.class.php](htdocs/comm/propal/class/propal.class.php)
- [htdocs/comm/propal/class/propaleligne.class.php](htdocs/comm/propal/class/propaleligne.class.php)
- [htdocs/commande/card.php](htdocs/commande/card.php)
- [htdocs/commande/class/commande.class.php](htdocs/commande/class/commande.class.php)
- [htdocs/commande/class/orderline.class.php](htdocs/commande/class/orderline.class.php)
- [htdocs/compta/facture/card-rec.php](htdocs/compta/facture/card-rec.php)
- [htdocs/compta/facture/card.php](htdocs/compta/facture/card.php)
- [htdocs/compta/facture/class/facture-rec.class.php](htdocs/compta/facture/class/facture-rec.class.php)
- [htdocs/compta/facture/class/facture.class.php](htdocs/compta/facture/class/facture.class.php)
- [htdocs/compta/facture/class/factureligne.class.php](htdocs/compta/facture/class/factureligne.class.php)
- [htdocs/compta/facture/invoicetemplate_list.php](htdocs/compta/facture/invoicetemplate_list.php)
- [htdocs/contact/card.php](htdocs/contact/card.php)
- [htdocs/contact/class/contact.class.php](htdocs/contact/class/contact.class.php)
- [htdocs/contrat/card.php](htdocs/contrat/card.php)
- [htdocs/contrat/class/contrat.class.php](htdocs/contrat/class/contrat.class.php)
- [htdocs/core/class/commonobject.class.php](htdocs/core/class/commonobject.class.php)
- [htdocs/core/class/html.form.class.php](htdocs/core/class/html.form.class.php)
- [htdocs/core/class/notify.class.php](htdocs/core/class/notify.class.php)
- [htdocs/core/lib/api.lib.php](htdocs/core/lib/api.lib.php)
- [htdocs/core/lib/functions.lib.php](htdocs/core/lib/functions.lib.php)
- [htdocs/core/lib/functionsnumtoword.lib.php](htdocs/core/lib/functionsnumtoword.lib.php)
- [htdocs/core/lib/sendings.lib.php](htdocs/core/lib/sendings.lib.php)
- [htdocs/core/tpl/apitoken_list.tpl.php](htdocs/core/tpl/apitoken_list.tpl.php)
- [htdocs/delivery/card.php](htdocs/delivery/card.php)
- [htdocs/delivery/class/delivery.class.php](htdocs/delivery/class/delivery.class.php)
- [htdocs/expedition/card.php](htdocs/expedition/card.php)
- [htdocs/expedition/class/expedition.class.php](htdocs/expedition/class/expedition.class.php)
- [htdocs/expedition/shipment.php](htdocs/expedition/shipment.php)
- [htdocs/fichinter/card.php](htdocs/fichinter/card.php)
- [htdocs/fichinter/class/fichinter.class.php](htdocs/fichinter/class/fichinter.class.php)
- [htdocs/fourn/class/fournisseur.commande.class.php](htdocs/fourn/class/fournisseur.commande.class.php)
- [htdocs/fourn/class/fournisseur.commande.dispatch.class.php](htdocs/fourn/class/fournisseur.commande.dispatch.class.php)
- [htdocs/fourn/class/fournisseur.facture-rec.class.php](htdocs/fourn/class/fournisseur.facture-rec.class.php)
- [htdocs/fourn/class/fournisseur.facture.class.php](htdocs/fourn/class/fournisseur.facture.class.php)
- [htdocs/fourn/class/fournisseur.product.class.php](htdocs/fourn/class/fournisseur.product.class.php)
- [htdocs/fourn/commande/card.php](htdocs/fourn/commande/card.php)
- [htdocs/fourn/facture/card-rec.php](htdocs/fourn/facture/card-rec.php)
- [htdocs/fourn/facture/card.php](htdocs/fourn/facture/card.php)
- [htdocs/fourn/facture/list-rec.php](htdocs/fourn/facture/list-rec.php)
- [htdocs/langs/en_US/admin.lang](htdocs/langs/en_US/admin.lang)
- [htdocs/langs/en_US/bills.lang](htdocs/langs/en_US/bills.lang)
- [htdocs/langs/en_US/companies.lang](htdocs/langs/en_US/companies.lang)
- [htdocs/langs/en_US/errors.lang](htdocs/langs/en_US/errors.lang)
- [htdocs/langs/en_US/main.lang](htdocs/langs/en_US/main.lang)
- [htdocs/langs/en_US/members.lang](htdocs/langs/en_US/members.lang)
- [htdocs/langs/en_US/other.lang](htdocs/langs/en_US/other.lang)
- [htdocs/langs/en_US/products.lang](htdocs/langs/en_US/products.lang)
- [htdocs/langs/en_US/users.lang](htdocs/langs/en_US/users.lang)
- [htdocs/langs/fr_FR/accountancy.lang](htdocs/langs/fr_FR/accountancy.lang)
- [htdocs/langs/fr_FR/admin.lang](htdocs/langs/fr_FR/admin.lang)
- [htdocs/langs/fr_FR/banks.lang](htdocs/langs/fr_FR/banks.lang)
- [htdocs/langs/fr_FR/bills.lang](htdocs/langs/fr_FR/bills.lang)
- [htdocs/langs/fr_FR/blockedlog.lang](htdocs/langs/fr_FR/blockedlog.lang)
- [htdocs/langs/fr_FR/cashdesk.lang](htdocs/langs/fr_FR/cashdesk.lang)
- [htdocs/langs/fr_FR/companies.lang](htdocs/langs/fr_FR/companies.lang)
- [htdocs/langs/fr_FR/compta.lang](htdocs/langs/fr_FR/compta.lang)
- [htdocs/langs/fr_FR/errors.lang](htdocs/langs/fr_FR/errors.lang)
- [htdocs/langs/fr_FR/mails.lang](htdocs/langs/fr_FR/mails.lang)
- [htdocs/langs/fr_FR/main.lang](htdocs/langs/fr_FR/main.lang)
- [htdocs/langs/fr_FR/members.lang](htdocs/langs/fr_FR/members.lang)
- [htdocs/langs/fr_FR/modulebuilder.lang](htdocs/langs/fr_FR/modulebuilder.lang)
- [htdocs/langs/fr_FR/other.lang](htdocs/langs/fr_FR/other.lang)
- [htdocs/langs/fr_FR/products.lang](htdocs/langs/fr_FR/products.lang)
- [htdocs/langs/fr_FR/users.lang](htdocs/langs/fr_FR/users.lang)
- [htdocs/langs/fr_FR/website.lang](htdocs/langs/fr_FR/website.lang)
- [htdocs/main.inc.php](htdocs/main.inc.php)
- [htdocs/product/admin/product.php](htdocs/product/admin/product.php)
- [htdocs/product/card.php](htdocs/product/card.php)
- [htdocs/product/class/product.class.php](htdocs/product/class/product.class.php)
- [htdocs/product/class/productbatch.class.php](htdocs/product/class/productbatch.class.php)
- [htdocs/product/class/productcustomerprice.class.php](htdocs/product/class/productcustomerprice.class.php)
- [htdocs/product/class/propalmergepdfproduct.class.php](htdocs/product/class/propalmergepdfproduct.class.php)
- [htdocs/product/dynamic_price/class/price_expression.class.php](htdocs/product/dynamic_price/class/price_expression.class.php)
- [htdocs/product/dynamic_price/class/price_global_variable.class.php](htdocs/product/dynamic_price/class/price_global_variable.class.php)
- [htdocs/product/dynamic_price/class/price_global_variable_updater.class.php](htdocs/product/dynamic_price/class/price_global_variable_updater.class.php)
- [htdocs/product/price.php](htdocs/product/price.php)
- [htdocs/product/price_suppliers.php](htdocs/product/price_suppliers.php)
- [htdocs/product/stock/class/productstockentrepot.class.php](htdocs/product/stock/class/productstockentrepot.class.php)
- [htdocs/reception/card.php](htdocs/reception/card.php)
- [htdocs/reception/class/reception.class.php](htdocs/reception/class/reception.class.php)
- [htdocs/reception/class/receptionlinebatch.class.php](htdocs/reception/class/receptionlinebatch.class.php)
- [htdocs/reception/list.php](htdocs/reception/list.php)
- [htdocs/societe/card.php](htdocs/societe/card.php)
- [htdocs/societe/class/societe.class.php](htdocs/societe/class/societe.class.php)
- [htdocs/societe/price.php](htdocs/societe/price.php)
- [htdocs/supplier_proposal/card.php](htdocs/supplier_proposal/card.php)
- [htdocs/supplier_proposal/class/supplier_proposal.class.php](htdocs/supplier_proposal/class/supplier_proposal.class.php)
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
- [htdocs/user/api_token/card.php](htdocs/user/api_token/card.php)
- [htdocs/user/api_token/list.php](htdocs/user/api_token/list.php)
- [htdocs/user/card.php](htdocs/user/card.php)
- [htdocs/user/class/user.class.php](htdocs/user/class/user.class.php)
- [htdocs/user/credentials.php](htdocs/user/credentials.php)
- [test/phpunit/.gitignore](test/phpunit/.gitignore)
- [test/phpunit/SecurityTest.php](test/phpunit/SecurityTest.php)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Dolibarr ERP/CRM. It serves as a technical reference for onboarding engineers to bridge the gap between business terminology and the underlying PHP implementation.

---

## Core System Terms

### $conf
The global configuration object. It is instantiated during the bootstrap process in `master.inc.php` and contains all system-wide settings, module statuses, and database constants.
*   **Implementation:** An instance of the `Conf` class.
*   **Data Flow:** Loaded from the `conf.php` file and the `llx_const` database table.
*   **Key File:** [htdocs/main.inc.php:150-151]()

### $db
The global database handler object. It provides an abstraction layer for SQL queries, supporting both MySQL/MariaDB and PostgreSQL.
*   **Implementation:** An instance of `DoliDB`.
*   **Usage:** Used by nearly every class and page to interact with the persistence layer.
*   **Key File:** [htdocs/main.inc.php:154-155]()

### $langs
The global translation object. It handles localization by loading `.lang` files from the `langs/` directory.
*   **Implementation:** An instance of the `Translate` class.
*   **Key Functions:** `$langs->trans("Key")` to retrieve a translated string.
*   **Key File:** [htdocs/main.inc.php:150-151]()

### $user
The global object representing the currently authenticated user. It contains user properties and permissions (rights).
*   **Implementation:** An instance of the `User` class.
*   **Key Method:** `$user->hasRight('module', 'permission')` to check access.
*   **Definition:** [htdocs/user/class/user.class.php:49-51]()

---

## Business Domain Terms

### Third Party (Societe)
An entity that has a business relationship with the organization. This includes Customers, Prospects, and Suppliers.
*   **Code Entity:** `Societe` class.
*   **Table:** `llx_societe`.
*   **Implementation:** [htdocs/societe/class/societe.class.php:55-57]()

### CommonObject
The abstract base class for all business entities (Invoices, Orders, Products, etc.). It provides standard CRUD methods, trigger handling, and extrafield management.
*   **Implementation:** [htdocs/core/class/commonobject.class.php:54-56]()
*   **Key Properties:** `$element` (the entity name), `$table_element` (database table name), and `$fields` (metadata array).

### ExtraFields
A system allowing administrators to add custom attributes to business objects without modifying the database schema manually.
*   **Implementation:** Handled via the `ExtraFields` class and the `$array_options` property in `CommonObject`.
*   **Data Site:** [htdocs/core/class/commonobject.class.php:152-153]()

### Triggers
An internal event system. When an action occurs on an object (e.g., "Invoice Validated"), the system calls `call_trigger()`, which executes code in module-specific interface files.
*   **Implementation:** Defined in the `CommonTrigger` trait.
*   **Usage:** [htdocs/core/class/commonobject.class.php:57-58]()

---

## Technical Jargon & Patterns

### GETPOST
The standard function for retrieving input data from `$_GET` or `$_POST` arrays. It includes built-in filtering for security (SQL injection and XSS protection).
*   **Syntax:** `GETPOST('paramname', 'type')` where type can be 'int', 'alpha', 'aZ09', etc.
*   **Implementation:** [htdocs/core/lib/functions.lib.php:127-130]() (Reference to common usage in [htdocs/compta/facture/card.php:94-95]())

### Card Page Pattern
A standard UI pattern for displaying and editing a single business record. Usually named `card.php` within the module folder.
*   **Logic Flow:**
    1.  Load environment (`main.inc.php`).
    2.  Check permissions.
    3.  Handle actions (add, update, delete, validate).
    4.  Fetch object data.
    5.  Display tabs and HTML content.
*   **Example:** [htdocs/compta/facture/card.php:39-42]()

### Main vs Master
*   **main.inc.php:** The entry point for GUI pages. It initializes sessions, security (WAF), and the environment. [htdocs/main.inc.php:38-41]()
*   **master.inc.php:** The entry point for all scripts (GUI and CLI). It initializes the core global objects (`$conf`, `$db`, `$langs`, `$user`). [htdocs/main.inc.php:150-151]()

---

## Architecture Diagrams

### From Business Concept to Code Entity
The following diagram maps natural language business terms to their corresponding technical identifiers in the Dolibarr codebase.

**Concept Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["Third Party"]
        B2["Sales Tax / VAT"]
        B3["Customer Invoice"]
        B4["Custom Attributes"]
    end

    subgraph "Code Entity Space"
        C1["Societe class"]
        C2["$langs->trans('VAT')"]
        C3["Facture class"]
        C4["ExtraFields class"]
    end

    B1 -->|Implemented by| C1
    B2 -->|Translated via| C2
    B3 -->|Represented by| C3
    B4 -->|Managed by| C4

    style C1 font-family:monospace
    style C2 font-family:monospace
    style C3 font-family:monospace
    style C4 font-family:monospace
```
**Sources:** [htdocs/societe/class/societe.class.php:55](), [htdocs/compta/facture/class/facture.class.php:66](), [htdocs/core/class/commonobject.class.php:152]()

### Request Lifecycle & Global Objects
This diagram illustrates how a request flows from the browser into the system, initializing the key global objects defined in the glossary.

**Request Flow**
```mermaid
sequenceDiagram
    participant Browser
    participant Page as "facture/card.php"
    participant Main as "main.inc.php"
    participant Master as "master.inc.php"
    participant DB as "DoliDB (Database)"

    Browser->>Page: GET /compta/facture/card.php
    Page->>Main: require "main.inc.php"
    Main->>Main: Check WAF & Sessions
    Main->>Master: require "master.inc.php"
    Master->>DB: New Connection
    Master-->>Master: Init $conf, $db, $langs, $user
    Master->>Main: Objects Ready
    Main->>Page: Environment Initialized
    Page->>Page: GETPOST('id')
    Page->>DB: $object->fetch($id)
    Page-->>Browser: Render HTML
```
**Sources:** [htdocs/main.inc.php:75-150](), [htdocs/compta/facture/card.php:45-100]()

---

## Terminology Reference Table

| Term | Context | Code Reference |
| :--- | :--- | :--- |
| **Element** | Internal ID for an object type | `$object->element` in [htdocs/core/class/commonobject.class.php:108]() |
| **Picto** | Icon name for the entity | `$picto` property in [htdocs/product/class/product.class.php:103]() |
| **Substitution** | Variable replacement in ODT/Mail | `make_substitutions()` in `functions.lib.php` |
| **Canvas** | Alternative UI templates | Module descriptor `canvas` property |
| **Hook** | UI extension point | `HookManager` in [htdocs/main.inc.php:150]() |
| **Entity** | Multicompany isolation ID | `$object->entity` in [htdocs/core/class/commonobject.class.php:77]() |

**Sources:** [htdocs/core/class/commonobject.class.php:77-108](), [htdocs/product/class/product.class.php:103](), [htdocs/main.inc.php:150]()