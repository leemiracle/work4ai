<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 8 Testing, Database, and Development Workflow · fetched 2026-11-17 -->

# Testing, Database, and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Exceptions/Settings/LastCategoryDelete.php](app/Exceptions/Settings/LastCategoryDelete.php)
- [app/Jobs/Common/CreateItemTaxes.php](app/Jobs/Common/CreateItemTaxes.php)
- [app/Jobs/Setting/DeleteCategory.php](app/Jobs/Setting/DeleteCategory.php)
- [app/Listeners/Document/SendDocumentPaymentNotification.php](app/Listeners/Document/SendDocumentPaymentNotification.php)
- [app/Models/Common/ItemTax.php](app/Models/Common/ItemTax.php)
- [app/Utilities/Date.php](app/Utilities/Date.php)
- [database/factories/Account.php](database/factories/Account.php)
- [database/factories/Contact.php](database/factories/Contact.php)
- [database/factories/Currency.php](database/factories/Currency.php)
- [database/factories/Dashboard.php](database/factories/Dashboard.php)
- [database/factories/Document.php](database/factories/Document.php)
- [database/factories/Item.php](database/factories/Item.php)
- [database/factories/Tax.php](database/factories/Tax.php)
- [database/factories/Transaction.php](database/factories/Transaction.php)
- [database/factories/Transfer.php](database/factories/Transfer.php)
- [database/factories/User.php](database/factories/User.php)
- [database/seeds/TestCompany.php](database/seeds/TestCompany.php)
- [tests/Feature/Auth/UsersTest.php](tests/Feature/Auth/UsersTest.php)
- [tests/Feature/Banking/AccountsTest.php](tests/Feature/Banking/AccountsTest.php)
- [tests/Feature/Banking/ReconciliationsTest.php](tests/Feature/Banking/ReconciliationsTest.php)
- [tests/Feature/Banking/TransactionsTest.php](tests/Feature/Banking/TransactionsTest.php)
- [tests/Feature/Banking/TransfersTest.php](tests/Feature/Banking/TransfersTest.php)
- [tests/Feature/Commands/BillReminderTest.php](tests/Feature/Commands/BillReminderTest.php)
- [tests/Feature/Commands/InvoiceReminderTest.php](tests/Feature/Commands/InvoiceReminderTest.php)
- [tests/Feature/Common/ItemsTest.php](tests/Feature/Common/ItemsTest.php)
- [tests/Feature/FeatureTestCase.php](tests/Feature/FeatureTestCase.php)
- [tests/Feature/Purchases/BillsTest.php](tests/Feature/Purchases/BillsTest.php)
- [tests/Feature/Purchases/VendorsTest.php](tests/Feature/Purchases/VendorsTest.php)
- [tests/Feature/Sales/CustomersTest.php](tests/Feature/Sales/CustomersTest.php)
- [tests/Feature/Sales/InvoicesTest.php](tests/Feature/Sales/InvoicesTest.php)
- [tests/Feature/Settings/CategoriesTest.php](tests/Feature/Settings/CategoriesTest.php)
- [tests/Feature/Settings/CurrenciesTest.php](tests/Feature/Settings/CurrenciesTest.php)
- [tests/Feature/Settings/TaxesTest.php](tests/Feature/Settings/TaxesTest.php)
- [tests/Feature/Wizard/CompaniesTest.php](tests/Feature/Wizard/CompaniesTest.php)
- [tests/Feature/Wizard/CurrenciesTest.php](tests/Feature/Wizard/CurrenciesTest.php)
- [tests/Unit/Imports/Banking/TransfersImportTest.php](tests/Unit/Imports/Banking/TransfersImportTest.php)
- [tests/Unit/Utilities/DateImportParsingTest.php](tests/Unit/Utilities/DateImportParsingTest.php)

</details>



This page provides a high-level overview of the developer-facing infrastructure in Akaunting, encompassing database schema management, seeding, testing methodologies, and asset build pipelines. 

