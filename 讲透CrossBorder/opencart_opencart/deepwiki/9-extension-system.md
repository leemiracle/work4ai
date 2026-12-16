<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 9 Extension System · fetched 2026-11-17 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/extension/analytics.php](upload/admin/controller/extension/analytics.php)
- [upload/admin/controller/extension/captcha.php](upload/admin/controller/extension/captcha.php)
- [upload/admin/controller/extension/currency.php](upload/admin/controller/extension/currency.php)
- [upload/admin/controller/extension/dashboard.php](upload/admin/controller/extension/dashboard.php)
- [upload/admin/controller/extension/feed.php](upload/admin/controller/extension/feed.php)
- [upload/admin/controller/extension/fraud.php](upload/admin/controller/extension/fraud.php)
- [upload/admin/controller/extension/module.php](upload/admin/controller/extension/module.php)
- [upload/admin/controller/extension/payment.php](upload/admin/controller/extension/payment.php)
- [upload/admin/controller/extension/report.php](upload/admin/controller/extension/report.php)
- [upload/admin/controller/extension/shipping.php](upload/admin/controller/extension/shipping.php)
- [upload/admin/controller/extension/theme.php](upload/admin/controller/extension/theme.php)
- [upload/admin/controller/extension/total.php](upload/admin/controller/extension/total.php)
- [upload/admin/controller/marketplace/api.php](upload/admin/controller/marketplace/api.php)
- [upload/admin/controller/marketplace/installer.php](upload/admin/controller/marketplace/installer.php)
- [upload/admin/controller/marketplace/marketplace.php](upload/admin/controller/marketplace/marketplace.php)
- [upload/admin/controller/startup/extension.php](upload/admin/controller/startup/extension.php)
- [upload/admin/language/en-gb/marketplace/api.php](upload/admin/language/en-gb/marketplace/api.php)
- [upload/admin/language/en-gb/marketplace/installer.php](upload/admin/language/en-gb/marketplace/installer.php)
- [upload/admin/language/en-gb/marketplace/marketplace.php](upload/admin/language/en-gb/marketplace/marketplace.php)
- [upload/admin/model/setting/extension.php](upload/admin/model/setting/extension.php)
- [upload/admin/view/template/marketplace/api.twig](upload/admin/view/template/marketplace/api.twig)
- [upload/admin/view/template/marketplace/installer.twig](upload/admin/view/template/marketplace/installer.twig)
- [upload/admin/view/template/marketplace/installer_extension.twig](upload/admin/view/template/marketplace/installer_extension.twig)
- [upload/admin/view/template/marketplace/marketplace_comment.twig](upload/admin/view/template/marketplace/marketplace_comment.twig)
- [upload/admin/view/template/marketplace/marketplace_info.twig](upload/admin/view/template/marketplace/marketplace_info.twig)
- [upload/admin/view/template/marketplace/marketplace_list.twig](upload/admin/view/template/marketplace/marketplace_list.twig)
- [upload/catalog/controller/startup/extension.php](upload/catalog/controller/startup/extension.php)
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip](upload/system/storage/marketplace/oc_language_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip](upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip](upload/system/storage/marketplace/oc_payment_example.ocmod.zip)
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip](upload/system/storage/marketplace/oc_theme_example.ocmod.zip)
- [upload/system/storage/marketplace/opencart.ocmod.zip](upload/system/storage/marketplace/opencart.ocmod.zip)

</details>



The Extension System in OpenCart provides a framework for extending core functionality without modifying base code. This system enables store owners to add new features, payment gateways, shipping methods, themes, and other enhancements through a standardized installation and management process. It integrates with the OpenCart Marketplace for discovering and downloading extensions while using a modification system to safely alter core behavior.

## Architecture Overview

The Extension System consists of several interconnected components that work together to provide a flexible extension framework. In OpenCart 4.x, extensions are physically isolated into the `extension/` directory and use namespaces for autoloading.

```mermaid
flowchart TD
    subgraph "Core Components"
        ExtManager["Extension Manager"]
        Installer["Extension Installer\n(Admin Controller Installer)"]
        Marketplace["Marketplace Integration\n(Admin Controller Marketplace)"]
        ModSystem["OCMOD Modification System\n(Modification Engine)"]
    end
    
    subgraph "Extension Types"
        Modules["Modules"]
        Payments["Payment Methods"]
        Shipping["Shipping Methods"]
        Totals["Order Totals"]
        Themes["Themes"]
        Languages["Language Packs"]
        Analytics["Analytics"]
        Reports["Reports"]
    end
    
    subgraph "Core Integration"
        Event["Event System"]
        Autoloader["Autoloader Registry"]
        Routes["Routes & Controllers"]
    end

    ExtManager --> Installer
    ExtManager --> Marketplace
    
    Installer --> Autoloader
    Installer --> ModSystem
    
    Installer --> Modules
    Installer --> Payments
    Installer --> Shipping
    
    Autoloader --> Routes
    Event --> Routes
```

