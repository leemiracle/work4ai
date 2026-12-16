<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 6 Administration and Configuration · fetched 2026-11-12 -->

# Administration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Http/Controllers/Settings/Defaults.php](app/Http/Controllers/Settings/Defaults.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [app/View/Components/Form/Group/NumberDigit.php](app/View/Components/Form/Group/NumberDigit.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [resources/assets/js/views/settings/settings.js](resources/assets/js/views/settings/settings.js)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-GB/settings.php](resources/lang/en-GB/settings.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/views/components/form/group/number_digit.blade.php](resources/views/components/form/group/number_digit.blade.php)
- [resources/views/components/index/bulkaction/all.blade.php](resources/views/components/index/bulkaction/all.blade.php)
- [resources/views/components/index/bulkaction/single.blade.php](resources/views/components/index/bulkaction/single.blade.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)
- [resources/views/settings/default/edit.blade.php](resources/views/settings/default/edit.blade.php)
- [resources/views/settings/email/edit.blade.php](resources/views/settings/email/edit.blade.php)
- [resources/views/settings/invoice/edit.blade.php](resources/views/settings/invoice/edit.blade.php)
- [resources/views/settings/schedule/edit.blade.php](resources/views/settings/schedule/edit.blade.php)

</details>



The Administration and Configuration system in Akaunting manages users, permissions, roles, company settings, and master data such as currencies, taxes, and categories. All administrative functionality operates within the context of Akaunting's multi-tenant architecture, ensuring strict data isolation between companies.

