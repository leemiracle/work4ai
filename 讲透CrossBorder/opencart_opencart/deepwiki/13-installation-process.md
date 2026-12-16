<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 13 Installation Process · fetched 2026-11-17 -->

# Installation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/cron/currency.php](upload/admin/controller/cron/currency.php)
- [upload/admin/controller/event/article.php](upload/admin/controller/event/article.php)
- [upload/admin/controller/event/banner.php](upload/admin/controller/event/banner.php)
- [upload/admin/controller/event/currency.php](upload/admin/controller/event/currency.php)
- [upload/admin/controller/event/language.php](upload/admin/controller/event/language.php)
- [upload/admin/controller/event/setting.php](upload/admin/controller/event/setting.php)
- [upload/install/cli_install.php](upload/install/cli_install.php)
- [upload/install/controller/install/step_2.php](upload/install/controller/install/step_2.php)
- [upload/install/controller/install/step_3.php](upload/install/controller/install/step_3.php)
- [upload/install/controller/install/step_4.php](upload/install/controller/install/step_4.php)
- [upload/install/controller/upgrade/upgrade.php](upload/install/controller/upgrade/upgrade.php)
- [upload/install/controller/upgrade/upgrade_1.php](upload/install/controller/upgrade/upgrade_1.php)
- [upload/install/controller/upgrade/upgrade_2.php](upload/install/controller/upgrade/upgrade_2.php)
- [upload/install/controller/upgrade/upgrade_3.php](upload/install/controller/upgrade/upgrade_3.php)
- [upload/install/controller/upgrade/upgrade_4.php](upload/install/controller/upgrade/upgrade_4.php)
- [upload/install/controller/upgrade/upgrade_5.php](upload/install/controller/upgrade/upgrade_5.php)
- [upload/install/controller/upgrade/upgrade_6.php](upload/install/controller/upgrade/upgrade_6.php)
- [upload/install/controller/upgrade/upgrade_7.php](upload/install/controller/upgrade/upgrade_7.php)
- [upload/install/controller/upgrade/upgrade_8.php](upload/install/controller/upgrade/upgrade_8.php)
- [upload/install/index.php](upload/install/index.php)
- [upload/install/language/en-gb/common/footer.php](upload/install/language/en-gb/common/footer.php)
- [upload/install/language/en-gb/install/step_1.php](upload/install/language/en-gb/install/step_1.php)
- [upload/install/language/en-gb/install/step_2.php](upload/install/language/en-gb/install/step_2.php)
- [upload/install/language/en-gb/install/step_3.php](upload/install/language/en-gb/install/step_3.php)
- [upload/install/language/en-gb/install/step_4.php](upload/install/language/en-gb/install/step_4.php)
- [upload/install/language/en-gb/upgrade/upgrade.php](upload/install/language/en-gb/upgrade/upgrade.php)
- [upload/install/model/install/install.php](upload/install/model/install/install.php)
- [upload/install/opencart-en-gb.sql](upload/install/opencart-en-gb.sql)
- [upload/install/opencart-fr-fr.sql](upload/install/opencart-fr-fr.sql)
- [upload/install/view/stylesheet/bootstrap.css](upload/install/view/stylesheet/bootstrap.css)
- [upload/install/view/stylesheet/stylesheet.css](upload/install/view/stylesheet/stylesheet.css)
- [upload/install/view/template/common/footer.twig](upload/install/view/template/common/footer.twig)
- [upload/install/view/template/common/header.twig](upload/install/view/template/common/header.twig)
- [upload/install/view/template/install/step_1.twig](upload/install/view/template/install/step_1.twig)
- [upload/install/view/template/install/step_2.twig](upload/install/view/template/install/step_2.twig)
- [upload/install/view/template/install/step_3.twig](upload/install/view/template/install/step_3.twig)
- [upload/install/view/template/install/step_4.twig](upload/install/view/template/install/step_4.twig)
- [upload/install/view/template/upgrade/upgrade.twig](upload/install/view/template/upgrade/upgrade.twig)

</details>



This page documents the OpenCart installation and initial setup process, covering both the web-based wizard and the command-line interface (CLI) installer. The installation process validates system requirements, generates the database schema, populates initial data, and creates the `config.php` files required for the application to function.

