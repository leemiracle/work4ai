<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 11 Installation and Deployment · fetched 2026-11-17 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)
- [packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php)
- [packages/Webkul/Installer/src/Helpers/DatabaseManager.php](packages/Webkul/Installer/src/Helpers/DatabaseManager.php)
- [packages/Webkul/Installer/src/Helpers/EnvironmentManager.php](packages/Webkul/Installer/src/Helpers/EnvironmentManager.php)
- [packages/Webkul/Installer/src/Http/Controllers/InstallerController.php](packages/Webkul/Installer/src/Http/Controllers/InstallerController.php)
- [packages/Webkul/Installer/src/Http/Middleware/CanInstall.php](packages/Webkul/Installer/src/Http/Middleware/CanInstall.php)
- [packages/Webkul/Installer/src/Resources/assets/css/app.css](packages/Webkul/Installer/src/Resources/assets/css/app.css)
- [packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico](packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico)
- [packages/Webkul/Installer/src/Resources/assets/js/app.js](packages/Webkul/Installer/src/Resources/assets/js/app.js)
- [packages/Webkul/Installer/src/Resources/lang/en/app.php](packages/Webkul/Installer/src/Resources/lang/en/app.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php)
- [packages/Webkul/Installer/src/Resources/views/installer/index.blade.php](packages/Webkul/Installer/src/Resources/views/installer/index.blade.php)
- [packages/Webkul/Installer/src/Routes/web.php](packages/Webkul/Installer/src/Routes/web.php)
- [packages/Webkul/Installer/tailwind.config.js](packages/Webkul/Installer/tailwind.config.js)
- [packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php](packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php)
- [packages/Webkul/Installer/tests/InstallerTestCase.php](packages/Webkul/Installer/tests/InstallerTestCase.php)
- [public/index.php](public/index.php)
- [public/themes/installer/default/build/manifest.json](public/themes/installer/default/build/manifest.json)
- [storage/.gitignore](storage/.gitignore)

</details>



This section provides a high-level overview of the installation and deployment processes in Bagisto. It covers the installation wizard, environment configuration, database setup and seeding, and deployment considerations. For detailed technical instructions and code references, see the linked child pages on the Installation Wizard and MagicAI Integration.

---

## Purpose and Scope

The installation and deployment phase is critical to prepare Bagisto for production or development use. It involves:

- Configuring environment settings such as app name, URL, locale, timezone, and database credentials.
- Running database migrations and seeding initial data required for the platform to function.
- Creating administrator user credentials.
- Linking storage directories and optimizing caches for production readiness.

Bagisto offers both web-based and CLI installation methods. Additionally, deployment best practices ensure the environment remains secure and performant after installation.

---

## Installation Wizard

The primary entry point for installation is the Installation Wizard, which can be accessed through a user-friendly web interface or via Artisan CLI commands.

The wizard orchestrates several key steps:

- **Environment File Setup**: It copies `.env.example` to `.env` if missing, then interacts with the user to collect app and database configuration details. This includes app name, URL, timezone, default locale, currency, and DB connection info.
- **Environment Variable Management**: Using the `EnvironmentManager` helper, the gathered values are written and updated in the `.env` file. Temporary application configuration is reloaded for immediate availability.
- **Database Migration**: The database is prepared with schema migrations using Laravel's migration commands. The database is wiped clean before fresh migration to ensure consistency, especially when table prefixes are used.
- **Database Seeding**: Basic platform data is seeded using the `DatabaseManager` helper. This includes locales, currencies, channels, and default CMS pages essential for a kickstart.
- **Admin User**: The installation optionally creates an administrator user with credentials prompted from the user or uses default values.
- **Storage Linking and Cache Optimization**: Creates symbolic links for storage and runs cache clearing and optimization commands to complete the setup.

The web installer is implemented by the `InstallerController` serving views and API endpoints. It works together with the `Installer` console command which can perform similar operations in CLI mode with optional interactive prompts.

Middleware like `CanInstall` protects installation routes, redirecting users appropriately if the application is already installed or not yet installed.