Sources:
- [upload/admin/controller/marketplace/installer.php:8-53]()
- [upload/admin/controller/marketplace/marketplace.php:8-231]()
- [upload/admin/controller/extension/module.php:122-183]()

## Extension Storage and Registry

The Extension System uses a database-backed registry to track installed extensions, their files, and modifications. The `extension` table stores activated extension codes, while `extension_install` tracks metadata for packages uploaded via the installer.

```mermaid
flowchart TD
    subgraph "Database Tables"
        DB_EXT["oc_extension\n(type, code, extension)"]
        DB_INST["oc_extension_install\n(extension_id, code, version)"]
        DB_PATH["oc_extension_path\n(path)"]
    end
    
    subgraph "File System"
        DIR_EXT["DIR_EXTENSION\n(Physical extension files)"]
        DIR_STOR["DIR_STORAGE/marketplace/\n(Uploaded .ocmod.zip)"]
    end
    
    Installer["Installer Controller"] -->|"Reads"| DIR_STOR
    Installer -->|"Extracts to"| DIR_EXT
    Installer -->|"Writes to"| DB_EXT
    Installer -->|"Writes to"| DB_INST
    DB_INST -->|"Links to"| DB_PATH
```

Sources:
- [upload/admin/model/setting/extension.php:24-47]()
- [upload/admin/model/setting/extension.php:107-115]()
- [upload/admin/model/setting/extension.php:169-173]()
- [upload/admin/controller/marketplace/installer.php:90-139]()

## Marketplace Integration

The Extension System integrates with the OpenCart Marketplace API, allowing users to browse, purchase, and download extensions directly from the admin panel. Connection requires a valid OpenCart username and secret key configured in the Marketplace API settings. The `marketplace/marketplace` controller handles the display and interaction with the marketplace, fetching extension lists and details.