## Overview of the Installation Process

The installation is managed by a dedicated `Install` application context, separate from the `Catalog` and `Admin` contexts. It uses the same MVC architecture and registry pattern as the core framework.

### Installation Flow Diagram
The following diagram illustrates the transition from the initial request to the completion of the setup.

```mermaid
flowchart TD
    Start["index.php (Root)"] --> CheckConfig{"config.php exists?"}
    CheckConfig -- "No" --> RedirectInstall["Redirect to install/index.php"]
    CheckConfig -- "Yes" --> Boot["Boot Catalog/Admin"]
    
    RedirectInstall --> Step1["Step 1: License (step_1)"]
    Step1 --> Step2["Step 2: Pre-Installation (step_2)"]
    Step2 --> Step3["Step 3: Configuration (step_3)"]
    Step3 --> Step4["Step 4: Finished (step_4)"]
    
    subgraph "Code Entities"
        Step2Controller["Opencart\\Install\\Controller\\Install\\Step2"]
        Step3Controller["Opencart\\Install\\Controller\\Install\\Step3"]
        InstallModel["Opencart\\Install\\Model\\Install\\Install"]
    end
    
    Step2 -.-> Step2Controller
    Step3 -.-> Step3Controller
    Step3Controller --> InstallModel
```
Sources: [upload/install/index.php:15-43]()

## Web-Based Installer Wizard

The web installer is a 4-step process driven by controllers in `upload/install/controller/install/`.

### Step 1: License Agreement
Displays the license terms. The user must accept to proceed to the next route `install/step_2`.

Sources: [upload/install/view/template/install/step_1.twig]()

### Step 2: Pre-Installation Requirements
The `Step2::index()` method performs environment validation. It checks:
- **PHP Version**: Requires PHP 8.0+ [upload/install/controller/install/step_2.php:55]().
- **PHP Settings**: Validates `file_uploads` is ON and `session.auto_start` is OFF [upload/install/controller/install/step_2.php:82-84]().
- **Extensions**: Verifies `mysqli` or `pdo`, `gd`, `curl`, `openssl`, `zip`, `iconv` or `mbstring` [upload/install/controller/install/step_2.php:86-101]().
- **Write Permissions**: Checks if `config.php` and `admin/config.php` are writable [upload/install/controller/install/step_2.php:107-122]().

Sources: [upload/install/controller/install/step_2.php:54-125](), [upload/install/controller/install/step_2.php:142-230]()

### Step 3: Configuration and Execution
This is the core functional step where the database is initialized and the admin user is created.

#### 1. Input Validation
The `Step3::save()` method validates database credentials and administrator details. It attempts to instantiate a `\Opencart\System\Library\DB` object to verify the connection [upload/install/controller/install/step_3.php:117-135]().

#### 2. Database Initialization
The controller calls `model_install_install->database($data)` [upload/install/controller/install/step_3.php:162](). This model:
- Loads the `db_schema` helper [upload/install/model/install/install.php:25]().
- Drops existing tables with the specified prefix [upload/install/model/install/install.php:40-42]().
- Iterates through the schema array from `oc_db_schema()` to execute `CREATE TABLE` statements [upload/install/model/install/install.php:45-79]().
- Executes the `opencart.sql` file (e.g., `opencart-en-gb.sql`) located in the installation directory to seed initial data [upload/install/model/install/install.php:92-115]().
- Creates the primary administrator user in the `user` table [upload/install/model/install/install.php:122-124]().

#### 3. Config Generation
The installer generates two `config.php` files by concatenating strings of PHP `define()` statements and writing them to the filesystem. One for the catalog application [upload/install/controller/install/step_3.php:165-209]() and one for the admin application [upload/install/controller/install/step_3.php:221-269]().

Sources: [upload/install/controller/install/step_3.php:82-162](), [upload/install/model/install/install.php:22-139](), [upload/install/controller/install/step_3.php:165-269]()

### Step 4: Completion
Displays a success message and provides links to the storefront and admin dashboard. It includes a critical security warning to delete the `install/` directory.

Sources: [upload/install/controller/install/step_4.php:14-35]()

## CLI Installer

OpenCart provides `cli_install.php` for automated deployments. It bypasses the web UI but executes the same logic found in the controllers and models.