For more details on the web and CLI installer implementations, environment handling, and database management, see [Installation Wizard](#11.1).

### Installer Components Overview

```mermaid
flowchart TD
    A["User"]
    subgraph InstallerWeb
        B["InstallerController"]
        C["EnvironmentManager"]
        D["DatabaseManager"]
        E["Views & Vue Frontend"]
    end

    subgraph InstallerCLI
        F["Installer Command (bagisto:install)"]
        C
        D
    end

    A -->|HTTP Requests| B
    B -->|API Calls| C
    B -->|API Calls| D
    B --> E
    A -->|CLI| F
    F --> C
    F --> D

    style InstallerWeb stroke-width:1px,stroke-dasharray: 5 5;
    style InstallerCLI stroke-width:1px,stroke-dasharray: 5 5;

```

Sources:  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:12-165`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:20-234`  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`  
- `packages/Webkul/Installer/src/Http/Middleware/CanInstall.php:3-61`  

---

## Environment Setup

Bagisto relies on Laravel's standard `.env` environment file to store configuration parameters at install time. The installer handles creation and updating of the `.env` file.

Key environment variables configured include:

| Variable         | Purpose                                 |
|------------------|-----------------------------------------|
| `APP_NAME`       | Name of the application/store           |
| `APP_URL`        | Base URL for the application             |
| `APP_TIMEZONE`   | Application timezone                     |
| `APP_LOCALE`     | Default language locale                  |
| `APP_CURRENCY`   | Default currency for pricing            |
| `DB_CONNECTION`  | Database driver (e.g., mysql)            |
| `DB_HOST`        | Database host                           |
| `DB_PORT`        | Database port                           |
| `DB_DATABASE`    | Database name                           |
| `DB_USERNAME`    | Database username                       |
| `DB_PASSWORD`    | Database password                       |

The `EnvironmentManager` class manages reading, updating, and generating this `.env` file, automatically reloading Laravel's config cache and database connections for immediate use during installation steps.

Sources:  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:20-234`

---

## Database Migration and Seeding

The installation process requires the database schema to be migrated to the latest structure, and data seeded for core functionality.

### Migration

- The `db:wipe` command is called first to clear all tables, ensuring a clean slate especially when table prefixes are used.
- Then `migrate:fresh` is executed to apply all migrations.

### Seeding

Using `DatabaseManager::seed()`, the system seeds initial data such as:

- Currencies, locales, and channels.
- CMS pages like About Us, Contact, Terms and Conditions, and Policies.
- Basic product and attribute data required for initial operations.

Optionally, sample products can be seeded later for demonstration.

### Admin User Creation

After migration and seeding, the installer can create an admin user in the `admins` table. It accepts user-provided credentials or falls back to default values (`name=Admin`, `email=admin@example.com`, `password=admin123`).

Sources:  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:180-234`  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:40-165`

---

## Deployment Considerations

After installation, several considerations ensure Bagisto runs efficiently and securely:

- **Storage Link**: The `storage:link` Artisan command creates symbolic links between the storage and public directories for accessing uploaded files.
- **Cache Clear and Optimize**: `optimize:clear` cleans up any cached configuration, routes, and compiled files to avoid stale state issues.
- **Installation Lock**: A file named `installed` is placed in storage to prevent re-running the installation unless intentionally removed.
- **Middleware Protection**: Middleware `CanInstall` guards installation URLs; redirects users to shop or installer depending on install state.
- **Environment Security**: The `.env` file should have correct permissions so it's not publicly accessible.
- **GitHub Star Prompt**: Installer optionally prompts users to star the Bagisto repo on GitHub for community support (can be skipped).

---

## System Interaction Diagram: Installation Flow and Code Entities

```mermaid
flowchart TD
    InstallerUser["User"]
    WebRoutes["Route: installer.index, installer.run_migration, ..."]
    Middleware["Middleware: CanInstall"]
    InstallerCtrl["InstallerController"]
    EnvManager["EnvironmentManager"]
    DbManager["DatabaseManager"]
    LaravelArtisan["Artisan Commands<br/>(migrate, storage:link, optimize:clear)"]
    Views["View: installer::installer.index<br>Vue frontend app.js"]

    InstallerUser --> WebRoutes
    WebRoutes --> Middleware
    Middleware --> InstallerCtrl
    InstallerCtrl --> EnvManager
    InstallerCtrl --> DbManager
    InstallerCtrl --> Views
    EnvManager --> LaravelArtisan
    DbManager --> LaravelArtisan
```

This diagram bridges natural language interaction — the user accessing installation pages and APIs — with key code classes and routes:

- `InstallerController` orchestrates web requests.
- `EnvironmentManager` handles `.env` management.
- `DatabaseManager` controls migrations and seeding.
- Middleware guards routes based on installed status.

Sources:  
- `packages/Webkul/Installer/src/Routes/web.php:3-31`  
- `packages/Webkul/Installer/src/Http/Middleware/CanInstall.php:3-61`  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:12-165`  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`

---

## Related Topics

- For an in-depth guide on interacting with the installation wizard via web UI and CLI, managing environment variables, running migrations and seeders, and creating admin user accounts, see the **[Installation Wizard](#11.1)** page.
- To learn about integrating MagicAI capabilities into installation success messages and admin forms, see the **[MagicAI Integration](#11.2)** page.

---

This concludes the high-level overview of the Bagisto installation and deployment lifecycle. Proper execution of these steps ensures a fully functional platform ready for customization and scaling. For detailed implementation and configuration, refer to the child pages as linked above.

---

