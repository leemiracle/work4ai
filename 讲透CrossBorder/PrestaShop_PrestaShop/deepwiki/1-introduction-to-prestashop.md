<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 1 Introduction to PrestaShop · fetched 2026-11-17 -->

# Introduction to PrestaShop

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
- [classes/Currency.php](classes/Currency.php)
- [classes/Hook.php](classes/Hook.php)
- [classes/Language.php](classes/Language.php)
- [classes/LocalizationPack.php](classes/LocalizationPack.php)
- [classes/Tools.php](classes/Tools.php)
- [classes/module/Module.php](classes/module/Module.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/autoload.php](config/autoload.php)
- [config/bootstrap.php](config/bootstrap.php)
- [controllers/admin/AdminImportController.php](controllers/admin/AdminImportController.php)
- [controllers/admin/AdminTranslationsController.php](controllers/admin/AdminTranslationsController.php)
- [docs/CHANGELOG.txt](docs/CHANGELOG.txt)
- [install-dev/install_version.php](install-dev/install_version.php)
- [src/Core/Version.php](src/Core/Version.php)
- [tests/Unit/PrestaShopBundle/AppKernelTest.php](tests/Unit/PrestaShopBundle/AppKernelTest.php)

</details>



PrestaShop is an open-source e-commerce platform built on PHP and Symfony that provides a complete solution for creating and managing online stores. It features product catalog management, order processing, customer management, and extensive customization through modules and themes.

This page provides a high-level overview of PrestaShop's layered architecture, core business flows, extensibility mechanisms, and key technical components. For detailed information on specific subsystems, see the child pages listed in the table of contents.

## Architectural Layers

PrestaShop follows a layered architecture separating concerns between presentation, application, domain, and infrastructure layers:

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Presentation Layer"
        FO["Front Office<br/>ProductController<br/>CartController<br/>OrderController"]
        BO["Back Office<br/>AdminController<br/>HelperList/HelperForm"]
        API["Web Services API<br/>REST/OAuth2<br/>AdminAPIKernel"]
    end
    
    subgraph "Application Layer"
        FrontCtrl["FrontController<br/>Request Routing<br/>Context Management"]
        AdminCtrl["AdminController<br/>CRUD Operations<br/>Permission Checks"]
        ModuleSys["Module System<br/>Hook Execution<br/>Module Lifecycle"]
        FormSys["Form System<br/>DataProviders<br/>FormHandlers"]
    end
    
    subgraph "Domain Layer"
        CoreModels["Core Models<br/>Product, Category<br/>Customer, Order<br/>Cart, CartRule"]
        Business["Business Logic<br/>Price Calculator<br/>Tax Computation<br/>Stock Management"]
        Hooks["Hook System<br/>actionValidateOrder<br/>displayHeader<br/>Module Events"]
    end
    
    subgraph "Infrastructure Layer"
        ORM["ObjectModel<br/>CRUD Operations<br/>Validation<br/>Multi-lang/Multi-shop"]
        DB["Database<br/>MySQL/MariaDB<br/>ps_* tables"]
        Cache["Cache Layer<br/>File/Redis/Memcached<br/>Module Cache"]
        Files["File Storage<br/>Images, Uploads<br/>Theme Assets"]
    end
    
    subgraph "Cross-Cutting"
        Symfony["Symfony Components<br/>DI Container<br/>Event Dispatcher<br/>Form Framework"]
        Tools["Utilities<br/>ToolsCore<br/>Link, Dispatcher<br/>Configuration"]
        I18n["Localization<br/>Language<br/>Currency<br/>Translation"]
    end
    
    FO --> FrontCtrl
    BO --> AdminCtrl
    API --> AdminCtrl
    
    FrontCtrl --> CoreModels
    AdminCtrl --> CoreModels
    FrontCtrl --> Business
    AdminCtrl --> Business
    
    AdminCtrl --> FormSys
    FormSys --> CoreModels
    
    ModuleSys --> Hooks
    CoreModels --> Hooks
    
    CoreModels --> ORM
    Business --> ORM
    ORM --> DB
    
    Business --> Cache
    ORM --> Cache
    
    FO --> Files
    BO --> Files
    
    FrontCtrl --> Tools
    AdminCtrl --> Tools
    ModuleSys --> Symfony
    FormSys --> Symfony
    
    ORM --> I18n
    FrontCtrl --> I18n
    AdminCtrl --> I18n
```

The **Presentation Layer** separates customer-facing front office from administrative back office interfaces. The **Application Layer** handles request routing via `FrontController` [classes/controller/FrontController.php:19-20]() and `AdminController` [classes/controller/AdminController.php:23-24](). The **Domain Layer** contains core business models like `Product` [classes/Product.php:27-28]() and `Cart` [classes/Cart.php:26-27](). The **Infrastructure Layer** manages persistence via `ObjectModel` ORM and database access.

Sources: [classes/Product.php:27-236](), [classes/Cart.php:26-141](), [classes/controller/FrontController.php:19-165](), [classes/controller/AdminController.php:23-234]()

## Core E-commerce Transaction Flow

The following diagram illustrates the complete customer purchase journey from browsing products to order confirmation:

**Customer Purchase Flow**

```mermaid
sequenceDiagram
    participant Customer
    participant ProductCtrl as "ProductController"
    participant Cart as "CartCore"
    participant CartRule as "CartRuleCore"
    participant OrderCtrl as "OrderController"
    participant PaymentMod as "PaymentModule"
    participant Stock as "StockAvailable"
    
    Customer->>ProductCtrl: "Browse product"
    ProductCtrl->>ProductCtrl: "init()<br/>(load product data)"
    ProductCtrl-->>Customer: "Display product page"
    
    Customer->>Cart: "Add to cart"
    Cart->>Cart: "Calculate totals"
    Cart->>CartRule: "Apply discount rules"
    CartRule->>CartRule: "Validate restrictions"
    CartRule-->>Cart: "Discount applied"
    
    Customer->>OrderCtrl: "Begin checkout"
    OrderCtrl->>OrderCtrl: "Process steps"
    
    Customer->>PaymentMod: "Submit payment"
    PaymentMod->>PaymentMod: "validateOrder()"
    PaymentMod->>Stock: "Update stock levels"
    PaymentMod-->>Customer: "Order confirmation"
