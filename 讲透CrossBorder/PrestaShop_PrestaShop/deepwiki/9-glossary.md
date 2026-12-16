<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/ideas.yml](.github/DISCUSSION_TEMPLATE/ideas.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/SECURITY.md](.github/SECURITY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl)
- [admin-dev/themes/new-theme/js/app/README.md](admin-dev/themes/new-theme/js/app/README.md)
- [app/AppKernel.php](app/AppKernel.php)
- [app/config/config.yml](app/config/config.yml)
- [app/config/config_dev.yml](app/config/config_dev.yml)
- [app/config/config_prod.yml](app/config/config_prod.yml)
- [app/config/config_test.yml](app/config/config_test.yml)
- [app/config/parameters.yml.dist](app/config/parameters.yml.dist)
- [app/config/set_parameters.php](app/config/set_parameters.php)
- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Currency.php](classes/Currency.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Hook.php](classes/Hook.php)
- [classes/Language.php](classes/Language.php)
- [classes/LocalizationPack.php](classes/LocalizationPack.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
- [classes/Tools.php](classes/Tools.php)
- [classes/module/Module.php](classes/module/Module.php)
- [classes/order/Order.php](classes/order/Order.php)
- [classes/order/OrderDetail.php](classes/order/OrderDetail.php)
- [classes/order/OrderHistory.php](classes/order/OrderHistory.php)
- [classes/order/OrderInvoice.php](classes/order/OrderInvoice.php)
- [classes/order/OrderPayment.php](classes/order/OrderPayment.php)
- [classes/shop/Shop.php](classes/shop/Shop.php)
- [classes/shop/ShopUrl.php](classes/shop/ShopUrl.php)
- [classes/stock/Stock.php](classes/stock/Stock.php)
- [classes/stock/StockAvailable.php](classes/stock/StockAvailable.php)
- [classes/stock/StockManager.php](classes/stock/StockManager.php)
- [classes/stock/StockManagerInterface.php](classes/stock/StockManagerInterface.php)
- [classes/stock/StockMvt.php](classes/stock/StockMvt.php)
- [classes/stock/StockMvtReason.php](classes/stock/StockMvtReason.php)
- [classes/stock/SupplyOrder.php](classes/stock/SupplyOrder.php)
- [classes/stock/SupplyOrderDetail.php](classes/stock/SupplyOrderDetail.php)
- [classes/stock/SupplyOrderHistory.php](classes/stock/SupplyOrderHistory.php)
- [classes/stock/SupplyOrderReceiptHistory.php](classes/stock/SupplyOrderReceiptHistory.php)
- [classes/stock/SupplyOrderState.php](classes/stock/SupplyOrderState.php)
- [classes/stock/Warehouse.php](classes/stock/Warehouse.php)
- [classes/stock/WarehouseProductLocation.php](classes/stock/WarehouseProductLocation.php)
- [classes/webservice/WebserviceKey.php](classes/webservice/WebserviceKey.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/autoload.php](config/autoload.php)
- [config/bootstrap.php](config/bootstrap.php)
- [controllers/admin/AdminImportController.php](controllers/admin/AdminImportController.php)
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [controllers/admin/AdminTranslationsController.php](controllers/admin/AdminTranslationsController.php)
- [docs/CHANGELOG.txt](docs/CHANGELOG.txt)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [install-dev/install_version.php](install-dev/install_version.php)
- [src/Core/Version.php](src/Core/Version.php)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)
- [tests/Unit/PrestaShopBundle/AppKernelTest.php](tests/Unit/PrestaShopBundle/AppKernelTest.php)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and architectural patterns used within the PrestaShop project. It is intended to help onboarding engineers navigate the transition between legacy and modern (Symfony-based) code.

## Core Architectural Terms

### ObjectModel
The legacy Active Record implementation used for data persistence. It maps a PHP class to a database table and handles basic CRUD operations, validation, and multi-language support.

*   **Implementation:** Most core entities (Product, Category, Order) extend `ObjectModel`.
*   **Key Property:** The `$definition` static property defines the table name, primary key, and field validation rules [classes/ObjectModel.php:115-140]().
*   **Data Flow:** When `save()` is called, it triggers validation, then executes database add or update queries via `Db`.

**Code Pointers:**
*   `ObjectModel` definition: [classes/ObjectModel.php:24-37]()
*   `Product` implementation: [classes/Product.php:27-28]()
*   `Cart` implementation: [classes/Cart.php:26-27]()

**Sources:** [classes/ObjectModel.php:24-140](), [classes/Product.php:27-28](), [classes/Cart.php:26-27]()

### Module System & Module Lifecycle
PrestaShop modules encapsulate extensions and custom business logic. A module extends the base `Module` class, implementing install/uninstall routines and hooking into core events.