For details, see [Marketplace and Extension Installation](#9.1).

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant MP as "Marketplace Controller\n(marketplace/marketplace)"
    participant API as "OpenCart API"
    participant Installer as "Installer Controller\n(marketplace/installer)"
    
    Admin->>MP: Browse (index)
    MP->>API: Signature Auth (config_opencart_username, config_opencart_secret)
    API-->>MP: Extension List JSON
    Admin->>MP: Download Extension
    MP->>API: Request Download URL
    API-->>MP: .ocmod.zip stream
    MP->>Installer: Trigger Refresh List
```

Sources:
- [upload/admin/controller/marketplace/marketplace.php:92-98]()
- [upload/admin/controller/marketplace/marketplace.php:244-270]()
- [upload/admin/view/template/marketplace/marketplace_info.twig:77-81]()
- [upload/admin/language/en-gb/marketplace/marketplace.php:75-77]()

## Extension Types

OpenCart supports various types of extensions categorized by their functional role. Each type typically has a corresponding management controller in `admin/controller/extension/`. These controllers manage the installation, uninstallation, and configuration of extensions within their respective categories.

| Extension Type | Purpose | Admin Management Controller |
|----------------|---------|-----------------------------|
| **Module** | General widgets and features | `Opencart\Admin\Controller\Extension\Module` [upload/admin/controller/extension/module.php:8-13]() |
| **Payment** | Payment gateway integrations | `Opencart\Admin\Controller\Extension\Payment` |
| **Shipping** | Shipping rate calculations | `Opencart\Admin\Controller\Extension\Shipping` |
| **Total** | Order total line items (tax, discount) | `Opencart\Admin\Controller\Extension\Total` |
| **Theme** | Visual templates and layouts | `Opencart\Admin\Controller\Extension\Theme` |
| **Analytics** | Tracking (Google Analytics, etc.) | `Opencart\Admin\Controller\Extension\Analytics` [upload/admin/controller/extension/analytics.php:8-13]() |
| **Feed** | Product data feeds (Google Shopping) | `Opencart\Admin/Controller/Extension/Feed` |
| **Captcha** | Spam prevention | `Opencart\Admin\Controller\Extension\Captcha` |
| **Currency** | Currency exchange rate updates | `Opencart\Admin\Controller\Extension\Currency` |
| **Dashboard** | Admin dashboard widgets | `Opencart\Admin\Controller\Extension\Dashboard` |
| **Fraud** | Fraud detection services | `Opencart\Admin\Controller\Extension\Fraud` |
| **Report** | Sales and customer reports | `Opencart\Admin\Controller\Extension\Report` |

Sources:
- [upload/admin/controller/extension/module.php:8-13]()
- [upload/admin/controller/extension/theme.php]()
- [upload/admin/controller/extension/analytics.php:8-13]()
- [upload/admin/controller/extension/feed.php]()
- [upload/admin/controller/extension/payment.php]()
- [upload/admin/controller/extension/shipping.php]()
- [upload/admin/controller/extension/captcha.php]()
- [upload/admin/controller/extension/total.php]()
- [upload/admin/controller/extension/fraud.php]()
- [upload/admin/controller/extension/dashboard.php]()
- [upload/admin/controller/extension/report.php]()
- [upload/admin/controller/extension/currency.php]()

## Extension Installation Process

The installation process involves uploading a `.ocmod.zip` package. The installer validates the `install.json` manifest, extracts files to the `extension/` directory, and registers the namespace in the autoloader.

1.  **Upload**: Files are sent to `marketplace/installer.upload` and stored in `DIR_STORAGE . 'marketplace/'` [upload/admin/controller/marketplace/installer.php:195-200]().
2.  **Validation**: The system checks for a valid `install.json` inside the zip, which contains metadata about the extension [upload/admin/controller/marketplace/installer.php:102-134]().
3.  **Registration**: The `install()` method in the specific extension type controller (e.g., `Module::install` [upload/admin/controller/extension/module.php:122-183](), `Analytics::install` [upload/admin/controller/extension/analytics.php:108-174]()) registers permissions and paths, and calls the extension's own `install` method if it exists.
4.  **Namespace Mapping**: The autoloader is updated to map the extension namespace to its physical directory, allowing the system to find and load extension classes [upload/admin/controller/extension/module.php:162-164]().

Sources:
- [upload/admin/controller/marketplace/installer.php:86-139]()
- [upload/admin/controller/extension/module.php:122-183]()
- [upload/admin/controller/extension/analytics.php:108-174]()
- [upload/admin/language/en-gb/marketplace/installer.php:31-32]()

## OCMOD Modification System

The OCMOD system allows extensions to modify core files virtually. Instead of editing files on disk, XML-based modifications are stored in the database and applied to a cached version of the files during execution. This ensures that core files remain untouched, simplifying updates and maintenance.

For details, see [OCMOD Modification System](#9.2).

Sources:
- [upload/admin/language/en-gb/marketplace/installer.php:13-13]()
- [upload/system/storage/marketplace/opencart.ocmod.zip:1-1]()
- [upload/system/storage/marketplace/oc_payment_example.ocmod.zip:1-1]()
- [upload/system/storage/marketplace/oc_theme_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_language_example.ocmod.zip]()
- [upload/system/storage/marketplace/oc_ocmod_example.ocmod.zip]()

## Task System and Cron Jobs

Introduced in OpenCart 4.2, the Task System allows extensions to schedule background jobs. These tasks are registered and executed via `shell_exec` and typically managed through cron jobs. The system provides a UI in the marketplace section for managing these tasks.

For details, see [Task System and Cron Jobs](#9.3).

## Managing Extensions

Once installed, extensions appear in their respective category lists within the admin panel. The `marketplace/installer` controller provides the interface for managing uploaded extensions. Users can perform several actions:
-   **Install/Uninstall**: Register or unregister the extension in the `oc_extension` table [upload/admin/model/setting/extension.php:107-134](). This typically involves calling the extension's `install()` or `uninstall()` methods.
-   **Edit**: Access the extension's specific configuration form, usually found under `admin/controller/extension/<type>/<code>`. For example, `extension/module.php` handles module editing [upload/admin/controller/extension/module.php:79-80]().
-   **Delete**: Remove the installation record from `oc_extension_install` and delete the physical files from the server [upload/admin/controller/marketplace/installer.php:166-166]().

Sources:
- [upload/admin/controller/extension/module.php:92-101]()
- [upload/admin/model/setting/extension.php:133-140]()
- [upload/admin/view/template/marketplace/installer.twig:31-33]()
- [upload/admin/controller/marketplace/installer.php:164-166]()

---