For detailed technical documentation, please refer to the respective child pages:
- **[Database Schema, Migrations, and Seeders](#8.1)** — Core migration conventions (`core_vXXX`), seeders (`Settings`, `Categories`, `Currencies`, `Accounts`, `Dashboards`, `SampleData`, `TestCompany`), and Eloquent model factories.
- **[Test Suite and CI](#8.2)** — `FeatureTestCase`, feature and unit test organization, PHPUnit configuration, `.env.testing`, and GitHub Actions CI workflows.
- **[Build Tooling and Asset Pipeline](#8.3)** — Webpack Mix bundles, `package.json` scripts, Tailwind CSS safelist, and `public/` compiled asset layouts.

---

## 1. Database Infrastructure and Seeding

Akaunting manages multi-tenant database state through versioned database migrations and comprehensive seeders that populate initial master data, settings, and test companies. Model factories generate realistic test data using Laravel's factory state pattern.

```mermaid
graph TD
    sub5["Database Initialization"]
    sub5 -->|Runs| sub6["Database\\Seeds\\TestCompany"]
    sub6 -->|Dispatches| sub7["App\\Jobs\\Common\\CreateCompany"]
    sub6 -->|Calls| sub8["Database\\Seeds\\Permissions"]
    sub5 -->|Uses Factories| sub9["Database\\Factories\\Document"]
    sub5 -->|Uses Factories| sub10["Database\\Factories\\Transaction"]
    sub5 -->|Uses Factories| sub11["Database\\Factories\\Contact"]

    style sub5 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub6 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub7 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub8 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub9 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub10 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub11 fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Database Seeding and Factory Architecture mapping natural language seed steps to code entities.*

For details on schema conventions, structural migrations, and specific seeders like `TestCompany`, see [Database Schema, Migrations, and Seeders](#8.1).

Sources: `database/seeds/TestCompany.php:14-136]`, `database/factories/Document.php:23-54]`, `database/factories/Transaction.php:12-57]`.

---

## 2. Test Suite Architecture

The test suite relies heavily on PHPUnit and extends a shared base test case class, `Tests\Feature\FeatureTestCase`, which provisions authenticated sessions, company bindings, and localized requests.

```mermaid
graph TD
    sub12["PHPUnit Test Runner"] --> sub13["Tests\\Feature\\FeatureTestCase"]
    sub13 --> sub14["Tests\\Feature\\Sales\\InvoicesTest"]
    sub13 --> sub15["Tests\\Feature\\Purchases\\BillsTest"]
    sub13 --> sub16["Tests\\Feature\\Common\\ItemsTest"]
    sub13 --> sub17["Tests\\Feature\\Banking\\TransfersTest"]

    sub14 -->|Asserts UI/State| sub18["App\\Models\\Document\\Document"]
    sub15 -->|Asserts UI/State| sub18
    sub16 -->|Asserts UI/State| sub19["App\\Models\\Common\\Item"]
    sub17 -->|Asserts UI/State| sub20["App\\Models\\Banking\\Transfer"]

    style sub12 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub13 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub14 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub15 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub16 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub17 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub18 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub19 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub20 fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Feature Test Hierarchy bridging test classes and underlying domain models.*

For details on test isolation, test database setup, and CI configurations, see [Test Suite and CI](#8.2).

Sources: `tests/Feature/FeatureTestCase.php:9-63]`, `tests/Feature/Sales/InvoicesTest.php:19-117]`, `tests/Feature/Purchases/BillsTest.php:18-69]`, `tests/Feature/Common/ItemsTest.php:13-43]`, `tests/Feature/Banking/TransfersTest.php:13-38]`.

---

## 3. Asset Build Tooling and Pipeline

Akaunting uses Laravel Mix (Webpack) alongside Tailwind CSS and custom Vue components to compile front-end assets. Asset configurations define scripts, stylesheets, and custom safelists for dynamic CSS generation.

For details on configuration bundles, package scripts, and compiled output paths, see [Build Tooling and Asset Pipeline](#8.3).

Sources: `tests/Feature/Purchases/BillsTest.php:76-82]`, `tests/Feature/Common/ItemsTest.php:146-149]`.

---