*   **Lifecycle:** Methods like `install()` and `uninstall()` manage database schema changes, hook registrations, and configuration defaults.
*   **Payment Modules:** Specialized modules extending `PaymentModule` handle checkout validation and order creation [classes/PaymentModule.php:16-17]().

**Code Pointers:**
*   `Module` core class: [classes/module/Module.php:34-37]()
*   `PaymentModule` class: [classes/PaymentModule.php:16-17]()

**Sources:** [classes/module/Module.php:34-165](), [classes/PaymentModule.php:16-80]()

---

## Domain Specific Terms

### Combination (Product Attribute)
A variation of a product based on attributes (e.g., Size: Medium, Color: Blue). In the database schema, these attributes and their associations link products to specific inventory configurations.

*   **Impact:** Combinations can impact price, weight, reference, and stock levels.
*   **Import:** Managed via backend tools like `AdminImportController`.

**Code Pointers:**
*   Product properties: [classes/Product.php:70-73]()
*   Import configuration: [controllers/admin/AdminImportController.php:94-110]()

**Sources:** [classes/Product.php:70-150](), [controllers/admin/AdminImportController.php:94-132]()

### Cart Rule (Voucher)
A discount applied to a cart based on specific conditions (e.g., promo codes, percentage/amount reductions, free shipping).

*   **Implementation:** The `CartRule` class handles validity checking and reduction parameters [classes/CartRule.php:18-21]().
*   **Persistence:** Stored in the database with multi-language name definitions [classes/CartRule.php:110-151]().

**Code Pointers:**
*   `CartRule` class definition: [classes/CartRule.php:18-21]()
*   Database mapping: [classes/CartRule.php:110-151]()

**Sources:** [classes/CartRule.php:18-151]()

---

## System Components

### Import System
The CSV and spreadsheet import system used in the Back Office to bulk-import entities such as products, categories, and customers.

*   **Implementation:** Managed by `AdminImportController`, which processes file uploads, validates headers, and maps columns to data models.

**Code Pointers:**
*   `AdminImportController`: [controllers/admin/AdminImportController.php:22-35]()

**Sources:** [controllers/admin/AdminImportController.php:22-75]()

### Translation System
The internationalization subsystem responsible for managing text translations across themes, modules, and core files.

*   **Implementation:** Handled via `AdminTranslationsController`, integrating language packs and translation extractors.

**Code Pointers:**
*   `AdminTranslationsController`: [controllers/admin/AdminTranslationsController.php:11-20]()

**Sources:** [controllers/admin/AdminTranslationsController.php:11-75]()

---

## Technical Mapping Diagrams

### Request Lifecycle: From URL to Code
The following diagram maps the natural language request flow to the specific code entities responsible for handling it.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        URL["User enters URL"]
        ROUTE["Routing Logic"]
        EXEC["Execution Context"]
    end

    subgraph "CodeEntitySpace"
        URL --> DISP["DispatcherCore"]
        DISP --> CTRL["FrontControllerCore / AdminControllerCore"]
        CTRL --> TOOLS["ToolsCore"]
        TOOLS --> LANG["LanguageCore"]
    end

    DISP -- "resolves" --> CTRL
    CTRL -- "utilizes" --> TOOLS
```
**Sources:** [classes/Tools.php:24-126](), [classes/module/Module.php:34-45]()

### Data Persistence: Entity to Database
This diagram bridges the gap between the high-level concept of an entity (like a Cart or Product) and its physical representation in database tables and ORM classes.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CartConcept["Shopping Cart & Items"]
    end

    subgraph "CodeEntitySpace"
        CartConcept --> CartClass["CartCore"]
        CartClass --> OM["ObjectModel"]
        OM --> DBTable["ps_cart Table"]
        CartClass --> DBStruct["install-dev/data/db_structure.sql"]
    end

    CartClass -- "$definition" --> OM
```
**Sources:** [classes/Cart.php:26-140](), [classes/ObjectModel.php:24-37](), [install-dev/data/db_structure.sql:131-163]()

---

## Abbreviations Table

| Abbreviation | Full Name | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BO** | Back Office | The administration panel of the store. | [controllers/admin/AdminImportController.php:22-25]() |
| **FO** | Front Office | The customer-facing storefront. | [classes/Product.php:27-30]() |
| **CLDR** | Common Locale Data Repository | Standard for localization data (currencies, dates). | [classes/Tools.php:26-30]() |
| **ORM** | Object-Relational Mapping | Pattern mapping database records to PHP objects (`ObjectModel`). | [classes/ObjectModel.php:24-35]() |
| **API** | Application Programming Interface | Programmatic interfaces including Web Service and API Platform endpoints. | [composer.json:29-30]() |

**Sources:** [controllers/admin/AdminImportController.php:22-25](), [classes/Product.php:27-30](), [classes/Tools.php:26-30](), [classes/ObjectModel.php:24-35](), [composer.json:29-30]()