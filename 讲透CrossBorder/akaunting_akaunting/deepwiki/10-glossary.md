<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Abstracts/Factory.php](app/Abstracts/Factory.php)
- [app/Abstracts/ImportMultipleSheets.php](app/Abstracts/ImportMultipleSheets.php)
- [app/Abstracts/Job.php](app/Abstracts/Job.php)
- [app/Abstracts/JobShouldQueue.php](app/Abstracts/JobShouldQueue.php)
- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Http/Controllers/Install/Updates.php](app/Http/Controllers/Install/Updates.php)
- [app/Http/Controllers/Modules/Item.php](app/Http/Controllers/Modules/Item.php)
- [app/Http/Controllers/Modules/Tiles.php](app/Http/Controllers/Modules/Tiles.php)
- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Http/Middleware/AddWWWAuthenticateHeader.php](app/Http/Middleware/AddWWWAuthenticateHeader.php)
- [app/Http/Middleware/Authenticate.php](app/Http/Middleware/Authenticate.php)
- [app/Http/Middleware/AuthenticateOnceWithDynamicApi.php](app/Http/Middleware/AuthenticateOnceWithDynamicApi.php)
- [app/Http/Middleware/AuthenticateOnceWithOAuth.php](app/Http/Middleware/AuthenticateOnceWithOAuth.php)
- [app/Http/Middleware/IdentifyCompany.php](app/Http/Middleware/IdentifyCompany.php)
- [app/Interfaces/Listener/ShouldUpdateAllCompanies.php](app/Interfaces/Listener/ShouldUpdateAllCompanies.php)
- [app/Jobs/Install/DisableModule.php](app/Jobs/Install/DisableModule.php)
- [app/Jobs/Install/DownloadModule.php](app/Jobs/Install/DownloadModule.php)
- [app/Jobs/Install/EnableModule.php](app/Jobs/Install/EnableModule.php)
- [app/Jobs/Install/FinishUpdate.php](app/Jobs/Install/FinishUpdate.php)
- [app/Jobs/Install/InstallModule.php](app/Jobs/Install/InstallModule.php)
- [app/Jobs/Install/UninstallModule.php](app/Jobs/Install/UninstallModule.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Queue.php](app/Providers/Queue.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [app/Traits/Companies.php](app/Traits/Companies.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Traits/Sources.php](app/Traits/Sources.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/Modules.php](app/Utilities/Modules.php)
- [app/Utilities/QueueCollection.php](app/Utilities/QueueCollection.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [app/Utilities/helpers.php](app/Utilities/helpers.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/debugbar.php](config/debugbar.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)
- [routes/web.php](routes/web.php)

</details>



## Purpose and Scope
This page defines core domain concepts, architectural patterns, technical jargon, abbreviations, and codebase-specific terms used throughout the Akaunting platform. Each entry provides a technical definition, explains its role within the Laravel 10 architecture, and maps the concept to concrete classes, traits, and functions in the codebase.

---

## Core Domain and Technical Terms

### Alias
A unique string identifier used to designate modules (apps) and specific configuration keys across the marketplace and local file system. 
- **Implementation:** Modules are stored under `modules/{Alias}` and registered via `[app/Traits/Modules.php:54-59]()`. The `Versions` utility utilizes the alias to query `[app/Utilities/Versions.php:72-81]()` for updates and subscription data from the central API.

### BulkAction
A mechanism for performing batch operations (e.g., delete, enable, disable) on multiple Eloquent model records simultaneously from list tables in the UI.
- **Implementation:** Processes submitted resource IDs through dedicated bulk controllers or job pipelines.

### Contact
A unified domain model representing customers, vendors, and employees (`App\Models\Common\Contact`).
- **Implementation:** Differentiated by type (`customer`, `vendor`, `employee`). Contacts are linked directly to documents (`[app/Models/Document/Document.php:123-126]()`) and transactions (`[app/Models/Banking/Transaction.php:126-129]()`).

### Document
The base financial record representing sales (invoices) and purchases (bills) (`App\Models\Document\Document`).
- **Implementation:** Defined by `type` constants (`invoice`, `bill`, `invoice-recurring`, `bill-recurring`) in `[app/Models/Document/Document.php:26-29]`. It manages line items, calculations, history, and status tracking globally scoped to the active company `[app/Models/Document/Document.php:108-111]()`.

### DocumentTotal
An auxiliary record (`App\Models\Document\DocumentTotal`) storing calculated line sub-totals, discounts, taxes, and grand totals associated with a `Document`.
- **Implementation:** Retrieved and sorted via relationships defined in `[app/Models/Document/Document.php:171-184]()`.

### Overrider
A directory-level override mechanism where core vendor packages (such as `laravel-module`, `excel`, `translation`, and `livewire`) are patched locally inside the `overrides/` folder.
- **Implementation:** Configured in `[composer.json:100-111]()` via custom PSR-4 namespaces and class exclusions.

### Portal
The client-facing interface group allowing customers to view shared invoices, check payment history, and execute payments via gateway integrations.
- **Implementation:** Governed by the `portal` middleware stack in `[app/Http/Kernel.php:102-111]()`, enforcing client permissions and the portal menu presenter.

### Plan Limits
An enforcement layer that restricts feature access, transaction counts, or module installations based on the company's active subscription tier.
- **Implementation:** Intercepted by the `plan.limits` middleware alias mapped to `[app/Http/Middleware/RedirectIfHitPlanLimits.php]()` in `[app/Http/Kernel.php:183]()`.

### Protected Module
An essential core module or app that cannot be uninstalled or disabled by tenant administrators.
- **Implementation:** Defined within configuration arrays (e.g., `config/module.php`), bypassing standard subscription disabling logic in `[app/Utilities/Versions.php:200-210]()`.

### Reconciliation
The financial process of matching internal bank transactions against real-world bank statements for an account over a specific timeframe (`App\Models\Banking\Reconciliation`).
- **Implementation:** Filterable and queryable using `[config/search-string.php:145-156]()`.

### Recurring / Recurable
A polymorphic design pattern enabling any model (such as an invoice, bill, or transaction) to repeat automatically on a defined schedule (daily, weekly, monthly, yearly).
- **Implementation:** Handled via the `Recurring` trait (`[app/Models/Document/Document.php:166-169]()`, `[app/Models/Banking/Transaction.php:151-154]()`) linking to the `Recurring` polymorphic model (`recurable`).

### Search String
A query language parser that translates natural-language search filters into Eloquent query builder constraints.
- **Implementation:** Powered by `lorisleiva/laravel-search-string`, configured globally and per-model in `[config/search-string.php:31-42]()`.

### Signed Routes
Secure, cryptographically signed HTTP routes used for generating temporary external links (e.g., customer invoice payment view links).
- **Implementation:** Protected by the `signed` middleware group in `[app/Http/Kernel.php:123-136]()` utilizing `[app/Http/Middleware/ValidateSignature.php]()`.

### Site API
An internal communication layer connecting the Akaunting instance to `api.akaunting.com` for module management, authentication checking, and version telemetry.
- **Implementation:** Implemented via the `SiteApi` trait (`[app/Traits/Modules.php:8]`, `[app/Traits/SiteApi.php]()`).

### Split Transaction
A transaction that is divided into multiple sub-allocations across distinct categories or accounts.
- **Implementation:** Defined by transaction types such as `income-split` and `expense-split` (`[app/Models/Banking/Transaction.php:24-28]()`) and managed through `splits()` relationships (`[app/Models/Banking/Transaction.php:169-172]()`).

### Tenants Trait
A multi-tenant scope implementation that automatically filters Eloquent queries by the currently active company identifier.
- **Implementation:** Applied to company-aware models to enforce data isolation across database tables.

### Transaction Types
Classifications governing cash flow movements (`income`, `expense`, and their variants).
- **Implementation:** Eight standard transaction types defined as constants in `[app/Models/Banking/Transaction.php:22-30]()`.

### Update Listener
Event handlers and job pipelines that execute database migrations and cleanup scripts when upgrading core Akaunting or installed modules.
- **Implementation:** Coordinated through jobs such as `[app/Jobs/Install/FinishUpdate.php]()` and artisan commands like `[app/Console/Commands/FinishUpdate.php]()`.

### Widget
Reusable dashboard UI components that render charts, metric summaries, or tabular data.
- **Implementation:** Displayed dynamically via helper functions like `[app/Utilities/helpers.php:58-72]()`.

### Withholding / Compound Tax
Advanced tax structures where multiple tax rates apply to a single document item or transaction.
- **Implementation:** Managed via `DocumentItemTax` and `TransactionTax` relational models linked to `App\Models\Setting\Tax`.

### Wizard
Step-by-step onboarding or installation flows guiding users through initial setup.
- **Implementation:** Managed by the `wizard` middleware stack (`[app/Http/Kernel.php:92-100]()`) and dedicated installation controllers.

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language domain concepts to their exact code implementations in the codebase.

### Domain Concept to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Invoice["Invoice / Bill"]
        NL_Transaction["Income / Expense Transaction"]
        NL_Contact["Customer / Vendor"]
        NL_Recurring["Recurring Schedule"]
    end

    subgraph "Code Entity Space"
        CE_Document["App\Models\Document\Document\n[app/Models/Document/Document.php:22]"]
        CE_Transaction["App\Models\Banking\Transaction\n[app/Models/Banking/Transaction.php:18]"]
        CE_Contact["App\Models\Common\Contact\n[app/Models/Common/Contact.php]"]
        CE_Recurring["App\Traits\Recurring\n[app/Models/Document/Document.php:166]"]
    end

    NL_Invoice --> CE_Document
    NL_Transaction --> CE_Transaction
    NL_Contact --> CE_Contact
    NL_Recurring --> CE_Recurring

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [app/Models/Document/Document.php:22-184](), [app/Models/Banking/Transaction.php:18-30](), [app/Models/Common/Contact.php]()*

### Platform Infrastructure Mapping

```mermaid
graph TD
    subgraph "Domain Term"
        DT_Module["Module Alias & Marketplace"]
        DT_Security["Signed Routes & WAF"]
        DT_Tenant["Multi-tenancy Scope"]
    end

    subgraph "Implementation Classes"
        IC_Modules["App\Traits\Modules\n[app/Traits/Modules.php:14]"]
        IC_Versions["App\Utilities\Versions\n[app/Utilities/Versions.php:15]"]
        IC_Kernel["App\Http\Kernel Middleware Groups\n[app/Http/Kernel.php:32]"]
        IC_Company["App\Http\Middleware\IdentifyCompany\n[app/Http/Middleware/IdentifyCompany.php]"]
    end

    DT_Module --> IC_Modules
    DT_Module --> IC_Versions
    DT_Security --> IC_Kernel
    DT_Tenant --> IC_Company

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [app/Traits/Modules.php:14-33](), [app/Utilities/Versions.php:15-81](), [app/Http/Kernel.php:32-136](), [app/Http/Middleware/IdentifyCompany.php]()*