### CLI Execution Logic
The `CliInstall` class extends the base `Controller` [upload/install/cli_install.php:99](). It parses command line arguments into an `$option` array [upload/install/cli_install.php:154-166]() and performs validation [upload/install/cli_install.php:188-241]().

```mermaid
sequenceDiagram
    participant CLI as cli_install.php
    participant Registry as System\Engine\Registry
    participant Model as Install\Model\Install
    participant DB as System\Library\DB

    CLI->>Registry: set('request', Request) [upload/install/cli_install.php:76]()
    CLI->>CLI: index() [upload/install/cli_install.php:105]()
    CLI->>CLI: install($argv) [upload/install/cli_install.php:120]()
    CLI->>CLI: validateRequirements() [upload/install/cli_install.php:201-241]()
    CLI->>DB: new DB($db_options) [upload/install/cli_install.php:250]()
    CLI->>Model: database($config_data) [upload/install/cli_install.php:280]()
    Model->>DB: query(CREATE TABLE...) [upload/install/model/install/install.php:78]()
    CLI->>CLI: writeConfigFiles() [upload/install/cli_install.php:283-347]()
    CLI-->>CLI: Output "SUCCESS" [upload/install/cli_install.php:350]()
```

### Usage Example
```bash
php install/cli_install.php install --username admin --password password --email info@example.com --http_server http://localhost/ --db_driver mysqli --db_hostname localhost --db_username root --db_database opencart --db_port 3306 --db_prefix oc_
```

Sources: [upload/install/cli_install.php:9-28](), [upload/install/cli_install.php:99-129](), [upload/install/cli_install.php:138-199]()

## Technical Implementation Details

### Database Schema Creation
The system uses a helper-based approach to define the database structure. The `oc_db_schema()` function [upload/system/helper/db_schema.php:3]() returns a multi-dimensional array representing the entire OpenCart table structure.

| Entity | Code Reference |
| :--- | :--- |
| **Schema Definition** | `upload/system/helper/db_schema.php` |
| **Table Creation Loop** | `Opencart\Install\Model\Install\Install::database()` [upload/install/model/install/install.php:45-79]() |
| **Initial Data Seed** | `upload/install/opencart-en-gb.sql` (or other language-specific SQL files like `opencart-fr-fr.sql`) |

Sources: [upload/system/helper/db_schema.php](), [upload/install/model/install/install.php:45-79](), [upload/install/opencart-en-gb.sql](), [upload/install/opencart-fr-fr.sql]()

### Configuration File Template
The installer generates `config.php` with the following key constant groups:
- **APPLICATION**: Defines the context (`Catalog` or `Admin`) [upload/install/controller/install/step_3.php:168]().
- **HTTP**: Defines `HTTP_SERVER` [upload/install/controller/install/step_3.php:171]().
- **DIR**: Defines absolute paths to `DIR_OPENCART`, `DIR_APPLICATION`, `DIR_EXTENSION`, `DIR_IMAGE`, `DIR_SYSTEM`, `DIR_STORAGE`, `DIR_LANGUAGE`, `DIR_TEMPLATE`, `DIR_CONFIG`, `DIR_CACHE`, `DIR_DOWNLOAD`, `DIR_LOGS`, `DIR_SESSION`, `DIR_UPLOAD` [upload/install/controller/install/step_3.php:174-190]().
- **DB**: Defines `DB_DRIVER`, `DB_HOSTNAME`, `DB_USERNAME`, `DB_PASSWORD`, `DB_DATABASE`, `DB_PORT`, `DB_PREFIX`, `DB_SSL_KEY`, `DB_SSL_CERT`, `DB_SSL_CA` [upload/install/controller/install/step_3.php:193-209]().

Sources: [upload/install/controller/install/step_3.php:165-209](), [upload/install/controller/install/step_3.php:221-255]()

### File Permissions and Security
During installation, the system checks for writability of the root directory and configuration files [upload/install/controller/install/step_2.php:107-122](). Post-installation, the `index.php` of both Catalog and Admin will check if `DIR_APPLICATION` is defined; if not, they redirect back to the installer.

Sources: [upload/install/index.php:15-16](), [upload/install/controller/install/step_2.php:107-122]()

---