```

Product interaction is managed by `ProductController` [controllers/front/ProductController.php:20-21](), which handles preview modes and canonical redirections [controllers/front/ProductController.php:61-102](). The `CartCore` class [classes/Cart.php:26-27]() manages product additions and calculations, while `CartRuleCore` [classes/CartRule.php:18-19]() handles discounts and promotions. The transaction concludes with `PaymentModule::validateOrder()`, which updates inventory and creates the order.

Sources: [controllers/front/ProductController.php:20-160](), [classes/Cart.php:26-141](), [classes/CartRule.php:18-157](), [classes/Product.php:27-117]()

## Admin Backend Architecture

The admin backend uses a hierarchical controller system with UI generation helpers:

**Admin Backend Structure**

```mermaid
graph TB
    subgraph "Admin Entry Points"
        Login["Login & Permissions<br/>Employee Profile"]
        Nav["Navigation<br/>AdminController::initToolbar()"]
    end
    
    subgraph "Controller Layer"
        AC["AdminControllerCore<br/>renderList()<br/>renderForm()"]
        AIC["AdminImportControllerCore<br/>CSV/Excel Import"]
        ATC["AdminTranslationsControllerCore<br/>Language Packs"]
    end
    
    subgraph "Helper System"
        HL["HelperList<br/>Table Generation"]
        HF["HelperForm<br/>Form Generation"]
        HO["HelperOptions<br/>Config Generation"]
    end
    
    subgraph "Template Layer"
        Header["header.tpl<br/>Admin Navigation"]
        Content["content.tpl<br/>Main View Area"]
    end
    
    AC --> AIC
    AC --> ATC
    
    AIC --> HL
    ATC --> HF
    
    HL --> Content
    HF --> Content
    HO --> Content
    
    Login --> Nav
    Nav --> AC
```

Specialized controllers extend `AdminControllerCore` [classes/controller/AdminController.php:23-24]() to handle different business areas. For example, `AdminImportControllerCore` [controllers/admin/AdminImportController.php:22-23]() manages CSV/Excel imports for products and customers, while `AdminTranslationsControllerCore` [controllers/admin/AdminTranslationsController.php:11-12]() manages the internationalization system. These controllers use `Helper` classes to render standardized UI components.

Sources: [classes/controller/AdminController.php:23-234](), [controllers/admin/AdminImportController.php:22-136](), [controllers/admin/AdminTranslationsController.php:11-144]()

## Core Architecture and Bootstrapping

PrestaShop 9 continues the migration towards a modern Symfony-based architecture. The application initialization integrates the legacy core with the Symfony `AppKernel`. The `ContainerFinder` [classes/Tools.php:9]() and `SymfonyContainer` [classes/Tools.php:10]() classes facilitate access to the Symfony Dependency Injection Container from the legacy codebase.

For details, see [Core Architecture and Bootstrapping](#1.1).

Sources: [classes/Tools.php:9-10]()

## Module and Hook System

Extensibility is achieved through a robust module system [classes/module/Module.php:34-35](). Modules can register to "Hooks" [classes/Hook.php:18-19]() to inject code or content into specific execution points in the core application. The `ModuleCore` class [classes/module/Module.php:34-35]() defines the base structure and lifecycle for all modules. The `HookCore` class [classes/Hook.php:18-19]() manages hook registration, execution, and module association.

For details, see [Module and Hook System](#1.2).

Sources: [classes/module/Module.php:34-35](), [classes/Hook.php:18-19]()

## Installation, Build and Release Tooling

PrestaShop provides various tools for development, installation, and release management. The `install-dev` directory contains the installer flow. Development environments can be set up using Docker and Makefiles. Release builds are managed through scripts in `tools/build`, and frontend assets are processed by Webpack.

For details, see [Installation, Build and Release Tooling](#1.3).

Sources: [install-dev/install_version.php:1-14](), [README.md:47-82]()

## Multi-Shop and Localization

PrestaShop supports multi-shop environments where a single installation can run multiple distinct stores. This is managed through the `Shop` [classes/shop/Shop.php]() and `ShopGroup` classes. Localization is handled via `Language` [classes/Language.php:23-24]() and `Currency` [classes/Currency.php:8-9]() entities, supporting translations and regional settings. The `AdminTranslationsControllerCore` [controllers/admin/AdminTranslationsController.php:11-12]() manages the translation process, including language packs.

Sources: [classes/shop/Shop.php:31-209](), [classes/Language.php:23-24](), [classes/Currency.php:8-9](), [controllers/admin/AdminTranslationsController.php:11-12]()

## Development Environment and Dependencies

PrestaShop is built on modern PHP practices with dependencies managed through Composer:

**Core Dependencies:**
- **Symfony 6.4** - Framework foundation [composer.json:148-149]()
- **Doctrine ORM 2.15** - Database abstraction [composer.json:38]()
- **API Platform 3.4** - REST API framework [composer.json:29]()
- **Smarty 4.3** - Template engine [composer.json:131]()

The `composer.json` [composer.json:1-343]() and `composer.lock` [composer.lock:1-18617]() files define the project's dependencies and their exact versions. The minimum PHP version required is 8.1 [composer.json:17]().

Sources: [composer.json:1-343](), [composer.lock:1-18617]()

---