This page provides a high-level overview of the administrative subsystems. For detailed information, see:
- [User and Permission Management](#6.1) — User model, Laratrust integration, RBAC, user types, and portal access
- [System Configuration and Settings](#6.2) — Settings model, Company dynamic attributes, localization, currency, tax, and category master data
- [Contacts, Items, and Master Data](#6.3) — Contact models (customers, vendors, employees), Item catalog, and index/form views
- [Email, Notifications, and Scheduled Commands](#6.4) — Mail settings, notification classes, reminders, and console scheduling

## Core Administrative Components

Akaunting's administration system bridges core security middlewares, configuration models, and master data entities to orchestrate runtime behavior.

| Component | Purpose | Key Models | Key Files |
|-----------|---------|------------|-----------|
| **User & Permission Management** | Controls user access, roles, and permissions across companies | `App\Models\Auth\User`, `App\Models\Auth\Role`, `App\Models\Auth\Permission` | [app/Models/Auth/User.php](), [app/Models/Auth/Role.php]() |
| **System Configuration** | Manages per-company settings and application-wide configuration | `App\Models\Setting\Setting`, `App\Models\Common\Company` | [app/Models/Setting/Setting.php](), [app/Models/Common/Company.php]() |
| **Master Data Management** | Manages currencies, taxes, and categories as reusable data entities | `App\Models\Setting\Currency`, `App\Models\Setting\Tax`, `App\Models\Setting\Category` | [app/Models/Setting/Currency.php](), [app/Models/Setting/Tax.php](), [app/Models/Setting/Category.php]() |

**Sources:** [app/Models/Auth/User.php:1-435](), [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Currency.php:1-239]()

### Administrative Middleware Stack

The `admin` middleware group defined in `App\Http\Kernel` enforces security, tenancy, and plan limits for all administrative operations:

Title: Administrative Middleware Pipeline
```mermaid
graph LR
    Request["HTTPRequest"] --> Auth["Authenticate<br/>App\Http\Middleware\Authenticate"]
    Auth --> Disabled["LogoutIfUserDisabled<br/>App\Http\Middleware\LogoutIfUserDisabled"]
    Disabled --> CompanyId["IdentifyCompany<br/>App\Http\Middleware\IdentifyCompany"]
    CompanyId --> ReadOnly["CheckForReadOnlyMode<br/>App\Http\Middleware\CheckForReadOnlyMode"]
    ReadOnly --> Wizard["RedirectIfWizardNotCompleted<br/>App\Http\Middleware\RedirectIfWizardNotCompleted"]
    Wizard --> Menu["AdminMenu<br/>App\Http\Middleware\AdminMenu"]
    Menu --> Permission["LaratrustPermission<br/>App\Http\Middleware\Permission"]
    Permission --> PlanLimits["RedirectIfHitPlanLimits<br/>App\Http\Middleware\PlanLimits"]
    PlanLimits --> Controller["Controller"]
```

**Sources:** [app/Http/Kernel.php:76-88]()

## User and Permission Management Overview

Akaunting implements Role-Based Access Control (RBAC) utilizing the Laratrust package, providing granular permission management across multiple company contexts. Users can belong to multiple companies simultaneously with distinct roles per company.

For detailed information about user management, roles, permissions, invitations, and contact linking, see [User and Permission Management](#6.1).

**Sources:** [app/Models/Auth/User.php:1-435](), [app/Models/Auth/Role.php:1-103]()

## Multi-Company Administration

Multi-tenancy in Akaunting is implemented at the application level through the `App\Models\Common\Company` model and associated identification middleware. When a request arrives, `App\Http\Middleware\IdentifyCompany` resolves the active tenant and binds it to the service container.

The `Company` model dynamically loads settings as virtual attributes using `setCommonSettingsAsAttributes()` [app/Models/Common/Company.php:293-332](), making configuration properties like `$company->name` and `$company->currency` directly accessible on the model instance. Users link to companies via the `user_companies` pivot table managed through the `companies()` relationship on `App\Models\Auth\User` [app/Models/Auth/User.php:75-93]().

**Sources:** [app/Models/Common/Company.php:293-332](), [app/Models/Auth/User.php:75-93]()

## System Configuration and Master Data

Configuration is handled via key-value records in the `App\Models\Setting\Setting` model, structured into logical namespaces (`company.*`, `default.*`, `localisation.*`, `invoice.*`). Master data entities like `App\Models\Setting\Currency`, `App\Models\Setting\Tax`, and `App\Models\Setting\Category` provide structured lookup tables for transactional processing.

For detailed explanations of setting pages, master data models, and seeders, see [System Configuration and Settings](#6.2). For contacts and items, see [Contacts, Items, and Master Data](#6.3). For mail and notifications, see [Email, Notifications, and Scheduled Commands](#6.4).

**Sources:** [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Category.php:1-50](), [config/search-string.php:94-126]()

### Master Data Architecture

Title: Master Data and Configuration Structure
```mermaid
graph TB
    subgraph "Settings Layer"
        SettingModel["App\Models\Setting\Setting"]
        CompanyModel["App\Models\Common\Company"]
    end
    
    subgraph "Master Data Layer"
        Currency["App\Models\Setting\Currency"]
        Tax["App\Models\Setting\Tax"]
        Category["App\Models\Setting\Category"]
    end
    
    CompanyModel -->|"loads settings"| SettingModel
    Currency -->|"formats amounts"| CompanyModel
    Tax -->|"applied to documents"| CompanyModel
    Category -->|"classifies records"| CompanyModel
```

**Sources:** [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Category.php:20-51]()

## Data Isolation and Tenancy

All tenant-aware administrative models apply the `App\Traits\Tenants` trait, which automatically attaches a global scope filtering queries by `company_id`.

```php
protected static function bootTenants()
{
    static::addGlobalScope(new Company);
}
```

To bypass tenant scoping for super-administrator tasks or background jobs, models can use the `allCompanies()` query scope or disable tenancy by setting `protected $tenantable = false;`.

**Sources:** [app/Traits/Tenants.php:1-30](), [app/Scopes/Company.php]()

## Update System and Administrative Routes

Akaunting includes an automated update pipeline managed via update listeners and the console scheduler, executing version-specific database migrations and cache clearing. Administrative routes are registered under `routes/admin.php` and grouped into functional domains including `auth`, `common`, `sales`, `purchases`, `banking`, and `settings`.

**Sources:** [routes/admin.php:1-284](), [app/Providers/Event.php:1-154]()

---

