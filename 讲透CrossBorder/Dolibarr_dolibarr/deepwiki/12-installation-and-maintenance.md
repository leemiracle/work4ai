<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 12 Installation and Maintenance · fetched 2026-11-17 -->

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

