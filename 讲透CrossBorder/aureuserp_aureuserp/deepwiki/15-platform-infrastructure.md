<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 15 Platform Infrastructure · fetched 2026-11-17 -->

# Platform Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phpunit.xml](phpunit.xml)
- [plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php](plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php](plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php](plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php](plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php](plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php](plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TagTest.php](plugins/webkul/partners/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php](plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php](plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TagTest.php](plugins/webkul/projects/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php)
- [plugins/webkul/support/database/factories/UOMFactory.php](plugins/webkul/support/database/factories/UOMFactory.php)
- [plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php](plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php)
- [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php](plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php)
- [plugins/webkul/website/src/Services/IpGeolocation.php](plugins/webkul/website/src/Services/IpGeolocation.php)
- [plugins/webkul/website/tests/Feature/VisitorTrackingTest.php](plugins/webkul/website/tests/Feature/VisitorTrackingTest.php)

</details>



## Purpose and Scope

This page provides an architectural overview of AureusERP's platform infrastructure, detailing cross-cutting engineering concerns that support modular plugin development, secure external integrations, robust automated testing, and scalable production deployments. 

As a parent page, this section summarizes core technical foundations and links out to dedicated child pages for deep dives into specific subsystems:
- **REST API and Documentation**: External integrations via JSON APIs and automated Scribe docs. For details, see [REST API and Documentation](#15.1).
- **Testing Strategy**: Comprehensive Pest feature suites, test helpers, and end-to-end specifications. For details, see [Testing Strategy](#15.2).
- **Configuration, Build and Deployment**: Environment setup, database lifecycles, asset pipelines, and CI/CD automation. For details, see [Configuration, Build and Deployment](#15.3).

---

## 1. REST API and Documentation

AureusERP exposes a comprehensive V1 REST API enabling external clients, third-party integrations, and native mobile/desktop apps to interact with business domains (inventory, products, sales, projects, accounts, and partners). Authentication is handled via Laravel Sanctum tokens, enforcing role-based permissions and multi-company data isolation scopes. API request validation and resource transformation layers ensure strict payload conformity and consistent JSON output structures.

API documentation is automatically generated using Scribe, configured via `config/scribe.php` and outputting documentation artifacts to `.scribe/`. Test coverage verifying API route behaviors, permissions, and request validation can be found across various plugin test directories, such as `plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php` and `plugins/webkul/projects/tests/Feature/API/V1/TagTest.php`.

```mermaid
graph TD
    Client["Client App"] -->|Bearer Token| Sanctum["Laravel Sanctum Auth"]
    Sanctum -->|Authorized Request| Router["AdminApiV1 Routes"]
    Router -->|Validates & Transforms| Controllers["V1 API Controllers"]
    Controllers -->|Interacts| Models["Eloquent Models"]
    Controllers -->|Generates Docs| Scribe["Scribe Documentation (.scribe/)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1.1: REST API Request Flow and Documentation Pipeline.*

For detailed information on controllers, request/resource classes, Sanctum configuration, and Scribe documentation generation, see [REST API and Documentation](#15.1).

**Sources:**
- `plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php:1-211`
- `plugins/webkul/projects/tests/Feature/API/V1/TagTest.php:1-148`

---

## 2. Testing Strategy

The testing architecture relies heavily on Pest PHP for expressive feature, workflow, and API integration testing. Test suites are structured across plugin boundaries and mapped centrally within `phpunit.xml` (`phpunit.xml:7-53`). 

To handle complex inter-plugin dependencies and database seeding cleanly during feature tests, AureusERP utilizes `TestBootstrapHelper` (`plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-82`). This helper ensures required plugins are dynamically installed, migrations are executed, and baseline reference data is seeded before test execution. End-to-end (e2e) user workflows are further validated via Playwright specs and page object models.

```mermaid
graph TD
    Pest["Pest Test Runner"] -->|Executes Suites| Xml["phpunit.xml Suites"]
    Xml -->|Bootstraps DB & Plugins| TBH["TestBootstrapHelper"]
    TBH -->|Installs & Seeds| PluginDB["Database / Tables"]
    TBH -->|Boots Providers| PSP["PackageServiceProvider"]
    Pest -->|Factories| Models["Eloquent Models & Factories"]

    classDef default stroke:#000,fill:none;
```
*Figure 2.1: Automated Testing and Bootstrap Architecture.*

For detailed coverage of Pest feature tests, `TestBootstrapHelper`, plugin test helpers, model factories, test suites, and Playwright e2e specifications, see [Testing Strategy](#15.2).

**Sources:**
- `plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-195`
- `phpunit.xml:1-72`
- `plugins/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php:18-32`

---

## 3. Configuration, Build and Deployment

AureusERP's deployment and runtime environment is driven by modular configuration files in `config/`, custom service bootstrap providers, version-controlled database migrations, and comprehensive seeders. The asset compilation pipeline relies on Vite and `package.json` scripts to bundle administrative and customer portal assets.

Production environments leverage Docker containerization assets and automated GitHub Actions workflows for continuous integration, code quality checks, and deployment orchestration.

```mermaid
graph TD
    Repo["GitHub Repository"] -->|Triggers CI/CD| GH["GitHub Actions Workflows"]
    GH -->|Installs Dependencies| Comp["Composer & NPM"]
    Comp -->|Builds Assets| Vite["Vite Asset Compiler"]
    Vite -->|Packages Image| Docker["Docker Production Container"]
    Docker -->|Executes Migrations & Seeders| DB["Production Database"]

    classDef default stroke:#000,fill:none;
```
*Figure 3.1: Build and Deployment Pipeline.*

For detailed information on configuration files, bootstrap providers, route registration, database migrations, asset compilation pipelines, Docker assets, and GitHub Actions CI/CD workflows, see [Configuration, Build and Deployment](#15.3).

**Sources:**
- `phpunit.xml:59-71`
- `plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-82`

---

