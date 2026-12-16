<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 2 Core Infrastructure · fetched 2026-11-17 -->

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

