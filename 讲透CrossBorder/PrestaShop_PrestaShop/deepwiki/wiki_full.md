# Page: Introduction to PrestaShop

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

# Page: Core Architecture and Bootstrapping

# Core Architecture and Bootstrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/ideas.yml](.github/DISCUSSION_TEMPLATE/ideas.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/SECURITY.md](.github/SECURITY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [admin-dev/themes/new-theme/js/app/README.md](admin-dev/themes/new-theme/js/app/README.md)
- [admin-dev/themes/new-theme/scss/pages/_compromised.scss](admin-dev/themes/new-theme/scss/pages/_compromised.scss)
- [app/AppKernel.php](app/AppKernel.php)
- [app/config/config.yml](app/config/config.yml)
- [app/config/config_dev.yml](app/config/config_dev.yml)
- [app/config/config_legacy.yml](app/config/config_legacy.yml)
- [app/config/config_prod.yml](app/config/config_prod.yml)
- [app/config/config_test.yml](app/config/config_test.yml)
- [app/config/doctrine.yml](app/config/doctrine.yml)
- [app/config/parameters.yml.dist](app/config/parameters.yml.dist)
- [app/config/set_parameters.php](app/config/set_parameters.php)
- [classes/Context.php](classes/Context.php)
- [classes/Cookie.php](classes/Cookie.php)
- [classes/CustomerSession.php](classes/CustomerSession.php)
- [classes/EmployeeSession.php](classes/EmployeeSession.php)
- [classes/PrestaShopCollection.php](classes/PrestaShopCollection.php)
- [classes/Smarty/SmartyLazyRegister.php](classes/Smarty/SmartyLazyRegister.php)
- [classes/Translate.php](classes/Translate.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/autoload.php](config/autoload.php)
- [config/bootstrap.php](config/bootstrap.php)
- [config/config.inc.php](config/config.inc.php)
- [config/defines.inc.php](config/defines.inc.php)
- [config/defines_uri.inc.php](config/defines_uri.inc.php)
- [config/services/admin/services_dev.yml](config/services/admin/services_dev.yml)
- [config/services/admin/services_prod.yml](config/services/admin/services_prod.yml)
- [config/services/common.yml](config/services/common.yml)
- [config/services/front/services_dev.yml](config/services/front/services_dev.yml)
- [config/services/front/services_prod.yml](config/services/front/services_prod.yml)
- [config/smarty.config.inc.php](config/smarty.config.inc.php)
- [config/smartyadmin.config.inc.php](config/smartyadmin.config.inc.php)
- [config/smartyfront.config.inc.php](config/smartyfront.config.inc.php)
- [docs/CHANGELOG.txt](docs/CHANGELOG.txt)
- [install-dev/install_version.php](install-dev/install_version.php)
- [src/Adapter/Category/CategoriesProviderBuilder.php](src/Adapter/Category/CategoriesProviderBuilder.php)
- [src/Adapter/Container/ContainerBuilderExtensionInterface.php](src/Adapter/Container/ContainerBuilderExtensionInterface.php)
- [src/Adapter/Container/ContainerParametersExtension.php](src/Adapter/Container/ContainerParametersExtension.php)
- [src/Adapter/Container/DoctrineBuilderExtension.php](src/Adapter/Container/DoctrineBuilderExtension.php)
- [src/Adapter/ContainerBuilder.php](src/Adapter/ContainerBuilder.php)
- [src/Adapter/Employee/ContextEmployeeProvider.php](src/Adapter/Employee/ContextEmployeeProvider.php)
- [src/Adapter/Environment.php](src/Adapter/Environment.php)
- [src/Adapter/Module/Repository/CachedModuleRepository.php](src/Adapter/Module/Repository/CachedModuleRepository.php)
- [src/Adapter/Tab/TabDataProvider.php](src/Adapter/Tab/TabDataProvider.php)
- [src/Core/Domain/Order/QueryResult/OrderSourceForViewing.php](src/Core/Domain/Order/QueryResult/OrderSourceForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderSourcesForViewing.php](src/Core/Domain/Order/QueryResult/OrderSourcesForViewing.php)
- [src/Core/Employee/ContextEmployeeProviderInterface.php](src/Core/Employee/ContextEmployeeProviderInterface.php)
- [src/Core/EnvironmentInterface.php](src/Core/EnvironmentInterface.php)
- [src/Core/Form/ChoiceProvider/TabChoiceProvider.php](src/Core/Form/ChoiceProvider/TabChoiceProvider.php)
- [src/Core/Language/LanguageInterface.php](src/Core/Language/LanguageInterface.php)
- [src/Core/Session/SessionInterface.php](src/Core/Session/SessionInterface.php)
- [src/Core/Version.php](src/Core/Version.php)
- [src/PrestaShopBundle/Controller/Admin/SecurityController.php](src/PrestaShopBundle/Controller/Admin/SecurityController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/StockController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/StockController.php)
- [src/PrestaShopBundle/DependencyInjection/AddOnsConfiguration.php](src/PrestaShopBundle/DependencyInjection/AddOnsConfiguration.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/LoadServicesFromModulesPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/LoadServicesFromModulesPass.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/ModulesDoctrineCompilerPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/ModulesDoctrineCompilerPass.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/RouterPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/RouterPass.php)
- [src/PrestaShopBundle/DependencyInjection/Config/ConfigYamlLoader.php](src/PrestaShopBundle/DependencyInjection/Config/ConfigYamlLoader.php)
- [src/PrestaShopBundle/DependencyInjection/PrestaShopExtension.php](src/PrestaShopBundle/DependencyInjection/PrestaShopExtension.php)
- [src/PrestaShopBundle/Doctrine/DatabaseConnection.php](src/PrestaShopBundle/Doctrine/DatabaseConnection.php)
- [src/PrestaShopBundle/Install/SimplexmlElement.php](src/PrestaShopBundle/Install/SimplexmlElement.php)
- [src/PrestaShopBundle/PrestaShopBundle.php](src/PrestaShopBundle/PrestaShopBundle.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/stocks.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/stocks.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/common.yml](src/PrestaShopBundle/Resources/config/services/adapter/common.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/data_provider.yml](src/PrestaShopBundle/Resources/config/services/adapter/data_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/services.yml](src/PrestaShopBundle/Resources/config/services/adapter/services.yml)
- [src/PrestaShopBundle/Resources/config/services/core/common.yml](src/PrestaShopBundle/Resources/config/services/core/common.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Security/compromised.html.twig](src/PrestaShopBundle/Resources/views/Admin/Security/compromised.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Stock/overview.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Stock/overview.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/sources.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/sources.html.twig)
- [src/PrestaShopBundle/Translation/PrestaShopTranslatorTrait.php](src/PrestaShopBundle/Translation/PrestaShopTranslatorTrait.php)
- [tests/Integration/PrestaShopBundle/TranslationIntegrationTest.php](tests/Integration/PrestaShopBundle/TranslationIntegrationTest.php)
- [tests/Resources/modules/ps_banner/composer.json](tests/Resources/modules/ps_banner/composer.json)
- [tests/Resources/modules/ps_banner/composer.lock](tests/Resources/modules/ps_banner/composer.lock)
- [tests/Resources/modules/ps_banner/config.xml](tests/Resources/modules/ps_banner/config.xml)
- [tests/Resources/modules/ps_banner/index.php](tests/Resources/modules/ps_banner/index.php)
- [tests/Resources/modules/ps_banner/ps_banner.php](tests/Resources/modules/ps_banner/ps_banner.php)
- [tests/Unit/PrestaShopBundle/AppKernelTest.php](tests/Unit/PrestaShopBundle/AppKernelTest.php)

</details>



## Purpose and Scope

This document explains PrestaShop's application initialization process, Symfony framework integration, dependency injection system, and the `ContainerBuilder` architecture. It covers how the application boots, how the Symfony service container is configured, and how legacy code interfaces with modern dependency injection.

PrestaShop is currently in a hybrid state, transitioning from a legacy custom architecture to a modern Symfony-based framework. This document details the mechanisms that allow these two systems to coexist and interact.

## Application Bootstrapping

PrestaShop uses Symfony's kernel architecture to bootstrap the application. The system defines specialized kernels for different contexts, managed primarily through the `AppKernel` class.

### Kernel Architecture

Title: **PrestaShop Kernel Hierarchy and Service Container Integration**

```mermaid
graph TD
    subgraph "Kernel Hierarchy"
        SymfonyKernel["Symfony\\Component\\HttpKernel\\Kernel"]
        SymfonyKernel --> AppKernel["AppKernel"]
        AppKernel --> AdminKernel["AdminKernel"]
        AppKernel --> FrontKernel["FrontKernel"]
        AppKernel --> AdminAPIKernel["AdminAPIKernel"]
    end

    subgraph "Container Building"
        AppKernel --> ContainerBuilder["Symfony\\Component\\DependencyInjection\\ContainerBuilder"]
        ContainerBuilder --> RegisterBundles["registerBundles()"]
        ContainerBuilder --> RegisterExtensions["Bundle Extensions"]
        ContainerBuilder --> LoadServices["Load service definitions"]
        ContainerBuilder --> CompilerPasses["Compiler Passes"]
    end

    subgraph "Service Container"
        LoadServices --> CoreServices["Core Symfony Services"]
        LoadServices --> BundleServices["Bundle Services"]
        LoadServices --> ModuleServices["Module Services"]
        CompilerPasses --> LoadServicesFromModulesPass["LoadServicesFromModulesPass"]
        CompilerPasses --> ModulesDoctrineCompilerPass["ModulesDoctrineCompilerPass"]
    end

    subgraph "Legacy Bridge"
        ModuleServices --> SymfonyContainer["PrestaShop\\PrestaShop\\Adapter\\SymfonyContainer"]
        SymfonyContainer --> LegacyCode["Legacy Classes (ObjectModel, Controllers)"]
    end
```

The `AppKernel` class at [app/AppKernel.php:1-130]() extends Symfony's `Kernel` and coordinates the entire application initialization process. It registers bundles, configures the dependency injection container, and sets up compiler passes that load module services.

Sources:
- [app/AppKernel.php:1-130]()
- [composer.json:148-151]()

### Bootstrap Process

The initialization of a PrestaShop request involves several layers of configuration files and class initializations.

Title: **Application Initialization Sequence**

```mermaid
sequenceDiagram
    participant Request as "HTTP Request"
    participant Config as "config/config.inc.php"
    participant Bootstrap as "config/bootstrap.php"
    participant Kernel as "AppKernel"
    participant Container as "Service Container"
    participant Shop as "Shop::initialize()"

    Request->>Config: "Entry point (index.php)"
    Config->>Bootstrap: "require_once bootstrap.php"
    Config->>Kernel: "Initialize Symfony Kernel"
    Kernel->>Container: "Build & Compile Container"
    Config->>Shop: "Shop::initialize()"
    Shop->>Shop: "Detect Shop Context"
    Config->>Config: "Load Languages & Locales"
    Config->>Config: "Initialize SessionHandler"
```

1.  **Environment Setup**: The process begins in `config/config.inc.php`, which defines basic constants and includes `defines.inc.php` [config/config.inc.php:11-15]().
2.  **Container Building**: The Symfony container is built. The `AppKernel` handles bundle registration and service loading [app/AppKernel.php:27-130]().
3.  **Shop Context**: `Shop::initialize()` is called to determine the current shop context based on the URL [config/config.inc.php:102-108]().
4.  **Localization**: Languages are loaded via `Language::loadLanguages()` and the default country is set in the `Context` [config/config.inc.php:132-136]().
5.  **Session Management**: A `SessionHandler` is instantiated to manage user sessions, replacing legacy native PHP session handling [config/config.inc.php:172-181]().

Sources:
- [config/config.inc.php:1-173]()
- [app/AppKernel.php:27-130]()

## Dependency Management with Composer

PrestaShop manages dependencies through Composer, integrating Symfony 6.4 components with specialized e-commerce libraries.

### Core Dependencies

Title: **Key Composer Dependencies by Category**

| Category | Key Packages | Version | Purpose |
|----------|-------------|---------|---------|
| **Symfony Framework** | `symfony/http-kernel` | ~6.4.0 | HTTP request/response handling [composer.json:152]() |
| | `symfony/dependency-injection` | ~6.4.0 | Service container and DI [composer.json:138]() |
| | `symfony/framework-bundle` | ~6.4.0 | Core Symfony integration [composer.json:149]() |
| **API Layer** | `api-platform/core` | ^3.4 | RESTful API framework [composer.json:29]() |
| **Database** | `doctrine/orm` | ^2.15 | Object-relational mapping [composer.json:38]() |
| **Template Engines** | `smarty/smarty` | ^4.3.1 | Legacy template engine [composer.json:131]() |
| | `symfony/twig-bundle` | ~6.4.0 | Modern Symfony templates [composer.json:175]() |

Sources:
- [composer.json:16-189]()
- [composer.lock:9-37]()

## Symfony Service Container and Dependency Injection

The service container is the backbone of the modern PrestaShop architecture. It is configured via YAML files and modified by Compiler Passes.

### Configuration Loading

The main configuration is defined in `app/config/config.yml`, which imports parameters, services, and bundle-specific configurations [app/config/config.yml:1-7]().

Key parameters include:
- `translator.class`: `PrestaShopBundle\Translation\Translator` [app/config/config.yml:11]()
- `prestashop_views`: Path to the bundle resources [app/config/config.yml:13]()

### Compiler Passes for Modules

PrestaShop uses custom compiler passes to integrate module-provided services into the global container:
- **`LoadServicesFromModulesPass`**: Scans all active modules for a `config/services.yml` file and registers them.
- **`ModulesDoctrineCompilerPass`**: Handles Doctrine entity mapping for modules.

Sources:
- [app/config/config.yml:1-118]()
- [src/PrestaShopBundle/DependencyInjection/Compiler/LoadServicesFromModulesPass.php]()
- [src/PrestaShopBundle/DependencyInjection/Compiler/ModulesDoctrineCompilerPass.php]()

## Legacy Bridge and Context

To allow legacy code (like `ObjectModel` or legacy Controllers) to access modern services, PrestaShop uses the `SymfonyContainer` adapter and the `Context` singleton.

### The Context Singleton

The `Context` class [classes/Context.php:32]() holds the state of the current request.

Title: **Context Object and Its Dependencies**

```mermaid
graph TD
    subgraph "ContextCore [classes/Context.php]"
        Context["Context::getContext()"]
        Context --> Cart["cart: Cart"]
        Context --> Customer["customer: Customer"]
        Context --> Employee["employee: Employee"]
        Context --> Cookie["cookie: Cookie"]
        Context --> Shop["shop: Shop"]
        Context --> Language["language: Language"]
        ContextInstance["Context Instance"]
    end

    subgraph "Service Access"
        ContextInstance --> Container["container: ContainerInterface"]
        ContextInstance --> Translator["translator: Translator"]
    end
```

The `Context` provides access to the Symfony container via `$this->container` [classes/Context.php:95](), allowing legacy code to pull services manually when dependency injection is not possible.

Sources:
- [classes/Context.php:32-108]()
- [config/config.inc.php:99-103]()

### Smarty Integration

PrestaShop continues to use Smarty for the Front Office and parts of the Back Office. The initialization of Smarty occurs in `config/smarty.config.inc.php`.

Key core classes are registered within Smarty to allow access to constants and static methods directly in templates:
- `Configuration`, `Context`, `Tools`, `Product` [config/smarty.config.inc.php:26-34]().

Sources:
- [config/smarty.config.inc.php:1-34]()

## Translation System

PrestaShop implements a hybrid translation system. Legacy translations use PHP arrays (e.g., `$_LANG`), while modern translations use Symfony's Translation component.

The `Translate` class bridges these systems:
- `getModuleTranslation()`: Attempts to find translations in legacy PHP files within the module or theme, then falls back to the Symfony Translator [classes/Translate.php:68-178]().
- The Symfony Translator is configured with multiple paths, including module translation paths [app/config/config.yml:51-53]().

Sources:
- [classes/Translate.php:68-178]()
- [app/config/config.yml:51-53]()

---

# Page: Module and Hook System

# Module and Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl)
- [admin-dev/themes/new-theme/js/components/module-card.ts](admin-dev/themes/new-theme/js/components/module-card.ts)
- [admin-dev/themes/new-theme/js/pages/module/controller.js](admin-dev/themes/new-theme/js/pages/module/controller.js)
- [admin-dev/themes/new-theme/scss/components/_modulescards.scss](admin-dev/themes/new-theme/scss/components/_modulescards.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_alert.scss](admin-dev/themes/new-theme/scss/components/_ps_alert.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_dropdown.scss](admin-dev/themes/new-theme/scss/components/_ps_dropdown.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_number.scss](admin-dev/themes/new-theme/scss/components/_ps_number.scss)
- [admin-dev/themes/new-theme/scss/mixins/_cards.scss](admin-dev/themes/new-theme/scss/mixins/_cards.scss)
- [admin-dev/themes/new-theme/scss/mixins/_hover.scss](admin-dev/themes/new-theme/scss/mixins/_hover.scss)
- [admin-dev/themes/new-theme/scss/mixins/_stars.scss](admin-dev/themes/new-theme/scss/mixins/_stars.scss)
- [admin-dev/themes/new-theme/scss/pages/_modules.scss](admin-dev/themes/new-theme/scss/pages/_modules.scss)
- [classes/Currency.php](classes/Currency.php)
- [classes/Hook.php](classes/Hook.php)
- [classes/Language.php](classes/Language.php)
- [classes/LocalizationPack.php](classes/LocalizationPack.php)
- [classes/Tools.php](classes/Tools.php)
- [classes/module/Module.php](classes/module/Module.php)
- [controllers/admin/AdminImportController.php](controllers/admin/AdminImportController.php)
- [controllers/admin/AdminTranslationsController.php](controllers/admin/AdminTranslationsController.php)
- [install-dev/data/xml/hook.xml](install-dev/data/xml/hook.xml)
- [install-dev/data/xml/hook_alias.xml](install-dev/data/xml/hook_alias.xml)
- [src/Adapter/Module/AdminModuleDataProvider.php](src/Adapter/Module/AdminModuleDataProvider.php)
- [src/Adapter/Module/Configuration/ModuleComplexConfigurationInterface.php](src/Adapter/Module/Configuration/ModuleComplexConfigurationInterface.php)
- [src/Adapter/Module/Configuration/ModuleSelfConfigurator.php](src/Adapter/Module/Configuration/ModuleSelfConfigurator.php)
- [src/Adapter/Module/Module.php](src/Adapter/Module/Module.php)
- [src/Adapter/Module/ModuleDataProvider.php](src/Adapter/Module/ModuleDataProvider.php)
- [src/Adapter/Module/PaymentModuleListProvider.php](src/Adapter/Module/PaymentModuleListProvider.php)
- [src/Adapter/Module/Tab/ModuleTabManagementSubscriber.php](src/Adapter/Module/Tab/ModuleTabManagementSubscriber.php)
- [src/Adapter/Module/Tab/ModuleTabRegister.php](src/Adapter/Module/Tab/ModuleTabRegister.php)
- [src/Adapter/Module/Tab/ModuleTabUnregister.php](src/Adapter/Module/Tab/ModuleTabUnregister.php)
- [src/Core/Addon/Module/ModuleManagerBuilder.php](src/Core/Addon/Module/ModuleManagerBuilder.php)
- [src/Core/Form/ChoiceProvider/ModuleByNameChoiceProvider.php](src/Core/Form/ChoiceProvider/ModuleByNameChoiceProvider.php)
- [src/Core/Module/EventSubscriber.php](src/Core/Module/EventSubscriber.php)
- [src/Core/Module/ModuleCollection.php](src/Core/Module/ModuleCollection.php)
- [src/Core/Module/ModuleManager.php](src/Core/Module/ModuleManager.php)
- [src/Core/Module/ModuleManagerInterface.php](src/Core/Module/ModuleManagerInterface.php)
- [src/Core/Module/ModuleRepository.php](src/Core/Module/ModuleRepository.php)
- [src/Core/Module/ModuleRepositoryInterface.php](src/Core/Module/ModuleRepositoryInterface.php)
- [src/Core/Module/SourceHandler/SourceHandlerFactory.php](src/Core/Module/SourceHandler/SourceHandlerFactory.php)
- [src/Core/Module/SourceHandler/SourceHandlerInterface.php](src/Core/Module/SourceHandler/SourceHandlerInterface.php)
- [src/Core/Module/SourceHandler/SourceHandlerNotFoundException.php](src/Core/Module/SourceHandler/SourceHandlerNotFoundException.php)
- [src/Core/Module/SourceHandler/TarSourceHandler.php](src/Core/Module/SourceHandler/TarSourceHandler.php)
- [src/Core/Module/SourceHandler/ZipSourceHandler.php](src/Core/Module/SourceHandler/ZipSourceHandler.php)
- [src/PrestaShopBundle/Command/LegacyLinkLinterCommand.php](src/PrestaShopBundle/Command/LegacyLinkLinterCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/AdminAPIController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/AdminAPIController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportDataConfigurationController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportDataConfigurationController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/PermissionController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/PermissionController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php](src/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/ModuleController.php](src/PrestaShopBundle/Controller/Admin/Improve/ModuleController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Modules/AlertsController.php](src/PrestaShopBundle/Controller/Admin/Improve/Modules/AlertsController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Modules/ModuleAbstractController.php](src/PrestaShopBundle/Controller/Admin/Improve/Modules/ModuleAbstractController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Modules/UpdatesController.php](src/PrestaShopBundle/Controller/Admin/Improve/Modules/UpdatesController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/BusinessEntity/BusinessEntitiesController.php](src/PrestaShopBundle/Controller/Admin/Sell/BusinessEntity/BusinessEntitiesController.php)
- [src/PrestaShopBundle/Controller/Api/Improve/Design/PositionsController.php](src/PrestaShopBundle/Controller/Api/Improve/Design/PositionsController.php)
- [src/PrestaShopBundle/Entity/Repository/TabRepository.php](src/PrestaShopBundle/Entity/Repository/TabRepository.php)
- [src/PrestaShopBundle/Event/ModuleManagementEvent.php](src/PrestaShopBundle/Event/ModuleManagementEvent.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/admin_api.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/admin_api.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/extra_property_definition.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/extra_property_definition.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/positions.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/positions.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/modules/_modules.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/modules/_modules.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/business_entity/business_entities.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/business_entity/business_entities.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/business_entity/customer_b2b.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/business_entity/customer_b2b.yml)
- [src/PrestaShopBundle/Resources/config/services.yml](src/PrestaShopBundle/Resources/config/services.yml)
- [src/PrestaShopBundle/Resources/config/services/core/b2b.yml](src/PrestaShopBundle/Resources/config/services/core/b2b.yml)
- [src/PrestaShopBundle/Resources/config/services/core/module.yml](src/PrestaShopBundle/Resources/config/services/core/module.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/HelpBox/helpbox.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/HelpBox/helpbox.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Component/Layout/toolbar.html.twig](src/PrestaShopBundle/Resources/views/Admin/Component/Layout/toolbar.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/positions.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/positions.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_button.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_button.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_menu.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_menu.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/card_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/card_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_bulk.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_bulk.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories_catalog.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories_catalog.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_status.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_status.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_configure.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_configure.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_update.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_update.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/menu_top.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/menu_top.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/common.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/common.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/manage.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/manage.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/BusinessEntity/Blocks/View/company_summary.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/BusinessEntity/Blocks/View/company_summary.html.twig)
- [src/PrestaShopBundle/Routing/Linter/LegacyLinkLinter.php](src/PrestaShopBundle/Routing/Linter/LegacyLinkLinter.php)
- [src/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProvider.php](src/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProvider.php)
- [src/PrestaShopBundle/Twig/Component/NavBar.php](src/PrestaShopBundle/Twig/Component/NavBar.php)
- [src/PrestaShopBundle/Twig/Component/Toolbar.php](src/PrestaShopBundle/Twig/Component/Toolbar.php)
- [src/PrestaShopBundle/Twig/Layout/MenuBuilder.php](src/PrestaShopBundle/Twig/Layout/MenuBuilder.php)
- [tests/Integration/Core/Module/ModuleRepositoryTest.php](tests/Integration/Core/Module/ModuleRepositoryTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/BusinessEntity/BusinessEntityControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/BusinessEntity/BusinessEntityControllerTest.php)
- [tests/Resources/Resetter/BusinessEntityResetter.php](tests/Resources/Resetter/BusinessEntityResetter.php)
- [tests/Resources/dummyFile/valid_module.tar.gz](tests/Resources/dummyFile/valid_module.tar.gz)
- [tests/Unit/Adapter/Module/Configuration/ModuleSelfConfiguratorTest.php](tests/Unit/Adapter/Module/Configuration/ModuleSelfConfiguratorTest.php)
- [tests/Unit/Adapter/Module/Tab/ModuleTabRegisterTest.php](tests/Unit/Adapter/Module/Tab/ModuleTabRegisterTest.php)
- [tests/Unit/Core/Module/ModuleManagerTest.php](tests/Unit/Core/Module/ModuleManagerTest.php)
- [tests/Unit/Core/Module/ModuleRepositoryTest.php](tests/Unit/Core/Module/ModuleRepositoryTest.php)
- [tests/Unit/Core/Module/SourceHandler/TarSourceHandlerTest.php](tests/Unit/Core/Module/SourceHandler/TarSourceHandlerTest.php)
- [tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProviderTest.php](tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProviderTest.php)
- [tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/fixtures/categories.yml](tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/fixtures/categories.yml)

</details>



## Purpose and Scope

This document explains PrestaShop's module and hook extensibility system. It covers the module lifecycle (installation, upgrade, activation, deactivation, and uninstallation), hook registration and execution mechanisms, service loading through Symfony's dependency injection container, and how modules integrate with the core application.

For information about how controllers work, see [5. Controllers and Request Handling](). For information about the Symfony integration and bootstrapping, see [1.1. Core Architecture and Bootstrapping]().

---

## Module Lifecycle Overview

Modules in PrestaShop follow a defined lifecycle managed by the `Module` class. Each module must extend `ModuleCore` and implement required methods for installation, configuration, and hook handling.

### Module States

A module can exist in several states:

| State | Description | Database Presence | File Presence |
|-------|-------------|-------------------|---------------|
| **Present** | Module files exist in `/modules/` directory | No | Yes |
| **Installed** | Module registered in `ps_module` table | Yes (`active=0` or `1`) | Yes |
| **Active** | Module installed and enabled | Yes (`active=1`) + `ps_module_shop` entry | Yes |
| **Uninstalled** | Module removed from database but files remain | No | Yes |

### Module Lifecycle Flow

```mermaid
stateDiagram-v2
    [*] --> Present: Module files uploaded
    Present --> Installed: install()
    Installed --> Active: enable()
    Active --> Installed: disable()
    Installed --> Present: uninstall()
    Present --> [*]: Files deleted
    
    Active --> Upgraded: runUpgradeModule()
    Upgraded --> Active: Upgrade complete
    
    note right of Installed
        "Module" in "ps_module" table
        Hooks registered in "ps_hook_module"
    end note
    
    note right of Active
        "Module" in "ps_module_shop"
        Hooks executable
    end note
```

Sources: [classes/module/Module.php:378-517](), [classes/module/Module.php:161-164]()

### Installation Process

The installation process involves several steps managed by `Module::install()` [classes/module/Module.php:378-517]():

```mermaid
sequenceDiagram
    participant Admin
    participant Module as "ModuleCore::install()"
    participant Hook as "Hook::exec()"
    participant Database as "Db::getInstance()"
    participant PermissionSys as "Permission"
    
    Admin->>Module: install()
    Module->>Hook: exec("actionModuleInstallBefore")
    
    Module->>Module: Validate module name
    Module->>Module: checkCompliancy()
    Module->>Module: Check dependencies
    
    alt Module already installed
        Module-->>Admin: Error: Already installed
    end
    
    Module->>Module: Check override conflicts
    Module->>Module: installControllers()
    
    Module->>Database: INSERT INTO ps_module
    Database-->>Module: Return id_module
    
    Module->>Module: enable() for current shops
    
    Module->>PermissionSys: Create CRUD permissions
    Note over PermissionSys: CREATE, READ, UPDATE, DELETE<br/>via Permission::addModulePermissions()
    
    Module->>Hook: exec("actionModuleInstallAfter")
    
    Module-->>Admin: Installation complete
```

**Key operations during installation:**

1.  **Validation**: Module name validation via `Validate::isModuleName()` [classes/module/Module.php:399]().
2.  **Compliancy Check**: Verify PrestaShop version compatibility using `$ps_versions_compliancy` [classes/module/Module.php:406-410]().
3.  **Dependency Check**: Ensure required modules in `$dependencies` are installed [classes/module/Module.php:413-425]().
4.  **Override Conflict Detection**: Check for file conflicts using `ModuleOverrideChecker` [classes/module/Module.php:436-444]().
5.  **Database Registration**: Insert into `ps_module` table [classes/module/Module.php:454-468]().
6.  **Permission Creation**: Generate authorization roles for module CRUD operations [classes/module/Module.php:479-494]().

Sources: [classes/module/Module.php:378-517](), [classes/module/Module.php:41-44]()

### Module Upgrade Process

Module upgrades are handled through `Module::runUpgradeModule()` [classes/module/Module.php:807-862]().

```mermaid
flowchart TD
    Start["ModuleCore::initUpgradeModule()"] --> CheckVersion{"database_version<br/>!=<br/>version?"}
    CheckVersion -->|No| NoUpgrade["No upgrade needed"]
    CheckVersion -->|Yes| NeedUpgrade["ModuleCore::needUpgrade()"]
    
    NeedUpgrade --> LoadFiles["loadUpgradeVersionList()"]
    LoadFiles --> ScanUpgradeDir["Scan /upgrade/ directory"]
    ScanUpgradeDir --> FindFiles["Find upgrade-X.Y.Z.php files"]
    
    FindFiles --> Execute["ModuleCore::runUpgradeModule()"]
    Execute --> Loop["For each upgrade file"]
    Loop --> CallFunc["Call upgrade_module_X_Y_Z()"]
    CallFunc --> CheckSuccess{"Success?"}
    
    CheckSuccess -->|Yes| UpdateVersion["upgradeModuleVersion()"]
    UpdateVersion --> NextFile["Next file"]
    
    CheckSuccess -->|No| DisableModule["disable() module"]
    
    Loop --> AllDone["All files processed"]
    AllDone --> Hook["exec('actionModuleUpgradeAfter')"]
    
    style CheckVersion fill:#f9f9f9
    style CheckSuccess fill:#f9f9f9
```

Sources: [classes/module/Module.php:590-714](), [classes/module/Module.php:746-764](), [classes/module/Module.php:807-862]()

---

## Hook System Architecture

The hook system allows modules to subscribe to events. PrestaShop distinguishes between **Action Hooks** (logic) and **Display Hooks** (UI).

### Hook Types and Naming Conventions

The `Hook::isDisplayHookName()` method determines if a hook is display-type by checking if the name starts with "display" [classes/Hook.php:164-187]().

**Special Exceptions:**
- `displayHeader` is NOT considered a display hook because it's used for asset injection in the `<head>` tag [classes/Hook.php:178-181]().
- `dashboardData`, `dashboardZoneOne`, `dashboardZoneTwo` ARE display hooks despite naming [classes/Hook.php:169-173]().

Sources: [classes/Hook.php:164-187](), [install-dev/data/xml/hook.xml:119-123]()

### Hook Registration and Database Schema

When a module registers a hook via `Module::registerHook()` [classes/module/Module.php:1225-1290](), it creates entries in the database.

```mermaid
erDiagram
    "ps_hook" ||--o{ "ps_hook_module" : "registered_by"
    "ps_module" ||--o{ "ps_hook_module" : "subscribes_to"
    "ps_shop" ||--o{ "ps_hook_module" : "for_shop"
    
    "ps_hook" {
        int id_hook PK
        string name UK
        string title
        text description
        bool position
        bool active
    }
    
    "ps_hook_module" {
        int id_module FK
        int id_shop FK
        int id_hook FK
        int position
    }
```

Sources: [classes/Hook.php:57-80](), [classes/module/Module.php:160-164]()

### Hook Execution Mechanism

Hook execution is handled by `Hook::exec()` [classes/Hook.php:864-1116]().

```mermaid
flowchart TD
    Start["Hook::exec(hook_name, params)"] --> Normalize["Hook::normalizeHookName()"]
    Normalize --> GetID["Hook::getIdByName()"]
    
    GetID --> FindModules["Hook::getModulesFromHook()"]
    FindModules --> FilterShop["Filter by Context::shop"]
    
    FilterShop --> SortPosition["Sort by position ASC"]
    SortPosition --> Loop["For each module"]
    
    Loop --> GetInstance["Module::getInstanceByName()"]
    GetInstance --> CheckCallable{"isHookCallableOn()?"}
    
    CheckCallable -->|Yes| CallMethod["module->hook{Name}()"]
    CheckCallable -->|No| CheckWidget{"implements WidgetInterface?"}
    
    CheckWidget -->|Yes| CallWidget["module->renderWidget()"]
    
    CallMethod --> Collect["Collect return value"]
    CallWidget --> Collect
    
    Collect --> Loop
    Loop --> IsDisplay{"Hook::isDisplayHookName()?"}
    IsDisplay -->|Yes| Concatenate["Concatenate strings"]
    IsDisplay -->|No| ReturnArray["Return array of results"]
```

Sources: [classes/Hook.php:864-1116](), [classes/Hook.php:143-154]()

---

## Service Loading and Symfony Integration

Modules can define services in `config/services.yml` which are loaded into the Symfony container.

### Service Discovery

PrestaShop uses compiler passes to find module services:
1.  **AppKernel**: Loads services from active modules during kernel boot [app/AppKernel.php:153-184]().
2.  **LoadServicesFromModulesPass**: Discovers services in installed modules [src/PrestaShopBundle/DependencyInjection/Compiler/LoadServicesFromModulesPass.php:40-76]().

### Module Composer Autoloader

The kernel automatically includes `vendor/autoload.php` from modules if present [app/AppKernel.php:273-291]().

```mermaid
flowchart LR
    Kernel["AppKernel"] -->|get| Repo["ModuleRepository"]
    Repo -->|find| ModDir["/modules/{name}/vendor/autoload.php"]
    ModDir -->|include| PHP["PHP Autoloader"]
```

Sources: [app/AppKernel.php:273-291](), [src/Adapter/Module/Repository/ModuleRepository.php:42-157]()

---

## Module Discovery and Repository

The `ModuleRepository` class handles module discovery by scanning the filesystem and querying the database.

### Module Detection Logic

The repository scans `_PS_MODULE_DIR_` for subdirectories [src/Adapter/Module/Repository/ModuleRepository.php:159-225]().

```mermaid
flowchart TD
    Scan["ModuleRepository::scanDirectory()"] --> Loop["Iterate /modules/ subdirs"]
    Loop --> CheckPHP{"{name}.php exists?"}
    CheckPHP -->|Yes| CheckComposer{"composer.json exists?"}
    CheckComposer -->|Yes| ParseType{"type == 'prestashop-module'?"}
    ParseType -->|Yes| Present["Mark as Present"]
    CheckComposer -->|No| Present
    CheckPHP -->|No| Skip["Skip"]
```

Sources: [src/Adapter/Module/Repository/ModuleRepository.php:159-225](), [src/Adapter/Module/Repository/ModuleRepository.php:42-50]()

---

## Module Translation System

Modern modules use XLIFF files located in the `translations/` directory.

### XLIFF Loading

The `TranslatorLanguageLoader` scans for files matching `{ModuleName}{Domain}.{locale}.xlf` [src/PrestaShopBundle/Translation/TranslatorLanguageLoader.php:74-137]().

Sources: [src/PrestaShopBundle/Translation/TranslatorLanguageLoader.php:74-137](), [src/PrestaShopBundle/Translation/TranslatorLanguageLoader.php:41]()

---

## Key Classes and Functions

| Entity | File | Description |
|--------|------|-------------|
| `ModuleCore` | [classes/module/Module.php:31]() | Base class for all modules. |
| `HookCore` | [classes/Hook.php:18]() | Manages hook registration and execution. |
| `ModuleRepository` | [src/Core/Module/ModuleRepository.php:29]() | Handles discovery of modules on disk. |
| `Hook::exec()` | [classes/Hook.php:864]() | Main entry point for triggering a hook. |
| `Module::install()` | [classes/module/Module.php:378]() | Handles module installation logic. |
| `Module::registerHook()` | [classes/module/Module.php:1225]() | Subscribes a module to a specific hook. |

Sources: [classes/module/Module.php:31-152](), [classes/Hook.php:18-80](), [src/Core/Module/ModuleRepository.php:29]()

---

# Page: Installation, Build and Release Tooling

# Installation, Build and Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.docker/Dockerfile](.docker/Dockerfile)
- [.docker/docker_run_git.sh](.docker/docker_run_git.sh)
- [.docker/install/database.sh](.docker/install/database.sh)
- [.docker/wait-for-it.sh](.docker/wait-for-it.sh)
- [.github/actions/setup-env-export-logs/action.yml](.github/actions/setup-env-export-logs/action.yml)
- [.github/actions/setup-env/action.yml](.github/actions/setup-env/action.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/create_diff_for_autoupgrade_pr_label.yml](.github/workflows/create_diff_for_autoupgrade_pr_label.yml)
- [.github/workflows/notify_for_autoupgrade_pr_label.yml](.github/workflows/notify_for_autoupgrade_pr_label.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-workflow.yml](.github/workflows/release-workflow.yml)
- [.github/workflows/validate-pr-metadata.yml](.github/workflows/validate-pr-metadata.yml)
- [.github/workflows/verify_autoupgrade_label_and_approvals.yml](.github/workflows/verify_autoupgrade_label_and_approvals.yml)
- [.github/workflows/verify_diff_for_autoupgrade_pr_label.yml](.github/workflows/verify_diff_for_autoupgrade_pr_label.yml)
- [.gitignore](.gitignore)
- [.header-stamp-config.yml](.header-stamp-config.yml)
- [.header-stamp-osl3-license.txt](.header-stamp-osl3-license.txt)
- [Makefile](Makefile)
- [admin-dev/themes/default/.eslintignore](admin-dev/themes/default/.eslintignore)
- [admin-dev/themes/default/.eslintrc.js](admin-dev/themes/default/.eslintrc.js)
- [admin-dev/themes/default/js/bundle/components/navbar-transition-handler.js](admin-dev/themes/default/js/bundle/components/navbar-transition-handler.js)
- [admin-dev/themes/default/js/theme.js](admin-dev/themes/default/js/theme.js)
- [admin-dev/themes/default/package-lock.json](admin-dev/themes/default/package-lock.json)
- [admin-dev/themes/default/package.json](admin-dev/themes/default/package.json)
- [admin-dev/themes/default/scss/font.scss](admin-dev/themes/default/scss/font.scss)
- [admin-dev/themes/default/webpack.config.js](admin-dev/themes/default/webpack.config.js)
- [admin-dev/themes/new-theme/.eslintrc.js](admin-dev/themes/new-theme/.eslintrc.js)
- [admin-dev/themes/new-theme/.webpack/common.js](admin-dev/themes/new-theme/.webpack/common.js)
- [admin-dev/themes/new-theme/.webpack/dev.js](admin-dev/themes/new-theme/.webpack/dev.js)
- [admin-dev/themes/new-theme/.webpack/prod.js](admin-dev/themes/new-theme/.webpack/prod.js)
- [admin-dev/themes/new-theme/js/components/change-password-handler.ts](admin-dev/themes/new-theme/js/components/change-password-handler.ts)
- [admin-dev/themes/new-theme/js/vue/components/grouped-item-collection/types.d.ts](admin-dev/themes/new-theme/js/vue/components/grouped-item-collection/types.d.ts)
- [admin-dev/themes/new-theme/package-lock.json](admin-dev/themes/new-theme/package-lock.json)
- [admin-dev/themes/new-theme/package.json](admin-dev/themes/new-theme/package.json)
- [admin-dev/themes/new-theme/postcss.config.js](admin-dev/themes/new-theme/postcss.config.js)
- [admin-dev/themes/new-theme/webpack.config.js](admin-dev/themes/new-theme/webpack.config.js)
- [classes/ConfigurationTest.php](classes/ConfigurationTest.php)
- [classes/log/AbstractLogger.php](classes/log/AbstractLogger.php)
- [classes/log/FileLogger.php](classes/log/FileLogger.php)
- [classes/log/PrestaShopLoggerInterface.php](classes/log/PrestaShopLoggerInterface.php)
- [docker-compose.mariadb.yml](docker-compose.mariadb.yml)
- [docker-compose.override.yml.dist](docker-compose.override.yml.dist)
- [docker-compose.yml](docker-compose.yml)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [install-dev/classes/Step.php](install-dev/classes/Step.php)
- [install-dev/classes/StepList.php](install-dev/classes/StepList.php)
- [install-dev/classes/controllerConsole.php](install-dev/classes/controllerConsole.php)
- [install-dev/classes/controllerHttp.php](install-dev/classes/controllerHttp.php)
- [install-dev/classes/datas.php](install-dev/classes/datas.php)
- [install-dev/classes/session.php](install-dev/classes/session.php)
- [install-dev/controllers/console/process.php](install-dev/controllers/console/process.php)
- [install-dev/controllers/http/configure.php](install-dev/controllers/http/configure.php)
- [install-dev/controllers/http/database.php](install-dev/controllers/http/database.php)
- [install-dev/controllers/http/license.php](install-dev/controllers/http/license.php)
- [install-dev/controllers/http/process.php](install-dev/controllers/http/process.php)
- [install-dev/controllers/http/system.php](install-dev/controllers/http/system.php)
- [install-dev/controllers/http/welcome.php](install-dev/controllers/http/welcome.php)
- [install-dev/index.php](install-dev/index.php)
- [install-dev/index_cli.php](install-dev/index_cli.php)
- [install-dev/init.php](install-dev/init.php)
- [install-dev/missing_requirement.php](install-dev/missing_requirement.php)
- [install-dev/theme/config.php](install-dev/theme/config.php)
- [install-dev/theme/img/bg-li-tabs-rtl.png](install-dev/theme/img/bg-li-tabs-rtl.png)
- [install-dev/theme/js/configure.js](install-dev/theme/js/configure.js)
- [install-dev/theme/js/database.js](install-dev/theme/js/database.js)
- [install-dev/theme/js/install.js](install-dev/theme/js/install.js)
- [install-dev/theme/js/license.js](install-dev/theme/js/license.js)
- [install-dev/theme/js/process.js](install-dev/theme/js/process.js)
- [install-dev/theme/js/welcome.js](install-dev/theme/js/welcome.js)
- [install-dev/theme/rtl.css](install-dev/theme/rtl.css)
- [install-dev/theme/view.css](install-dev/theme/view.css)
- [install-dev/theme/views/configure.php](install-dev/theme/views/configure.php)
- [install-dev/theme/views/database.php](install-dev/theme/views/database.php)
- [install-dev/theme/views/footer.php](install-dev/theme/views/footer.php)
- [install-dev/theme/views/header.php](install-dev/theme/views/header.php)
- [install-dev/theme/views/layout.php](install-dev/theme/views/layout.php)
- [install-dev/theme/views/license.php](install-dev/theme/views/license.php)
- [install-dev/theme/views/menu.php](install-dev/theme/views/menu.php)
- [install-dev/theme/views/process.php](install-dev/theme/views/process.php)
- [install-dev/theme/views/system.php](install-dev/theme/views/system.php)
- [install-dev/theme/views/welcome.php](install-dev/theme/views/welcome.php)
- [src/Core/Foundation/Exception/InvalidVersionException.php](src/Core/Foundation/Exception/InvalidVersionException.php)
- [src/Core/Foundation/Version.php](src/Core/Foundation/Version.php)
- [src/Core/Grid/Definition/Factory/Monitoring/EmptyCategoryGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/Monitoring/EmptyCategoryGridDefinitionFactory.php)
- [src/Core/Grid/Query/Monitoring/EmptyCategoryQueryBuilder.php](src/Core/Grid/Query/Monitoring/EmptyCategoryQueryBuilder.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/MonitoringController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/MonitoringController.php)
- [src/PrestaShopBundle/Install/Install.php](src/PrestaShopBundle/Install/Install.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/monitoring.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/monitoring.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/doctrine_query_builder.yml](src/PrestaShopBundle/Resources/config/services/core/grid/doctrine_query_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_data_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_data_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_definition_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_definition_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_factory.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Monitoring/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Monitoring/index.html.twig)
- [src/PrestaShopBundle/Resources/views/base.html.twig](src/PrestaShopBundle/Resources/views/base.html.twig)
- [tests/Unit/Core/Foundation/VersionTest.php](tests/Unit/Core/Foundation/VersionTest.php)
- [themes/package-lock.json](themes/package-lock.json)
- [themes/package.json](themes/package.json)
- [themes/webpack.config.js](themes/webpack.config.js)
- [tools/assets/build.sh](tools/assets/build.sh)
- [tools/assets/wait-build.sh](tools/assets/wait-build.sh)
- [tools/build/.gitignore](tools/build/.gitignore)
- [tools/build/CreateRelease.php](tools/build/CreateRelease.php)
- [tools/build/Exception/BuildException.php](tools/build/Exception/BuildException.php)
- [tools/build/Library/ConsoleWriter.php](tools/build/Library/ConsoleWriter.php)
- [tools/build/Library/InstallUnpacker/classes/BasicFileCache.php](tools/build/Library/InstallUnpacker/classes/BasicFileCache.php)
- [tools/build/Library/InstallUnpacker/classes/ConfigurationValidator.php](tools/build/Library/InstallUnpacker/classes/ConfigurationValidator.php)
- [tools/build/Library/InstallUnpacker/classes/Download.php](tools/build/Library/InstallUnpacker/classes/Download.php)
- [tools/build/Library/InstallUnpacker/classes/InstallManager.php](tools/build/Library/InstallUnpacker/classes/InstallManager.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotDownloadLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotDownloadLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotInstallLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotInstallLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotUnzipLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotUnzipLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/Unzip.php](tools/build/Library/InstallUnpacker/classes/Unzip.php)
- [tools/build/Library/InstallUnpacker/classes/VersionNumber.php](tools/build/Library/InstallUnpacker/classes/VersionNumber.php)
- [tools/build/Library/InstallUnpacker/compile.php](tools/build/Library/InstallUnpacker/compile.php)
- [tools/build/Library/InstallUnpacker/content/IBMPlexSans-Regular.ttf](tools/build/Library/InstallUnpacker/content/IBMPlexSans-Regular.ttf)
- [tools/build/Library/InstallUnpacker/content/installer-static.png](tools/build/Library/InstallUnpacker/content/installer-static.png)
- [tools/build/Library/InstallUnpacker/content/installer.gif](tools/build/Library/InstallUnpacker/content/installer.gif)
- [tools/build/Library/InstallUnpacker/content/jquery-2.2.3.min.js](tools/build/Library/InstallUnpacker/content/jquery-2.2.3.min.js)
- [tools/build/Library/InstallUnpacker/content/js-runner.js](tools/build/Library/InstallUnpacker/content/js-runner.js)
- [tools/build/Library/InstallUnpacker/content/style.css](tools/build/Library/InstallUnpacker/content/style.css)
- [tools/build/Library/InstallUnpacker/index_template.php](tools/build/Library/InstallUnpacker/index_template.php)
- [tools/build/Library/ReleaseCreator.php](tools/build/Library/ReleaseCreator.php)
- [tools/build/Library/Version.php](tools/build/Library/Version.php)
- [tools/build/README.md](tools/build/README.md)
- [tools/build/composer.json](tools/build/composer.json)
- [tools/build/composer.lock](tools/build/composer.lock)
- [tools/build/doc/Install_PrestaShop.html](tools/build/doc/Install_PrestaShop.html)
- [tools/build/phpunit.xml](tools/build/phpunit.xml)
- [tools/build/pre-installer-diagram-src.xml](tools/build/pre-installer-diagram-src.xml)
- [tools/build/pre-installer-diagram.jpg](tools/build/pre-installer-diagram.jpg)
- [tools/build/tests/Unit/Library/InstallUnpacker/classes/VersionNumberTest.php](tools/build/tests/Unit/Library/InstallUnpacker/classes/VersionNumberTest.php)
- [tools/build/tests/Unit/Library/ReleaseCreatorTest.php](tools/build/tests/Unit/Library/ReleaseCreatorTest.php)
- [webservice/index.php](webservice/index.php)

</details>



This page details the various tools and processes involved in installing, building, and releasing PrestaShop. It covers the `install-dev` installer flow, the Docker and Makefile-based development environment, the release build scripts located in `tools/build`, and the asset compilation using Webpack.

## 1. The `install-dev` Installer Flow

The `install-dev` directory contains the PrestaShop installer. This installer guides users through the process of setting up a new PrestaShop instance, including database configuration, shop setup, and initial data population.

### 1.1. Installation Process Overview

The installation process is managed by `install-dev/index.php` for HTTP requests and `install-dev/index_cli.php` for command-line installations. Both entry points utilize a series of controllers to handle different stages of the installation.

The core logic for the installation steps resides in the `PrestaShopBundle\Install\Install` class [src/PrestaShopBundle/Install/Install.php:58-121](). This class orchestrates the various sub-processes like generating configuration files, installing the database, and populating default data.

The HTTP installation flow is handled by `install-dev/controllers/http/process.php` [install-dev/controllers/http/process.php:13-14](). This controller defines a sequence of steps that are executed sequentially.

#### 1.1.1. Installation Steps

The `process()` method in `InstallControllerHttpProcess` [install-dev/controllers/http/process.php:65-124]() outlines the main installation steps:

1.  **`generateSettingsFile`**: Creates the `app/config/parameters.php` file with database connection details and security keys. This step is handled by `processGenerateSettingsFile()` [install-dev/controllers/http/process.php:129-148](), which calls `PrestaShopBundle\Install\Install::generateSettingsFile()` [src/PrestaShopBundle/Install/Install.php:143-199]().
2.  **`installDatabase`**: Sets up the database schema. This is managed by `processInstallDatabase()` [install-dev/controllers/http/process.php:154-161](), which invokes `PrestaShopBundle\Install\Install::installDatabase()`.
3.  **`installDefaultData`**: Populates the database with essential default data (e.g., default shop, languages). This is handled by `processInstallDefaultData()` [install-dev/controllers/http/process.php:167-168]().
4.  **`populateDatabase`**: Adds sample data and configurations. This step is managed by `processPopulateDatabase()`.
5.  **`configureShop`**: Configures the shop settings, including theme processing for RTL languages. This is handled by `processConfigureShop()`.
6.  **`installModules`**: Installs default modules. This is managed by `processInstallModules()`.
7.  **`installTheme`**: Installs the default theme. This is handled by `processInstallTheme()`.
8.  **`installFixtures`**: Installs additional sample data or fixtures if enabled. This is managed by `processInstallFixtures()`.
9.  **`postInstall`**: Executes post-installation tasks. This is handled by `processPostInstall()`.
10. **`finalize`**: Finalizes the installation, typically by removing the installer. This is managed by `processFinalize()`.

Each step updates the `session->process_validated` array to track completion [install-dev/controllers/http/process.php:146-146](). Errors during any step are logged and displayed to the user [install-dev/controllers/http/process.php:102-112]().

#### 1.1.2. Configuration and Session Management

The installer uses a session to maintain state across different steps. The `InstallSession` class [install-dev/classes/session.php]() manages session data, including database credentials, language settings, and validated steps.

The `InstallControllerHttpProcess::initializeContext()` method [install-dev/controllers/http/process.php:41-62]() sets up the necessary PrestaShop context (shop, language, currency, employee) for the installation process to interact with the core system.

#### 1.1.3. System Requirements Check

Before installation, the system checks for various requirements (PHP version, extensions, directory permissions). These checks are performed by the `ConfigurationTestCore` class [classes/ConfigurationTest.php:6-7](). The `getDefaultTests()` method [classes/ConfigurationTest.php:34-72]() defines a comprehensive list of checks, including writable directories [classes/ConfigurationTest.php:228-235]() and PHP extensions [classes/ConfigurationTest.php:120-226]().

```mermaid
graph TD
    A[Start Installation] --> B{HTTP Request to install-dev/index.php};
    B --> C[InstallControllerHttpProcess::init()];
    C --> D[Instantiate PrestaShopBundle\Install\Install];
    D --> E{Loop through installation steps};
    E -- "Step: generateSettingsFile" --> F[processGenerateSettingsFile()];
    F --> G[Install::generateSettingsFile()];
    G -- "Creates app/config/parameters.php" --> H{Settings File Generated?};
    H -- Yes --> I[session->process_validated['generateSettingsFile'] = true];
    I --> J[ajaxJsonAnswer(true)];
    H -- No --> K[ajaxJsonAnswer(false, errors)];
    E -- "Step: installDatabase" --> L[processInstallDatabase()];
    L --> M[Install::installDatabase()];
    M -- "Creates DB Schema" --> N{Database Installed?};
    N -- Yes --> O[session->process_validated['installDatabase'] = true];
    O --> P[ajaxJsonAnswer(true)];
    N -- No --> Q[ajaxJsonAnswer(false, errors)];
    E -- "Step: installDefaultData" --> R[processInstallDefaultData()];
    R --> S[Install::installDefaultData()];
    S -- "Populates default data" --> T{Default Data Installed?};
    T -- Yes --> U[session->process_validated['installDefaultData'] = true];
    U --> V[ajaxJsonAnswer(true)];
    T -- No --> W[ajaxJsonAnswer(false, errors)];
    E -- "..." --> X[Other Installation Steps];
    X --> Y[processFinalize()];
    Y --> Z[End Installation];
```
**Diagram: `install-dev` HTTP Installation Flow**
Sources: [install-dev/index.php](), [install-dev/controllers/http/process.php:13-14](), [install-dev/controllers/http/process.php:65-124](), [install-dev/controllers/http/process.php:129-148](), [install-dev/controllers/http/process.php:154-161](), [install-dev/controllers/http/process.php:167-168](), [src/PrestaShopBundle/Install/Install.php:58-121](), [src/PrestaShopBundle/Install/Install.php:143-199](), [install-dev/classes/session.php](), [install-dev/controllers/http/process.php:41-62](), [classes/ConfigurationTest.php:6-7](), [classes/ConfigurationTest.php:34-72](), [classes/ConfigurationTest.php:228-235](), [classes/ConfigurationTest.php:120-226]()

## 2. Docker and Makefile Development Environment

PrestaShop provides a Docker-based development environment to ensure consistency and ease of setup. The `Makefile` orchestrates common development tasks.

### 2.1. Docker Setup

The `.docker/Dockerfile` defines the Docker image for the PrestaShop environment. It typically includes PHP, web server (Apache/Nginx), and necessary extensions.

The `docker-compose.yml` file defines the multi-container Docker application, including services for:
*   **`web`**: The web server (e.g., Apache) running PrestaShop.
*   **`db`**: The MySQL database.
*   **`php`**: The PHP-FPM service.
*   **`maildev`**: A simple SMTP server for catching outgoing emails during development.

The `docker-compose.override.yml` (ignored by Git [.gitignore:223]()) allows developers to customize their local Docker setup without affecting the main configuration.

The `.docker/docker_run_git.sh` script is used to execute Git commands within the Docker container, ensuring that Git operations are performed in the correct environment.

### 2.2. Makefile Commands

The `Makefile` provides a set of convenient commands for managing the development environment. Common commands include:

*   **`make install`**: Sets up the PrestaShop environment, often involving Docker container startup, dependency installation (Composer, npm), and running the `install-dev` CLI installer.
*   **`make build`**: Triggers the asset compilation process (Webpack).
*   **`make dev`**: Starts the development server and watches for file changes, often used in conjunction with Webpack's watch mode.
*   **`make test`**: Runs the test suite (unit, integration, UI tests).
*   **`make clean`**: Cleans up generated files and caches.

These commands abstract away the complexities of directly interacting with Docker and various build tools.

```mermaid
graph TD
    A[Developer] --> B[Makefile];
    B -- "make install" --> C[docker-compose up -d];
    C --> D[Docker Containers Running];
    D -- "Web, DB, PHP, Maildev" --> E[PrestaShop Application];
    B -- "make build" --> F[Webpack Build Process];
    B -- "make dev" --> G[Webpack Watch Mode];
    B -- "make test" --> H[Test Runner (PHPUnit, Playwright)];
    B -- "make clean" --> I[Cleanup Caches/Generated Files];
```
**Diagram: Docker and Makefile Development Workflow**
Sources: [docker-compose.yml](), [Makefile](), [.docker/Dockerfile](), [.docker/docker_run_git.sh](), [.gitignore:223]()

## 3. Release Build Scripts

The `tools/build` directory contains scripts and utilities used for creating official PrestaShop releases. This process involves packaging the application, ensuring all necessary files are included, and excluding development-specific artifacts.

### 3.1. `CreateRelease.php`

The `tools/build/CreateRelease.php` script is the primary entry point for generating a release package. It automates the process of collecting files, applying necessary transformations, and creating the final archive.

Key functionalities of `CreateRelease.php` include:

*   **File Collection**: Gathers all core PrestaShop files, modules, and themes.
*   **Exclusion of Development Files**: Removes files and directories that are not needed in a production release, such as `.git` directories, `node_modules`, `tests`, and development-specific configuration files. The `.gitignore` file [.gitignore]() provides a comprehensive list of files and directories to be ignored, many of which are also excluded during release builds.
*   **Asset Compilation**: Ensures that all frontend assets (CSS, JavaScript) are compiled and minified for production.
*   **Installer Packaging**: Includes the `install-dev` directory, potentially with modifications for a production installer. The `tools/build/Library/InstallUnpacker/index_template.php` might be used as a template for the production installer.
*   **Archive Creation**: Compresses the collected files into a distributable archive (e.g., `.zip`).

### 3.2. `ReleaseCreator.php`

The `tools/build/Library/ReleaseCreator.php` class likely encapsulates the core logic for creating the release. It would handle tasks such as:

*   Defining the structure of the release package.
*   Managing file copying and exclusion rules.
*   Executing pre- and post-build hooks.

The `tools/build/releases/*` directory is typically used to store the generated release packages [.gitignore:219-220]().

```mermaid
graph TD
    A[Start Release Build] --> B[tools/build/CreateRelease.php];
    B --> C[Collect Core Files, Modules, Themes];
    C --> D[Exclude Dev Files (e.g., .git, node_modules, tests)];
    D --> E[Compile Production Assets (Webpack)];
    E --> F[Package Installer (install-dev)];
    F --> G[Create Release Archive (e.g., .zip)];
    G --> H[Store in tools/build/releases/];
    H --> I[End Release Build];
```
**Diagram: Release Build Process**
Sources: [tools/build/CreateRelease.php](), [tools/build/Library/ReleaseCreator.php](), [.gitignore](), [tools/build/Library/InstallUnpacker/index_template.php](), [.gitignore:219-220]()

## 4. Asset Webpack Builds

PrestaShop uses Webpack to compile and manage its frontend assets (JavaScript, CSS/SCSS, images, fonts) for both the back office (new-theme and default themes) and the front office (themes).

### 4.1. Webpack Configuration

Webpack configurations are typically found in `webpack.config.js` files within the theme directories. For the new back office theme, the main configuration is `admin-dev/themes/new-theme/webpack.config.js` [admin-dev/themes/new-theme/webpack.config.js:15](). This file acts as an entry point, dynamically loading either `prod.js` [admin-dev/themes/new-theme/.webpack/prod.js]() for production builds or `dev.js` [admin-dev/themes/new-theme/.webpack/dev.js]() for development builds based on the `mode` argument.

The `admin-dev/themes/new-theme/.webpack/common.js` [admin-dev/themes/new-theme/.webpack/common.js:38]() file contains shared Webpack configuration, including:

*   **Cache**: Configures filesystem caching for faster rebuilds [admin-dev/themes/new-theme/.webpack/common.js:39-64]().
*   **Externals**: Defines external dependencies like jQuery that are not bundled by Webpack [admin-dev/themes/new-theme/.webpack/common.js:65-67]().
*   **Entry Points**: Specifies the main JavaScript and SCSS files for different pages and components [admin-dev/themes/new-theme/.webpack/common.js:68-146](). These entry points are crucial for Webpack to know which files to process and bundle.
*   **Plugins**: Utilizes various Webpack plugins for tasks such as:
    *   `CleanWebpackPlugin`: Cleans the output directory before each build [admin-dev/themes/new-theme/.webpack/common.js:27]().
    *   `CopyPlugin`: Copies static assets [admin-dev/themes/new-theme/.webpack/common.js:28]().
    *   `VueLoaderPlugin`: Required for processing Vue.js Single File Components [admin-dev/themes/new-theme/.webpack/common.js:29]().
    *   `MiniCssExtractPlugin`: Extracts CSS into separate files [admin-dev/themes/new-theme/.webpack/common.js:30]().
    *   `RemoveEmptyScriptsPlugin`: Removes empty JavaScript files that might result from CSS-only entry points [admin-dev/themes/new-theme/.webpack/common.js:31]().
    *   `ForkTsCheckerWebpackPlugin`: Performs TypeScript type checking in a separate process [admin-dev/themes/new-theme/.webpack/common.js:33]().
    *   `HtmlWebpackPlugin`: Generates HTML files and injects bundles [admin-dev/themes/new-theme/.webpack/common.js:34]().
    *   `FontPreloadPlugin`: Preloads fonts for performance [admin-dev/themes/new-theme/.webpack/common.js:35]().
    *   `CssoWebpackPlugin`: Optimizes CSS [admin-dev/themes/new-theme/.webpack/common.js:36]().

### 4.2. Build Process

The asset build process is triggered by npm scripts defined in `package.json` files. For the new back office theme, `admin-dev/themes/new-theme/package.json` [admin-dev/themes/new-theme/package.json:6-16]() defines:

*   **`npm run build`**: Executes `webpack --progress --mode=production` for a production build [admin-dev/themes/new-theme/package.json:8](). This typically minifies and optimizes assets.
*   **`npm run dev`**: Executes `webpack --progress --watch --mode=development` for a development build with file watching [admin-dev/themes/new-theme/package.json:9]().
*   **`npm run serve`**: Starts a Webpack development server [admin-dev/themes/new-theme/package.json:10]().

Similar `package.json` files exist for the default back office theme (`admin-dev/themes/default/package.json`) and front office themes (`themes/package.json`).

The `tools/assets/build.sh` script is a shell script that orchestrates the asset building for various themes, ensuring that all necessary frontend assets are compiled. It might iterate through theme directories and execute their respective `npm run build` commands.

### 4.3. Dependencies

Frontend dependencies are managed via `package.json` and `package-lock.json` files. For example, `admin-dev/themes/new-theme/package.json` [admin-dev/themes/new-theme/package.json:19-57]() lists various JavaScript libraries (e.g., `vue`, `jquery-ui-dist`, `chart.js`) and development dependencies (e.g., `@babel/core`, `eslint`, `typescript`) [admin-dev/themes/new-theme/package.json:59-120](). The `package-lock.json` [admin-dev/themes/new-theme/package-lock.json]() ensures consistent dependency versions.

```mermaid
graph TD
    A[Developer/CI] --> B[npm run build / npm run dev];
    B --> C[webpack.config.js (admin-dev/themes/new-theme)];
    C -- "Mode: production" --> D[prod.js];
    C -- "Mode: development" --> E[dev.js];
    D & E --> F[common.js];
    F --> G[Entry Points (JS, SCSS)];
    G --> H[Webpack Loaders (e.g., vue-loader, sass-loader, ts-loader)];
    H --> I[Webpack Plugins (e.g., MiniCssExtractPlugin, CleanWebpackPlugin)];
    I --> J[Output Bundles (CSS, JS, Fonts, Images)];
    J --> K[admin-dev/themes/new-theme/public/];
    K --> L[PrestaShop Application];
```
**Diagram: Webpack Asset Build Flow**
Sources: [admin-dev/themes/new-theme/webpack.config.js:15](), [admin-dev/themes/new-theme/.webpack/prod.js](), [admin-dev/themes/new-theme/.webpack/dev.js](), [admin-dev/themes/new-theme/.webpack/common.js:38](), [admin-dev/themes/new-theme/.webpack/common.js:39-64](), [admin-dev/themes/new-theme/.webpack/common.js:65-67](), [admin-dev/themes/new-theme/.webpack/common.js:68-146](), [admin-dev/themes/new-theme/.webpack/common.js:27](), [admin-dev/themes/new-theme/.webpack/common.js:28](), [admin-dev/themes/new-theme/.webpack/common.js:29](), [admin-dev/themes/new-theme/.webpack/common.js:30](), [admin-dev/themes/new-theme/.webpack/common.js:31](), [admin-dev/themes/new-theme/.webpack/common.js:33](), [admin-dev/themes/new-theme/.webpack/common.js:34](), [admin-dev/themes/new-theme/.webpack/common.js:35](), [admin-dev/themes/new-theme/.webpack/common.js:36](), [admin-dev/themes/new-theme/package.json:6-16](), [admin-dev/themes/new-theme/package.json:8](), [admin-dev/themes/new-theme/package.json:9](), [admin-dev/themes/new-theme/package.json:10](), [admin-dev/themes/default/package.json](), [themes/package.json](), [tools/assets/build.sh](), [admin-dev/themes/new-theme/package.json:19-57](), [admin-dev/themes/new-theme/package.json:59-120](), [admin-dev/themes/new-theme/package-lock.json]()

---

# Page: Data Persistence and Core Models

# Data Persistence and Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
- [classes/cache/Cache.php](classes/cache/Cache.php)
- [classes/cache/CacheApc.php](classes/cache/CacheApc.php)
- [classes/cache/CacheMemcache.php](classes/cache/CacheMemcache.php)
- [classes/cache/CacheMemcached.php](classes/cache/CacheMemcached.php)
- [classes/cache/CacheXcache.php](classes/cache/CacheXcache.php)
- [classes/db/Db.php](classes/db/Db.php)
- [classes/db/DbMySQLi.php](classes/db/DbMySQLi.php)
- [classes/db/DbPDO.php](classes/db/DbPDO.php)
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
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/PrestaShopBundle/Install/Database.php](src/PrestaShopBundle/Install/Database.php)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)

</details>



This page explains the data persistence layer of PrestaShop, focusing on the `ObjectModel` pattern, database abstraction, and core business entity models. PrestaShop uses a custom ORM-like layer to manage the lifecycle of business objects and their representation in the MySQL/MariaDB database.

For detailed technical implementation, see the following child pages:
- [ObjectModel and ORM Layer](#2.1) — Detail the `ObjectModel` base class, CRUD operations, validation, and lifecycle hooks.
- [Database Schema and Configuration System](#2.2) — Document the database schema structure, configuration tables, and system settings management.
- [Multi-Shop and Localization Architecture](#2.3) — Explain shop hierarchy, shop context, language management, and multi-shop data associations.
- [Currencies, CLDR and Locale Data](#2.4) — Document the Core/Localization CLDR reader, locale specifications, currency data layers, and the localization/ data directory.

## ObjectModel Pattern

The core of PrestaShop's data persistence is the `ObjectModel` class [classes/ObjectModel.php:24](). Most business entities (Products, Categories, Customers, Carts) inherit from this abstract class to benefit from automated CRUD operations and validation.

### Entity Definition Structure
Each model defines its database mapping through a static `$definition` array [classes/ObjectModel.php:118](). This array specifies the table name, primary key, and field types.

```mermaid
classDiagram
    class ObjectModel {
        +int id
        +static array definition
        +add() bool
        +update() bool
        +delete() bool
        +validateFields() bool
    }
    class Product {
        +string name
        +float price
    }
    class Category {
        +string name
        +int id_parent
    }
    ObjectModel <|-- Product
    ObjectModel <|-- Category
```
Sources: [classes/ObjectModel.php:24-118](), [classes/Product.php:27](), [classes/Category.php:15]()

### Core Business Entities
The following table highlights the primary entities managed via the `ObjectModel` pattern:

| Class | Table | Primary Key | Description |
|-------|-------|-------------|-------------|
| `Product` | `product` | `id_product` | Catalog items and their properties [classes/Product.php:27]() |
| `Category` | `category` | `id_category` | Hierarchical organization of products [classes/Category.php:15]() |
| `Cart` | `cart` | `id_cart` | Customer selection before order [classes/Cart.php:26]() |
| `CartRule` | `cart_rule` | `id_cart_rule` | Discount rules and vouchers [classes/CartRule.php:20]() |
| `Order` | `orders` | `id_order` | Validated purchases and payment info [classes/order/Order.php:10]() |
| `Customer` | `customer` | `id_customer` | User accounts and profiles [classes/Customer.php:15]() |
| `Shop` | `shop` | `id_shop` | Represents a single shop in a multi-shop environment [classes/shop/Shop.php:11]() |

Sources: [classes/Product.php:27](), [classes/Category.php:15](), [classes/Cart.php:26](), [classes/CartRule.php:20](), [classes/order/Order.php:10](), [classes/Customer.php:15](), [classes/shop/Shop.php:11]()

## Database Abstraction Layer

PrestaShop abstracts database interactions through the `Db` class [classes/db/Db.php](). It supports multiple drivers, primarily `DbPDO` [classes/db/DbPDO.php]() and `DbMySQLi` [classes/db/DbMySQLi.php]().

### SQL Execution Flow
The system uses a `DbQuery` builder [classes/db/DbQuery.php]() to programmatically construct SQL statements, ensuring compatibility and security through `pSQL()` (PrestaShop SQL) sanitization.

```mermaid
graph LR
    subgraph "Natural Language Space"
        req["'Get all active products'"]
    end

    subgraph "Code Entity Space"
        controller["AdminController"] --> query["DbQuery"]
        query --> db_exec["Db::getInstance()->executeS()"]
        db_exec --> driver["DbPDO / DbMySQLi"]
        driver --> mysql["MySQL Server"]
    end
    
    req -.-> controller
```
Sources: [classes/db/Db.php](), [classes/db/DbQuery.php]()

## Data Persistence Lifecycle

When an object is persisted (e.g., via `$product->save()`), the `ObjectModel` performs several automated steps:

1.  **Validation**: Checks fields against the `$definition` using `Validate` methods [classes/ObjectModel.php:223]().
2.  **Multishop Handling**: Distributes data to `_shop` tables if `multishop` is enabled in the definition [classes/ObjectModel.php:185]().
3.  **Localization**: Handles `_lang` table insertions for translatable fields [classes/ObjectModel.php:1111]().
4.  **Hooks**: Triggers lifecycle hooks such as `actionObjectProductAddAfter` [classes/ObjectModel.php:1240]().

### CRUD Operations Diagram

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant OM as ObjectModel (Product)
    participant DB as Db Engine
    participant Hook as Hook Manager

    App->>OM: $product->add()
    OM->>OM: validateFields()
    OM->>DB: INSERT INTO PREFIX_product
    OM->>DB: INSERT INTO PREFIX_product_shop
    OM->>DB: INSERT INTO PREFIX_product_lang
    OM->>Hook: actionObjectProductAddAfter
    Hook-->>OM: return
    OM-->>App: true/false
```
Sources: [classes/ObjectModel.php:223](), [classes/ObjectModel.php:185](), [classes/ObjectModel.php:1111](), [classes/ObjectModel.php:1240]()

## Reference Data and Schema

The database schema is initialized during installation via `db_structure.sql` [install-dev/data/db_structure.sql](). It includes complex relationships for features like:
- **Product Packs**: Managed via the `Pack` class [classes/Pack.php]().
- **Specific Pricing**: Discounts and rules in `PREFIX_specific_price` [classes/SpecificPrice.php]().
- **Search Index**: Keyword mapping in `PREFIX_search_word` [classes/Search.php:105]().
- **Multi-shop associations**: Tables like `PREFIX_shop_url` [classes/shop/ShopUrl.php]() and `PREFIX_module_currency` [classes/PaymentModule.php:97]() manage shop-specific data.

### Schema Relationship (High Level)
```mermaid
erDiagram
    PRODUCT ||--o{ CATEGORY : "belongs to"
    PRODUCT ||--o{ COMBINATION : "has"
    CART ||--o{ PRODUCT : "contains"
    ORDER ||--|| CART : "generated from"
    CUSTOMER ||--o{ ADDRESS : "has"
    SHOP ||--o{ PRODUCT : "sells"
    SHOP ||--o{ SHOP_GROUP : "belongs to"
    SHOP ||--o{ SHOP_URL : "has"
    CART_RULE ||--o{ CART : "applies to"
```
Sources: [install-dev/data/db_structure.sql:1-171](), [classes/Pack.php](), [classes/SpecificPrice.php](), [classes/Search.php:105](), [classes/shop/ShopUrl.php](), [classes/PaymentModule.php:97]()

For details on how settings are stored, see [Database Schema and Configuration System](#2.2).

---

# Page: ObjectModel and ORM Layer

# ObjectModel and ORM Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/pages/country/components/zip-code-manager.ts](admin-dev/themes/new-theme/js/pages/country/components/zip-code-manager.ts)
- [admin-dev/themes/new-theme/js/pages/country/country-map.ts](admin-dev/themes/new-theme/js/pages/country/country-map.ts)
- [admin-dev/themes/new-theme/js/pages/country/form/index.ts](admin-dev/themes/new-theme/js/pages/country/form/index.ts)
- [admin-dev/themes/new-theme/js/pages/country/index.ts](admin-dev/themes/new-theme/js/pages/country/index.ts)
- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
- [classes/Validate.php](classes/Validate.php)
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
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/Adapter/Contact/CommandHandler/AddContactHandler.php](src/Adapter/Contact/CommandHandler/AddContactHandler.php)
- [src/Adapter/Contact/CommandHandler/EditContactHandler.php](src/Adapter/Contact/CommandHandler/EditContactHandler.php)
- [src/Adapter/Contact/QueryHandler/GetContactForEditingHandler.php](src/Adapter/Contact/QueryHandler/GetContactForEditingHandler.php)
- [src/Adapter/Country/CommandHandler/AddCountryHandler.php](src/Adapter/Country/CommandHandler/AddCountryHandler.php)
- [src/Adapter/Country/CommandHandler/BulkDeleteCountriesHandler.php](src/Adapter/Country/CommandHandler/BulkDeleteCountriesHandler.php)
- [src/Adapter/Country/CommandHandler/BulkToggleCountriesStatusHandler.php](src/Adapter/Country/CommandHandler/BulkToggleCountriesStatusHandler.php)
- [src/Adapter/Country/CommandHandler/BulkUpdateCountryZoneHandler.php](src/Adapter/Country/CommandHandler/BulkUpdateCountryZoneHandler.php)
- [src/Adapter/Country/CommandHandler/EditCountryHandler.php](src/Adapter/Country/CommandHandler/EditCountryHandler.php)
- [src/Adapter/Country/CommandHandler/ToggleCountryStatusHandler.php](src/Adapter/Country/CommandHandler/ToggleCountryStatusHandler.php)
- [src/Adapter/Country/QueryHandler/GetCountryForEditingHandler.php](src/Adapter/Country/QueryHandler/GetCountryForEditingHandler.php)
- [src/Adapter/Country/Repository/CountryRepository.php](src/Adapter/Country/Repository/CountryRepository.php)
- [src/Adapter/Country/Validate/CountryValidator.php](src/Adapter/Country/Validate/CountryValidator.php)
- [src/Adapter/Validate.php](src/Adapter/Validate.php)
- [src/Core/ConstraintValidator/CleanHtmlValidator.php](src/Core/ConstraintValidator/CleanHtmlValidator.php)
- [src/Core/ConstraintValidator/Constraints/CleanHtml.php](src/Core/ConstraintValidator/Constraints/CleanHtml.php)
- [src/Core/ConstraintValidator/Constraints/TypedRegex.php](src/Core/ConstraintValidator/Constraints/TypedRegex.php)
- [src/Core/ConstraintValidator/CustomerNameValidator.php](src/Core/ConstraintValidator/CustomerNameValidator.php)
- [src/Core/ConstraintValidator/Factory/CustomerNameValidatorFactory.php](src/Core/ConstraintValidator/Factory/CustomerNameValidatorFactory.php)
- [src/Core/ConstraintValidator/TypedRegexValidator.php](src/Core/ConstraintValidator/TypedRegexValidator.php)
- [src/Core/Domain/Contact/Command/AbstractContactCommand.php](src/Core/Domain/Contact/Command/AbstractContactCommand.php)
- [src/Core/Domain/Contact/Command/AddContactCommand.php](src/Core/Domain/Contact/Command/AddContactCommand.php)
- [src/Core/Domain/Contact/Command/EditContactCommand.php](src/Core/Domain/Contact/Command/EditContactCommand.php)
- [src/Core/Domain/Contact/CommandHandler/AddContactHandlerInterface.php](src/Core/Domain/Contact/CommandHandler/AddContactHandlerInterface.php)
- [src/Core/Domain/Contact/Exception/CannotAddContactException.php](src/Core/Domain/Contact/Exception/CannotAddContactException.php)
- [src/Core/Domain/Contact/Exception/CannotUpdateContactException.php](src/Core/Domain/Contact/Exception/CannotUpdateContactException.php)
- [src/Core/Domain/Contact/Exception/ContactConstraintException.php](src/Core/Domain/Contact/Exception/ContactConstraintException.php)
- [src/Core/Domain/Contact/Exception/ContactException.php](src/Core/Domain/Contact/Exception/ContactException.php)
- [src/Core/Domain/Contact/Exception/ContactNotFoundException.php](src/Core/Domain/Contact/Exception/ContactNotFoundException.php)
- [src/Core/Domain/Contact/Query/GetContactForEditing.php](src/Core/Domain/Contact/Query/GetContactForEditing.php)
- [src/Core/Domain/Contact/QueryHandler/GetContactForEditingHandlerInterface.php](src/Core/Domain/Contact/QueryHandler/GetContactForEditingHandlerInterface.php)
- [src/Core/Domain/Contact/ValueObject/ContactId.php](src/Core/Domain/Contact/ValueObject/ContactId.php)
- [src/Core/Domain/Country/Command/AddCountryCommand.php](src/Core/Domain/Country/Command/AddCountryCommand.php)
- [src/Core/Domain/Country/Command/BulkDeleteCountriesCommand.php](src/Core/Domain/Country/Command/BulkDeleteCountriesCommand.php)
- [src/Core/Domain/Country/Command/BulkToggleCountriesStatusCommand.php](src/Core/Domain/Country/Command/BulkToggleCountriesStatusCommand.php)
- [src/Core/Domain/Country/Command/BulkUpdateCountryZoneCommand.php](src/Core/Domain/Country/Command/BulkUpdateCountryZoneCommand.php)
- [src/Core/Domain/Country/Command/EditCountryCommand.php](src/Core/Domain/Country/Command/EditCountryCommand.php)
- [src/Core/Domain/Country/Command/ToggleCountryStatusCommand.php](src/Core/Domain/Country/Command/ToggleCountryStatusCommand.php)
- [src/Core/Domain/Country/CommandHandler/BulkDeleteCountriesHandlerInterface.php](src/Core/Domain/Country/CommandHandler/BulkDeleteCountriesHandlerInterface.php)
- [src/Core/Domain/Country/CommandHandler/EditCountryHandlerInterface.php](src/Core/Domain/Country/CommandHandler/EditCountryHandlerInterface.php)
- [src/Core/Domain/Country/Exception/BulkCountryException.php](src/Core/Domain/Country/Exception/BulkCountryException.php)
- [src/Core/Domain/Country/Exception/CannotAddCountryException.php](src/Core/Domain/Country/Exception/CannotAddCountryException.php)
- [src/Core/Domain/Country/Exception/CannotToggleCountryStatusException.php](src/Core/Domain/Country/Exception/CannotToggleCountryStatusException.php)
- [src/Core/Domain/Country/Exception/CountryConstraintException.php](src/Core/Domain/Country/Exception/CountryConstraintException.php)
- [src/Core/Domain/Country/Query/GetCountryForEditing.php](src/Core/Domain/Country/Query/GetCountryForEditing.php)
- [src/Core/Domain/Country/QueryHandler/GetCountryForEditingHandlerInterface.php](src/Core/Domain/Country/QueryHandler/GetCountryForEditingHandlerInterface.php)
- [src/Core/Domain/Country/QueryResult/CountryForEditing.php](src/Core/Domain/Country/QueryResult/CountryForEditing.php)
- [src/Core/Domain/Country/ValueObject/CallPrefix.php](src/Core/Domain/Country/ValueObject/CallPrefix.php)
- [src/Core/Domain/Country/ValueObject/CountryZipCodeFormat.php](src/Core/Domain/Country/ValueObject/CountryZipCodeFormat.php)
- [src/Core/Email/CyrillicCharactersInEmailValidation.php](src/Core/Email/CyrillicCharactersInEmailValidation.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ContactFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ContactFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CountryFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CountryFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ContactFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ContactFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CountryFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CountryFormDataProvider.php)
- [src/Core/Grid/Definition/Factory/CountryGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CountryGridDefinitionFactory.php)
- [src/Core/Grid/Query/CountryQueryBuilder.php](src/Core/Grid/Query/CountryQueryBuilder.php)
- [src/Core/Search/Filters/CountryFilters.php](src/Core/Search/Filters/CountryFilters.php)
- [src/Core/Util/BoolParser.php](src/Core/Util/BoolParser.php)
- [src/Core/Validation/Validator.php](src/Core/Validation/Validator.php)
- [src/Core/Validation/ValidatorInterface.php](src/Core/Validation/ValidatorInterface.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ContactsController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ContactsController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/International/CountryController.php](src/PrestaShopBundle/Controller/Admin/Improve/International/CountryController.php)
- [src/PrestaShopBundle/Exception/InvalidModuleException.php](src/PrestaShopBundle/Exception/InvalidModuleException.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/Contact/ContactType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/Contact/ContactType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Locations/ChangeCountriesZoneType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Locations/ChangeCountriesZoneType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Locations/CountryType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Locations/CountryType.php)
- [src/PrestaShopBundle/Form/DataTransformer/StringArrayToIntegerArrayDataTransformer.php](src/PrestaShopBundle/Form/DataTransformer/StringArrayToIntegerArrayDataTransformer.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/international/country.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/international/country.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/contact.yml](src/PrestaShopBundle/Resources/config/services/adapter/contact.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/country.yml](src/PrestaShopBundle/Resources/config/services/adapter/country.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Contact/Contacts/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/index.html.twig)
- [tests/Integration/Behaviour/Features/Context/Domain/AbstractDomainFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/AbstractDomainFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ContactFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ContactFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/CountryFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CountryFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Contact/contact.feature](tests/Integration/Behaviour/Features/Scenario/Contact/contact.feature)
- [tests/Integration/Behaviour/Features/Scenario/Country/bulk_delete_countries.feature](tests/Integration/Behaviour/Features/Scenario/Country/bulk_delete_countries.feature)
- [tests/Integration/Behaviour/Features/Scenario/Country/bulk_toggle_countries_status.feature](tests/Integration/Behaviour/Features/Scenario/Country/bulk_toggle_countries_status.feature)
- [tests/Integration/Behaviour/Features/Scenario/Country/bulk_update_country_zone.feature](tests/Integration/Behaviour/Features/Scenario/Country/bulk_update_country_zone.feature)
- [tests/Integration/Behaviour/Features/Scenario/Country/country_management.feature](tests/Integration/Behaviour/Features/Scenario/Country/country_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Country/toggle_country_status.feature](tests/Integration/Behaviour/Features/Scenario/Country/toggle_country_status.feature)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Admin/Improve/International/CountryControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Admin/Improve/International/CountryControllerTest.php)
- [tests/Unit/Adapter/ValidateTest.php](tests/Unit/Adapter/ValidateTest.php)
- [tests/Unit/Classes/ValidateCoreTest.php](tests/Unit/Classes/ValidateCoreTest.php)
- [tests/Unit/Core/ConstraintValidator/CleanHtmlValidatorTest.php](tests/Unit/Core/ConstraintValidator/CleanHtmlValidatorTest.php)
- [tests/Unit/Core/ConstraintValidator/CleanHtmlWithIframeValidatorTest.php](tests/Unit/Core/ConstraintValidator/CleanHtmlWithIframeValidatorTest.php)
- [tests/Unit/Core/ConstraintValidator/CustomerNameValidatorTest.php](tests/Unit/Core/ConstraintValidator/CustomerNameValidatorTest.php)
- [tests/Unit/Core/ConstraintValidator/TypedRegexValidatorTest.php](tests/Unit/Core/ConstraintValidator/TypedRegexValidatorTest.php)
- [tests/Unit/Core/Domain/Contact/Command/AddContactCommandTest.php](tests/Unit/Core/Domain/Contact/Command/AddContactCommandTest.php)
- [tests/Unit/Core/Domain/Contact/Command/EditContactCommandTest.php](tests/Unit/Core/Domain/Contact/Command/EditContactCommandTest.php)
- [tests/Unit/Core/Domain/Country/ValueObject/CallPrefixTest.php](tests/Unit/Core/Domain/Country/ValueObject/CallPrefixTest.php)
- [tests/Unit/Core/Email/CyrillicCharactersInEmailValidationTest.php](tests/Unit/Core/Email/CyrillicCharactersInEmailValidationTest.php)
- [tests/Unit/Core/Util/BoolParserTest.php](tests/Unit/Core/Util/BoolParserTest.php)

</details>



## Purpose and Scope

The ObjectModel layer provides PrestaShop's Object-Relational Mapping (ORM) system, implementing an Active Record pattern for database persistence. This layer serves as the foundation for all business entity classes in PrestaShop, handling CRUD operations, field validation, multi-language data, multi-shop associations, and lifecycle hooks.

This document covers the `ObjectModel` base class and its core functionality. For information about specific business models like `Product` or `Category`, see [Product Data Model and Services](#3.1). For multi-shop architecture details, see [Multi-Shop and Localization Architecture](#2.3). For database schema structure, see [Database Schema and Configuration System](#2.2).

**Sources:** [classes/ObjectModel.php:1-1500]()

---

## ObjectModel Base Class Architecture

The `ObjectModelCore` class ([classes/ObjectModel.php:24]()) is an abstract base class that all domain entities extend. It implements the `PrestaShop\PrestaShop\Core\Foundation\Database\EntityInterface` and provides standardized methods for database interaction.

### Natural Language to Code Entity Space: Class Hierarchy

The following diagram maps high-level business concepts to their implementing classes within the ObjectModel hierarchy.

| Business Concept | Code Entity (Class) | File Path |
|------------------|---------------------|-----------|
| Base Persistence | `ObjectModel` | [classes/ObjectModel.php:24]() |
| Catalog Item | `Product` | [classes/Product.php:27]() |
| Grouping | `Category` | [classes/Category.php:15]() |
| User | `Customer` | [classes/Customer.php:15]() |
| Shopping Session | `Cart` | [classes/Cart.php:26]() |
| Transaction | `Order` | [classes/order/Order.php:10]() |

Title: ObjectModel Hierarchy and Core Components
```mermaid
graph TB
    subgraph "ObjectModel Hierarchy"
        OM["ObjectModel<br/>(Abstract Base Class)<br/>classes/ObjectModel.php"]
        
        Product["Product<br/>classes/Product.php"]
        Category["Category<br/>classes/Category.php"]
        Customer["Customer<br/>classes/Customer.php"]
        Cart["Cart<br/>classes/Cart.php"]
        Order["Order<br/>classes/order/Order.php"]
        
        OM --> Product
        OM --> Category
        OM --> Customer
        OM --> Cart
        OM --> Order
    end
    
    subgraph "Core Properties"
        Props["$id<br/>$id_lang<br/>$id_shop<br/>$definition<br/>$update_fields"]
    end
    
    subgraph "CRUD Methods"
        Methods["add()<br/>update()<br/>delete()<br/>save()<br/>duplicateObject()"]
    end
    
    subgraph "Validation"
        Valid["validateFields()<br/>validateFieldsLang()<br/>getFields()<br/>formatFields()"]
    end
    
    OM --> Props
    OM --> Methods
    OM --> Valid
```

**Sources:** [classes/ObjectModel.php:24-201](), [classes/Product.php:27](), [classes/Category.php:15](), [classes/Cart.php:26](), [classes/order/Order.php:10]()

---

## The Definition Array

Each `ObjectModel` subclass must declare a static `$definition` array that maps the object to its database representation. This array defines the table name, primary key, field types, validation rules, and relationships.

### Definition Structure

| Key | Type | Description |
|-----|------|-------------|
| `table` | string | Database table name (without prefix) |
| `primary` | string | Primary key column name |
| `multilang` | bool | Whether object has multi-language fields |
| `multilang_shop` | bool | Whether multi-language fields are per-shop |
| `fields` | array | Field definitions with types and validation |

### Field Definition Properties

| Property | Description |
|----------|-------------|
| `type` | Field type constant (e.g., `TYPE_INT`, `TYPE_STRING`) |
| `validate` | Validation method name in `Validate` class |
| `required` | Whether field is mandatory |
| `size` | Maximum field length |
| `lang` | Whether field is multi-language |
| `shop` | Whether field is multi-shop |
| `allow_null` | Whether NULL values are permitted |

### Example: Cart Definition
The `Cart` model defines its structure to link customers, addresses, and currencies.

```php
// From classes/Cart.php:117-140
public static $definition = [
    'table' => 'cart',
    'primary' => 'id_cart',
    'fields' => [
        'id_shop_group' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_shop' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_address_delivery' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_address_invoice' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_carrier' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_currency' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId', 'required' => true],
        'id_customer' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_guest' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'id_lang' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId', 'required' => true],
        'recyclable' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool'],
        'gift' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool'],
        'gift_message' => ['type' => self::TYPE_STRING, 'validate' => 'isCleanHtml', 'size' => FormattedTextareaType::LIMIT_MEDIUMTEXT_UTF8_MB4],
        'mobile_theme' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool'],
        'delivery_option' => ['type' => self::TYPE_STRING, 'size' => FormattedTextareaType::LIMIT_MEDIUMTEXT_UTF8_MB4],
        'secure_key' => ['type' => self::TYPE_STRING, 'size' => 32],
        'allow_seperated_package' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool'],
        'date_add' => ['type' => self::TYPE_DATE, 'validate' => 'isDate'],
        'date_upd' => ['type' => self::TYPE_DATE, 'validate' => 'isDate'],
    ],
];
```

**Sources:** [classes/Cart.php:117-140](), [classes/ObjectModel.php:115]()

---

## CRUD Operations

`ObjectModel` provides standardized methods for Create, Read, Update, and Delete operations. These methods automatically handle multi-language and multi-shop data associations.

### Create: add()

The `add()` method ([classes/ObjectModel.php:503]()) inserts a new object into the database.

**Process:**
1. Triggers `actionObjectAddBefore` and `actionObject[ClassName]AddBefore` hooks.
2. Auto-fills `date_add` and `date_upd` if `$autodate` is true.
3. Calls `validateFields()` ([classes/ObjectModel.php:1233]()) to check rules.
4. Inserts into main table (e.g., `PREFIX_product` in [install-dev/data/db_structure.sql:130]()).
5. If multi-shop: inserts into `*_shop` table.
6. If multi-language: inserts into `*_lang` table.
7. Triggers `actionObjectAddAfter` hooks.

### Read: __construct()

The constructor ([classes/ObjectModel.php:192]()) loads an existing object from the database when provided with an ID.

**Process:**
1. Loads class definition from static `$definition`.
2. Uses `PrestaShop\PrestaShop\Adapter\EntityMapper` ([classes/ObjectModel.php:196]()) to fetch data.
3. Populates object properties based on database columns.

### Update: update()

The `update()` method ([classes/ObjectModel.php:691]()) modifies an existing record. It can perform partial updates if the `$update_fields` property is set ([classes/ObjectModel.php:132]()).

### Delete: delete()

The `delete()` method ([classes/ObjectModel.php:789]()) removes the object and its associated entries in `_lang` and `_shop` tables.

Title: Data Flow from Code to Database
```mermaid
graph LR
    subgraph "Code Entity Space"
        Obj["ObjectModel Instance<br/>(e.g. Product)"]
        Save["save() / add()"]
    end

    subgraph "Persistence Layer"
        EM["EntityMapper<br/>Adapter/EntityMapper.php"]
        DB["Db Class<br/>classes/db/Db.php"]
    end

    subgraph "Database Space (SQL)"
        MainTable["PREFIX_product"]
        ShopTable["PREFIX_product_shop"]
        LangTable["PREFIX_product_lang"]
    end

    Obj --> Save
    Save --> EM
    EM --> DB
    DB --> MainTable
    DB --> ShopTable
    DB --> LangTable
```

**Sources:** [classes/ObjectModel.php:503-875](), [classes/ObjectModel.php:192-201](), [install-dev/data/db_structure.sql:130]()

---

## Field Types and Validation

`ObjectModel` defines type constants for database field types and automatically validates values before persistence using the `Validate` class.

### Field Type Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `TYPE_INT` | 1 | Integer values |
| `TYPE_BOOL` | 2 | Boolean (0 or 1) |
| `TYPE_STRING` | 3 | Standard strings |
| `TYPE_FLOAT` | 4 | Floating point numbers |
| `TYPE_DATE` | 5 | SQL Date/DateTime |
| `TYPE_HTML` | 6 | HTML content (requires sanitization) |

**Sources:** [classes/ObjectModel.php:29-37]()

### Validation Logic

The `validateFields()` method ([classes/ObjectModel.php:1233]()) iterates through the definition. For each field, it checks:
- **Required**: If the field is mandatory but empty.
- **Size**: If the string length exceeds the `size` defined.
- **Validation Method**: It dynamically calls a method in the `Validate` class (e.g., `isEmail`, `isUnsignedInt`).

**Sources:** [classes/ObjectModel.php:1233-1274](), [src/Adapter/Validate.php:1-142]()

---

## Multi-Language and Multi-Shop Support

PrestaShop entities often require translations and shop-specific configurations.

### Multi-Language (i18n)
Fields marked as `'lang' => true` are stored in a separate table suffixed with `_lang`. When loading an object, you can specify an `id_lang` in the constructor ([classes/ObjectModel.php:192]()) to populate properties with a specific translation.

### Multi-Shop
Entities like `Product` or `Category` use a `_shop` table to store values that differ between stores (e.g., `price`, `active` status). `ObjectModel` uses the `Shop` context to determine which shop's data to retrieve or update.

**Example: Category Definition with Multi-Shop/Lang**
```php
// From classes/Category.php:95-131
public static $definition = [
    'table' => 'category',
    'primary' => 'id_category',
    'multilang' => true,
    'multilang_shop' => true,
    'fields' => [
        'nleft' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedInt'],
        'nright' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedInt'],
        'level_depth' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedInt'],
        'active' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool', 'required' => true],
        'id_parent' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedInt'],
        'id_shop_default' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'is_root_category' => ['type' => self::TYPE_BOOL, 'validate' => 'isBool'],
        'position' => ['type' => self::TYPE_INT],
        'redirect_type' => ['type' => self::TYPE_STRING, 'validate' => 'isString'],
        'id_type_redirected' => ['type' => self::TYPE_INT, 'validate' => 'isUnsignedId'],
        'date_add' => ['type' => self::TYPE_DATE, 'validate' => 'isDate'],
        'date_upd' => ['type' => self::TYPE_DATE, 'validate' => 'isDate'],
        /* Lang fields */
        'name' => ['type' => self::TYPE_STRING, 'lang' => true, 'validate' => 'isCatalogName', 'required' => true, 'size' => CategorySettings::MAX_TITLE_LENGTH],
        'link_rewrite' => [
            'type' => self::TYPE_STRING,
            'lang' => true,
            'validate' => 'isLinkRewrite',
            'required' => true,
            'size' => SeoSettings::MAX_LINK_REWRITE_LENGTH,
            'ws_modifier' => [
                'http_method' => WebserviceRequest::HTTP_POST,
                'modifier' => 'modifierWsLinkRewrite',
            ],
        ],
        'description' => ['type' => self::TYPE_HTML, 'lang' => true, 'validate' => 'isCleanHtml'],
        'additional_description' => ['type' => self::TYPE_HTML, 'lang' => true, 'validate' => 'isCleanHtml'],
        'meta_title' => ['type' => self::TYPE_STRING, 'lang' => true, 'validate' => 'isGenericName', 'size' => SeoSettings::MAX_TITLE_LENGTH],
        'meta_description' => ['type' => self::TYPE_STRING, 'lang' => true, 'validate' => 'isGenericName', 'size' => SeoSettings::MAX_DESCRIPTION_LENGTH],
    ],
];
```

**Sources:** [classes/Category.php:95-131](), [classes/ObjectModel.php:54-75](), [classes/shop/Shop.php:143-187]()

---

## Lifecycle Hooks

The `ObjectModel` triggers hooks that allow modules to intervene in the persistence lifecycle without modifying core files.

| Hook Name | Timing | Context |
|-----------|--------|---------|
| `actionObjectAddBefore` | Before DB Insert | Generic for all objects |
| `actionObject[ClassName]AddBefore` | Before DB Insert | Specific to the class |
| `actionObjectUpdateAfter` | After DB Update | Generic for all objects |
| `actionObject[ClassName]UpdateAfter` | After DB Update | Specific to the class |

**Execution Site:**
In `add()` ([classes/ObjectModel.php:509-511]()):
```php
Hook::exec('actionObjectAddBefore', ['object' => $this]);
Hook::exec('actionObject' . get_class($this) . 'AddBefore', ['object' => $this]);
```

**Sources:** [classes/ObjectModel.php:509-511](), [classes/ObjectModel.php:704-706]()

---

## Performance and Caching

`ObjectModel` utilizes several layers of caching to minimize database overhead.

1.  **Static Cache**: Definitions are stored in `ObjectModel::$loaded_classes` ([classes/ObjectModel.php:126]()) to avoid re-parsing definitions during a single request.
2.  **Object Cache**: If `$cache_objects` is enabled ([classes/ObjectModel.php:163]()), the `EntityMapper` stores loaded instances.
3.  **Database Cache**: Integration with the `Cache` class (e.g., `CacheMemcache`, `CacheAdapter`) allows caching SQL results.

**Sources:** [classes/ObjectModel.php:126](), [classes/ObjectModel.php:163]()

---

# Page: Database Schema and Configuration System

# Database Schema and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/phpstan/autoload.php](.github/workflows/phpstan/autoload.php)
- [classes/Alias.php](classes/Alias.php)
- [classes/Configuration.php](classes/Configuration.php)
- [classes/ConfigurationKPI.php](classes/ConfigurationKPI.php)
- [classes/Tab.php](classes/Tab.php)
- [classes/Tag.php](classes/Tag.php)
- [classes/cache/Cache.php](classes/cache/Cache.php)
- [classes/cache/CacheApc.php](classes/cache/CacheApc.php)
- [classes/cache/CacheMemcache.php](classes/cache/CacheMemcache.php)
- [classes/cache/CacheMemcached.php](classes/cache/CacheMemcached.php)
- [classes/cache/CacheXcache.php](classes/cache/CacheXcache.php)
- [classes/db/Db.php](classes/db/Db.php)
- [classes/db/DbMySQLi.php](classes/db/DbMySQLi.php)
- [classes/db/DbPDO.php](classes/db/DbPDO.php)
- [classes/lang/KeysReference/TabLang.php](classes/lang/KeysReference/TabLang.php)
- [install-dev/data/xml/access.xml](install-dev/data/xml/access.xml)
- [install-dev/data/xml/authorization_role.xml](install-dev/data/xml/authorization_role.xml)
- [install-dev/data/xml/tab.xml](install-dev/data/xml/tab.xml)
- [install-dev/fixtures/fashion/data/access.xml](install-dev/fixtures/fashion/data/access.xml)
- [install-dev/langs/en/data/tab.xml](install-dev/langs/en/data/tab.xml)
- [phpstan-baseline.neon](phpstan-baseline.neon)
- [phpstan.neon.dist](phpstan.neon.dist)
- [src/Adapter/Configuration.php](src/Adapter/Configuration.php)
- [src/Adapter/Shop/MaintenanceConfiguration.php](src/Adapter/Shop/MaintenanceConfiguration.php)
- [src/Core/Configuration/AbstractMultistoreConfiguration.php](src/Core/Configuration/AbstractMultistoreConfiguration.php)
- [src/Core/ConfigurationInterface.php](src/Core/ConfigurationInterface.php)
- [src/Core/Domain/Shop/ValueObject/ShopCollection.php](src/Core/Domain/Shop/ValueObject/ShopCollection.php)
- [src/Core/Domain/Shop/ValueObject/ShopConstraint.php](src/Core/Domain/Shop/ValueObject/ShopConstraint.php)
- [src/Core/Form/ChoiceProvider/ExtraPropertyScopeChoiceProvider.php](src/Core/Form/ChoiceProvider/ExtraPropertyScopeChoiceProvider.php)
- [src/Core/Form/ChoiceProvider/ExtraPropertySqlIndexChoiceProvider.php](src/Core/Form/ChoiceProvider/ExtraPropertySqlIndexChoiceProvider.php)
- [src/Core/Form/ChoiceProvider/ExtraPropertyTypeChoiceProvider.php](src/Core/Form/ChoiceProvider/ExtraPropertyTypeChoiceProvider.php)
- [src/Core/Form/FormHandler.php](src/Core/Form/FormHandler.php)
- [src/PrestaShopBundle/Command/ModuleCommand.php](src/PrestaShopBundle/Command/ModuleCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php)
- [src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php](src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php)
- [src/PrestaShopBundle/Install/Database.php](src/PrestaShopBundle/Install/Database.php)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig)
- [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php](src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php)
- [src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php](src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php)
- [tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php](tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php)
- [tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Resources/DatabaseDump.php](tests/Resources/DatabaseDump.php)
- [tests/Resources/DummyMultistoreConfiguration.php](tests/Resources/DummyMultistoreConfiguration.php)
- [tests/TestCase/AbstractConfigurationTestCase.php](tests/TestCase/AbstractConfigurationTestCase.php)
- [tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php](tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php)
- [tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php](tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php)
- [tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php](tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php)
- [tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php](tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php)
- [tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php](tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php)
- [tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)

</details>



## Purpose and Scope

This document describes the database schema structure, naming conventions, and the configuration management system in PrestaShop. It covers how tables are organized, how configuration values are stored and retrieved with multi-shop support, and the patterns used for multi-language and multi-shop data associations. For information about how ObjectModel interacts with these tables to perform CRUD operations, see [ObjectModel and ORM Layer](#2.1). For the broader multi-shop architecture and shop context handling, see [Multi-Shop and Localization Architecture](#2.3).

---

## Database Schema Structure

PrestaShop's database schema follows a structured naming convention with the `ps_` prefix (configurable via `_DB_PREFIX_`). The schema is organized into several categories of tables that work together to support the e-commerce platform.

### Table Categories

| Table Category | Suffix | Purpose | Example |
| :--- | :--- | :--- | :--- |
| **Core Entity** | None | Stores base data and non-translatable fields. | `ps_product` |
| **Multi-Language** | `_lang` | Stores localized content for entities per language. | `ps_product_lang` |
| **Multi-Shop** | `_shop` | Stores shop-specific values and overrides. | `ps_product_shop` |
| **Association** | Varied | Many-to-many relationship tables. | `ps_category_product` |
| **Configuration** | None | System-wide and shop-specific settings. | `ps_configuration` |

### Database Abstraction Layer

Database interactions are handled via the `Db` abstraction layer, primarily using `DbPDO` which wraps the PHP Data Objects extension.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Db["DbCore Class"]
        DbPDO["DbPDOCore Class"]
        DbMySQLi["DbMySQLiCore Class"]
    end

    subgraph "Natural Language Space"
        Driver["Database Driver"]
        Conn["SQL Connection"]
    end

    Db -- "Inherited by" --> DbPDO
    Db -- "Inherited by" --> DbMySQLi
    DbPDO -- "Uses" --> Driver
    Db -- "Provides" --> Conn
```
**Sources:** [classes/db/Db.php:9-230](), [classes/db/DbPDO.php:10-123]()

---

## Configuration System

PrestaShop's configuration system provides a flexible key-value storage that supports global, shop group, and shop-specific settings.

### Configuration Table Schema

The `ps_configuration` table is the primary storage for system settings. It is mapped via the `Configuration` ObjectModel.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `id_configuration` | `INT UNSIGNED` | Primary Key. |
| `id_shop_group` | `INT UNSIGNED` | Shop Group context (NULL for global). |
| `id_shop` | `INT UNSIGNED` | Shop context (NULL for global/group). |
| `name` | `VARCHAR(254)` | Configuration Key (e.g., `PS_SHOP_ENABLE`). |
| `value` | `MEDIUMTEXT` | The stored setting value. |

**Sources:** [classes/Configuration.php:34-46]()

### Configuration Hierarchy and Scope

PrestaShop uses a fallback mechanism when retrieving configuration values. The system checks for values in the following order:
1.  **Shop Level**: `id_shop` matches current context.
2.  **Group Level**: `id_shop_group` matches current context.
3.  **Global Level**: Both `id_shop` and `id_shop_group` are `NULL`.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant C as Configuration::get()
    participant Cache as Static Cache
    participant DB as ps_configuration

    App->>C: get('PS_SSL_ENABLED')
    C->>Cache: Check initialized?
    Note right of Cache: If not, call loadConfiguration()
    Cache->>DB: SELECT * FROM ps_configuration
    DB-->>Cache: All settings
    C->>Cache: Lookup Shop Context Value
    alt Shop Value Exists
        Cache-->>App: Shop Value
    else Group Value Exists
        Cache-->>App: Group Value
    else
        Cache-->>App: Global Value
    end
```
**Sources:** [classes/Configuration.php:154-193](), [classes/Configuration.php:206-250]()

### Modern Adapter Layer

The `PrestaShop\PrestaShop\Adapter\Configuration` class provides a Symfony-compatible `ParameterBag` interface for accessing settings, bridging the legacy static calls with modern dependency injection.

**Key Methods:**
- `get($key, $default, $shopConstraint)`: Retrieves a value based on a `ShopConstraint` [src/Adapter/Configuration.php:88-129]().
- `set($key, $value, $shopConstraint)`: Updates a value using `ConfigurationLegacy::updateValue` [src/Adapter/Configuration.php:144-170]().

**Sources:** [src/Adapter/Configuration.php:26-27]()

---

## System Settings Management

### Default Configuration
Default values are defined in XML data files and loaded during the installation process. For example, the `tab.xml` file defines the default menu structure for the back office.

**Example Default Values:**
- `PS_STOCK_MANAGEMENT`: 1 [install-dev/data/xml/configuration.xml:44-46]()
- `PS_PRODUCTS_PER_PAGE`: 12 [install-dev/data/xml/configuration.xml:50-52]()
- `PS_SSL_ENABLED`: 0 [install-dev/data/xml/configuration.xml:92-94]()

The `tab.xml` file also defines the default menu structure for the back office, including `class_name`, `wording`, and `wording_domain` for each tab.
**Sources:** [install-dev/data/xml/tab.xml:13-143](), [install-dev/langs/en/data/tab.xml:3-145]()

### Preference Management
Settings are often grouped into specialized configuration classes that implement `DataConfigurationInterface`. For example, `PreferencesConfiguration` manages general shop settings.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["PreferencesConfiguration"]
        Adapter["Adapter\\Configuration"]
        Legacy["ConfigurationCore"]
    end

    subgraph "Settings Groups"
        SSL["PS_SSL_ENABLED"]
        Multishop["PS_MULTISHOP_FEATURE_ACTIVE"]
        Round["PS_PRICE_ROUND_MODE"]
    end

    PC -- "Uses" --> Adapter
    Adapter -- "Wraps" --> Legacy
    PC -- "Manages" --> SSL
    PC -- "Manages" --> Multishop
    PC -- "Manages" --> Round
```
**Sources:** [src/Adapter/Preferences/PreferencesConfiguration.php:20-51](), [src/Adapter/Preferences/PreferencesConfiguration.php:99-110]()

---

## UI and Form Integration

The configuration system is exposed to administrators via Symfony Forms. The UI uses the PrestaShop UI Kit, which handles the display of multi-shop checkboxes and localized fields.

### Multi-Shop Field Management
In the Back Office, configuration forms often include a "Modify all shops" checkbox. This is handled by the `ModifyAllShopsExtension` and rendered in Twig templates. The `MultistoreCheckboxEnabler` service is responsible for enabling/disabling the "Modify all shops" checkbox based on the current shop context.

**Sources:** [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit_base.html.twig:101-107](), [src/PrestaShopBundle/Resources/config/services/bundle/form/form_extension.yml:129-134](), [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php]()

### Form Row Rendering
Forms are rendered using the `form_row` block, which includes logic for alerts, help text, and multi-shop overrides.

```twig
{% block form_row -%}
  <div class="form-group{{ block('widget_type_class') }} ...">
    {{- form_label(form) -}}
    {{- form_widget(form) -}}
    {{- form_errors(form) -}}
    {{- block('form_modify_all_shops') -}}
  </div>
{%- endblock form_row %}
```
**Sources:** [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit_base.html.twig:78-95]()

---

## Performance and Caching

Database queries and configuration values are heavily cached to reduce load.

### SQL Caching
The `Cache` class (e.g., `CacheMemcached`, `CacheApc`, `CacheXcache`) can store the results of SQL queries. The `Db` class checks if a query is cacheable before execution.
- `_PS_CACHING_SYSTEM_`: Defines the caching engine used [classes/cache/Cache.php:163-170]().
- `blacklist`: Certain tables like `cart` or `customer` are excluded from SQL caching for data integrity [classes/cache/Cache.php:57-72]().

**Sources:** [classes/cache/Cache.php:6-7](), [classes/cache/CacheMemcache.php](), [classes/cache/CacheApc.php](), [classes/cache/CacheXcache.php]()

### Static Cache
The `Configuration` class maintains a static internal cache (`$_new_cache_global`, `$_new_cache_shop`, etc.) to avoid repeated database lookups within the same request.
**Sources:** [classes/Configuration.php:51-55](), [classes/Configuration.php:142-149]()

---

# Page: Multi-Shop and Localization Architecture

# Multi-Shop and Localization Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/components/router.ts](admin-dev/themes/new-theme/js/components/router.ts)
- [admin-dev/themes/new-theme/js/components/shop-selector/shop-selector.ts](admin-dev/themes/new-theme/js/components/shop-selector/shop-selector.ts)
- [admin-dev/themes/new-theme/js/pages/product/create/index.ts](admin-dev/themes/new-theme/js/pages/product/create/index.ts)
- [admin-dev/themes/new-theme/js/pages/product/create/product-type-selector.ts](admin-dev/themes/new-theme/js/pages/product/create/product-type-selector.ts)
- [admin-dev/themes/new-theme/scss/components/_multishop-modal.scss](admin-dev/themes/new-theme/scss/components/_multishop-modal.scss)
- [admin-dev/themes/new-theme/scss/components/_multishop-selector.scss](admin-dev/themes/new-theme/scss/components/_multishop-selector.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_header-multistore.scss](admin-dev/themes/new-theme/scss/components/layout/_header-multistore.scss)
- [src/Adapter/Cart/AbstractCartHandler.php](src/Adapter/Cart/AbstractCartHandler.php)
- [src/Adapter/Cart/CommandHandler/AddCartRuleToCartHandler.php](src/Adapter/Cart/CommandHandler/AddCartRuleToCartHandler.php)
- [src/Adapter/Cart/CommandHandler/AddProductToCartHandler.php](src/Adapter/Cart/CommandHandler/AddProductToCartHandler.php)
- [src/Adapter/Cart/CommandHandler/RemoveCartRuleFromCartHandler.php](src/Adapter/Cart/CommandHandler/RemoveCartRuleFromCartHandler.php)
- [src/Adapter/Cart/CommandHandler/RemoveProductFromCartHandler.php](src/Adapter/Cart/CommandHandler/RemoveProductFromCartHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateCartAddressesHandler.php](src/Adapter/Cart/CommandHandler/UpdateCartAddressesHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateCartCarrierHandler.php](src/Adapter/Cart/CommandHandler/UpdateCartCarrierHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateCartCurrencyHandler.php](src/Adapter/Cart/CommandHandler/UpdateCartCurrencyHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateCartLanguageHandler.php](src/Adapter/Cart/CommandHandler/UpdateCartLanguageHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateProductPriceInCartHandler.php](src/Adapter/Cart/CommandHandler/UpdateProductPriceInCartHandler.php)
- [src/Adapter/Cart/CommandHandler/UpdateProductQuantityInCartHandler.php](src/Adapter/Cart/CommandHandler/UpdateProductQuantityInCartHandler.php)
- [src/Adapter/ContextStateManager.php](src/Adapter/ContextStateManager.php)
- [src/Adapter/Order/CommandHandler/AddOrderFromBackOfficeHandler.php](src/Adapter/Order/CommandHandler/AddOrderFromBackOfficeHandler.php)
- [src/Adapter/Order/CommandHandler/DuplicateOrderCartHandler.php](src/Adapter/Order/CommandHandler/DuplicateOrderCartHandler.php)
- [src/Adapter/Profile/Permission/QueryHandler/GetPermissionsForConfigurationHandler.php](src/Adapter/Profile/Permission/QueryHandler/GetPermissionsForConfigurationHandler.php)
- [src/Adapter/Profile/QueryHandler/GetProfileForEditingHandler.php](src/Adapter/Profile/QueryHandler/GetProfileForEditingHandler.php)
- [src/Adapter/Shop/QueryHandler/SearchShopsHandler.php](src/Adapter/Shop/QueryHandler/SearchShopsHandler.php)
- [src/Core/Context/LegacyControllerContext.php](src/Core/Context/LegacyControllerContext.php)
- [src/Core/Context/LegacyControllerContextBuilder.php](src/Core/Context/LegacyControllerContextBuilder.php)
- [src/Core/Currency/CurrencyGridDataFactory.php](src/Core/Currency/CurrencyGridDataFactory.php)
- [src/Core/Domain/Cart/Command/UpdateCartAddressesCommand.php](src/Core/Domain/Cart/Command/UpdateCartAddressesCommand.php)
- [src/Core/Domain/Cart/Command/UpdateCartLanguageCommand.php](src/Core/Domain/Cart/Command/UpdateCartLanguageCommand.php)
- [src/Core/Domain/Cart/Command/UpdateProductQuantityInCartCommand.php](src/Core/Domain/Cart/Command/UpdateProductQuantityInCartCommand.php)
- [src/Core/Domain/Cart/CommandHandler/UpdateCartAddressesHandlerInterface.php](src/Core/Domain/Cart/CommandHandler/UpdateCartAddressesHandlerInterface.php)
- [src/Core/Domain/Cart/CommandHandler/UpdateCartLanguageHandlerInterface.php](src/Core/Domain/Cart/CommandHandler/UpdateCartLanguageHandlerInterface.php)
- [src/Core/Domain/Cart/Exception/CartConstraintException.php](src/Core/Domain/Cart/Exception/CartConstraintException.php)
- [src/Core/Domain/Profile/QueryResult/EditableProfile.php](src/Core/Domain/Profile/QueryResult/EditableProfile.php)
- [src/Core/Domain/Shop/Exception/SearchShopException.php](src/Core/Domain/Shop/Exception/SearchShopException.php)
- [src/Core/Domain/Shop/Query/SearchShops.php](src/Core/Domain/Shop/Query/SearchShops.php)
- [src/Core/Domain/Shop/QueryHandler/SearchShopsHandlerInterface.php](src/Core/Domain/Shop/QueryHandler/SearchShopsHandlerInterface.php)
- [src/Core/Domain/Shop/QueryResult/FoundShop.php](src/Core/Domain/Shop/QueryResult/FoundShop.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProfileFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProfileFormDataProvider.php)
- [src/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php)
- [src/Core/Grid/Query/CurrencyQueryBuilder.php](src/Core/Grid/Query/CurrencyQueryBuilder.php)
- [src/Core/Search/Filters/CurrencyFilters.php](src/Core/Search/Filters/CurrencyFilters.php)
- [src/Core/Search/Filters/LanguageFilters.php](src/Core/Search/Filters/LanguageFilters.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ProfileController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ProfileController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ShopController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ShopController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php](src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php)
- [src/PrestaShopBundle/Entity/Repository/ShopGroupRepository.php](src/PrestaShopBundle/Entity/Repository/ShopGroupRepository.php)
- [src/PrestaShopBundle/Entity/Repository/ShopRepository.php](src/PrestaShopBundle/Entity/Repository/ShopRepository.php)
- [src/PrestaShopBundle/EventListener/Admin/ImprovedB2bFeatureFlagListener.php](src/PrestaShopBundle/EventListener/Admin/ImprovedB2bFeatureFlagListener.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Profile/ProfileType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Profile/ProfileType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/ProductShopsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/ProductShopsType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ShopSelectorType.php](src/PrestaShopBundle/Form/Admin/Type/ShopSelectorType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/shops.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/shops.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/international/language.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/international/language.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/profile.yml](src/PrestaShopBundle/Resources/config/services/adapter/profile.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/event_subscriber.yml](src/PrestaShopBundle/Resources/config/services/bundle/event_subscriber.yml)
- [src/PrestaShopBundle/Resources/config/services/core/context.yml](src/PrestaShopBundle/Resources/config/services/core/context.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Tax/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Tax/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/shops.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/shops.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/CustomerService/OrderMessage/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/CustomerService/OrderMessage/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/multishop.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/multishop.html.twig)
- [src/PrestaShopBundle/Service/Form/ImprovedB2bTabsToggler.php](src/PrestaShopBundle/Service/Form/ImprovedB2bTabsToggler.php)
- [tests/Integration/Adapter/ContextStateManagerTest.php](tests/Integration/Adapter/ContextStateManagerTest.php)
- [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php](tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Shop/search_shops.feature](tests/Integration/Behaviour/Features/Scenario/Shop/search_shops.feature)
- [tests/TestCase/ContextStateTestCase.php](tests/TestCase/ContextStateTestCase.php)
- [tests/Unit/Adapter/ContextStateManagerTest.php](tests/Unit/Adapter/ContextStateManagerTest.php)
- [tests/Unit/Core/Context/LegacyControllerContextBuilderTest.php](tests/Unit/Core/Context/LegacyControllerContextBuilderTest.php)

</details>



This document explains PrestaShop's multi-shop and localization systems, which allow a single installation to manage multiple stores with different configurations, languages, and currencies. For information about the ObjectModel persistence layer that underlies these features, see [ObjectModel and ORM Layer](#2.1). For translation management in the admin interface, see [Translations and Internationalization](#7.3).

---

## Overview

PrestaShop supports multi-shop installations through a three-tier hierarchy and provides comprehensive localization features. The system allows:

- **Multi-shop**: Multiple stores sharing data or operating independently within a single installation.
- **Multi-language**: Content in multiple languages with per-shop language associations.
- **Multi-currency**: Multiple currencies with exchange rates and per-shop availability.
- **Contextual data**: Automatic filtering of data based on current shop/language context.

---

## Shop Hierarchy

### Three-Tier Structure

```mermaid
graph TB
    subgraph "Shop Hierarchy"
        SG["ShopGroup (ps_shop_group)<br/>id_shop_group<br/>share_customer<br/>share_order<br/>share_stock"]
        S1["Shop (ps_shop)<br/>id_shop=1<br/>theme_name<br/>id_category"]
        S2["Shop (ps_shop)<br/>id_shop=2<br/>theme_name<br/>id_category"]
        SU1["ShopUrl (ps_shop_url)<br/>domain<br/>physical_uri<br/>virtual_uri<br/>main=1"]
        SU2["ShopUrl (ps_shop_url)<br/>domain<br/>physical_uri<br/>virtual_uri<br/>main=0"]
    end
    
    SG -->|contains| S1
    SG -->|contains| S2
    S1 -->|has_urls| SU1
    S1 -->|has_urls| SU2
```

**ShopGroup** defines data sharing policies [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:121-123]():

| Field | Description |
|-------|-------------|
| `share_customer` | Whether customer accounts are shared across shops in this group |
| `share_order` | Whether orders are shared across shops in this group |
| `share_stock` | Whether stock levels are shared across shops in this group [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:144]() |

**Shop** (`ps_shop`) represents an individual store [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:181-186]():

| Field | Description |
|-------|-------------|
| `id_shop_group` | Parent group identifier |
| `id_category` | Root category for this shop |
| `theme_name` | Theme directory name |
| `active` | Whether the shop is enabled |

**ShopUrl** (`ps_shop_url`) defines URL mappings.

| Field | Description |
|-------|-------------|
| `id_shop` | Associated shop identifier |
| `domain` | Domain name (e.g., "example.com") |
| `domain_ssl` | SSL domain name |
| `physical_uri` | Physical path on server (e.g., "/prestashop/") |
| `virtual_uri` | Virtual path in URL (e.g., "/shop1/") |

**Sources**: [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:121-123](), [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:144](), [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:181-186]()

---

## Shop Context System

### Context Types

PrestaShop maintains a current shop context that determines which data is accessible. The context is stored in the `Shop` class as static properties.

```mermaid
graph LR
    subgraph "Context Constants"
        CA["Shop::CONTEXT_ALL"]
        CG["Shop::CONTEXT_GROUP"]
        CS["Shop::CONTEXT_SHOP"]
    end
    
    subgraph "Static Properties"
        CTX["Shop::\$context"]
        CTXS["Shop::\$context_id_shop"]
        CTXSG["Shop::\$context_id_shop_group"]
    end
    
    CA -.->|sets| CTX
    CG -.->|sets| CTX
    CS -.->|sets| CTX
    
    CS -.->|populates| CTXS
    CG -.->|populates| CTXSG
    CS -.->|populates| CTXSG
```

**Context Constants**:
- `CONTEXT_ALL`: Operations apply to all shops.
- `CONTEXT_GROUP`: Operations apply to shops in a specific group.
- `CONTEXT_SHOP`: Operations apply to a single shop.

The `Shop::setContext()` method is used to explicitly set the shop context [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:62-65](). The `ContextStateManager` can also set the shop context for specific operations and restore the previous state [src/Adapter/ContextStateManager.php:228-237]().

### Context Initialization

The shop context is established during bootstrap. The system examines the request host and URI to match against `ps_shop_url` records.

**Sources**: [tests/Integration/Behaviour/Features/Context/ShopFeatureContext.php:62-65](), [src/Adapter/ContextStateManager.php:228-237]()

---

## Multi-Shop Data Associations

### Table Association Types

PrestaShop uses association tables to link entities with shops.

**Association Types**:

| Type | Pattern | Example |
|------|---------|---------|
| `shop` | `{table}_shop` with `id_shop` | `ps_product_shop` links products to shops |
| `fk_shop` | Table includes `id_shop` column | `ps_stock_available` has direct `id_shop` reference |

```mermaid
graph TB
    subgraph "Core Table"
        PT["ps_product<br/>id_product<br/>reference<br/>ean13"]
    end
    
    subgraph "Shop Association"
        PTS["ps_product_shop<br/>id_product<br/>id_shop<br/>price<br/>active"]
    end
    
    subgraph "Language Association"
        PTL["ps_product_lang<br/>id_product<br/>id_lang<br/>id_shop<br/>name<br/>description"]
    end
    
    subgraph "Shop Entity"
        S["ps_shop<br/>id_shop<br/>name"]
    end
    
    PT -->|"1:N"| PTS
    PT -->|"1:N"| PTL
    S -->|"1:N"| PTS
    S -->|"1:N"| PTL
```

### Default Shop Tracking

Some tables include an `id_shop_default` column to track the shop where an entity was first created.

**Sources**: [src/PrestaShopBundle/Entity/Repository/ShopRepository.php]()

---

## ObjectModel Multi-Shop Integration

### Field Definition Markers

The `ObjectModel::$definition` array uses markers to indicate multi-shop and multi-lang fields:

- `lang => true`: Field is translatable (stored in `_lang` table).
- `shop => true`: Field is shop-specific (stored in `_shop` table).
- `multilang_shop => true`: Language fields are also shop-specific.

For example, in the `Language` form, the `name` field is defined as a `TextType` [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php:54-67]().

### Save Operations

When `ObjectModel::add()` or `update()` is called:

1.  **Context resolution**: Determines which shops to update. If `id_shop` is passed to the constructor, it overrides the context.
2.  **Shop List**: The `id_shop_list` property can be used to manually specify which shops are impacted by the write operation.
3.  **Field separation**: Data is split into common fields, shop-specific fields, and language-specific fields for insertion into respective tables.

**Sources**: [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php:54-67]()

---

## Language and Localization

### Language Management

The `Language` class handles the definition of available languages. Each language has an `iso_code` (e.g., 'en') and a `locale` (e.g., 'en-US'). The `LanguageController` manages the CRUD operations for languages in the back office [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php:42](). The `LanguageGridDefinitionFactory` defines the structure for displaying languages in the admin grid [src/PrestaShop/PrestaShop/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php:31]().

```mermaid
graph TD
    A[Admin Request] --> B{LanguageController::indexAction};
    B --> C[LanguageFilters];
    C --> D[LanguageGridFactory::getGrid];
    D --> E[LanguageGridDefinitionFactory::getColumns];
    E --> F[LanguageGridDefinitionFactory::getFilters];
    F --> G[Render Language Grid];
    G --> H[Language (ps_lang)];
    H --> I[Language (ps_lang_shop)];
    H --> J[Language (ps_lang_url)];
```
**Language Management Flow**

The `LanguageType` form is used for creating and editing languages, including fields like `name`, `iso_code`, `tag_ietf`, `locale`, and date formats [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php:54-130]().

### Localization Architecture (CLDR)

PrestaShop uses the CLDR (Common Locale Data Repository) for formatting. Key classes include:
- `PrestaShop\PrestaShop\Core\Localization\Locale`: Manages the locale context.
- `PrestaShop\PrestaShop\Core\Localization\CLDR\Reader`: Reads localization data.

### Currency and Price Conversion

Currencies are managed via the `Currency` class. The `CurrencyGridDefinitionFactory` defines the grid for currencies in the back office [src/PrestaShop/PrestaShop/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php:34]().

**Sources**: [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php:42](), [src/PrestaShop/PrestaShop/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php:31](), [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php:54-130](), [src/PrestaShop/PrestaShop/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php:34]()

---

## Multi-Shop Data Filtering

### Shop::addSqlAssociation()

This is the primary mechanism for filtering SQL queries based on the current shop context. It generates the necessary `JOIN` clauses for the `_shop` association tables.

**Example: Product Retrieval**
When fetching products, the system joins `ps_product` with `ps_product_shop` using the current `id_shop` from the context. This ensures that only products active in the current shop are returned, and with the correct shop-specific price.

### Cart and Order Context

Both `Cart` and `Order` entities are strictly bound to a shop and shop group. The `ContextStateManager` is used to temporarily set the context for operations like adding an order from the back office, ensuring that the correct shop, currency, and language are applied to the cart and order creation process [src/Adapter/Order/CommandHandler/AddOrderFromBackOfficeHandler.php:73]().

```mermaid
graph TD
    A[User Action (e.g., Add Order from BO)] --> B{AddOrderFromBackOfficeCommand};
    B --> C[AddOrderFromBackOfficeHandler::handle];
    C --> D[ContextStateManager::setCartContext];
    D --> E[Context::cart, Context::currency, Context::country, Context::language];
    E --> F[PaymentModule::validateOrder];
    F --> G[Order Creation];
    G --> H[ContextStateManager::restorePreviousContext];
```
**Context Management during Order Creation**

**Sources**: [src/Adapter/Order/CommandHandler/AddOrderFromBackOfficeHandler.php:73](), [src/Adapter/ContextStateManager.php:244-250]()

---

## Summary Table: Shop Association Data

| Entity | Association Table | Shop Field in Main Table |
|--------|-------------------|--------------------------|
| Product | `ps_product_shop` | `id_shop_default` |
| Category | `ps_category_shop` | `id_shop_default` |
| Carrier | `ps_carrier_shop` | N/A |
| Cart | N/A (Direct) | `id_shop` |
| Order | N/A (Direct) | `id_shop` |
| Customer | N/A (Direct) | `id_shop` |

**Sources**: [src/Adapter/Cart/CommandHandler/AddProductToCartHandler.php](), [src/Adapter/Cart/CommandHandler/UpdateProductQuantityInCartHandler.php](), [src/Adapter/Cart/CommandHandler/RemoveProductFromCartHandler.php](), [src/Adapter/Cart/CommandHandler/UpdateCartCarrierHandler.php](), [src/Adapter/Cart/CommandHandler/UpdateCartAddressesHandler.php](), [src/Adapter/Cart/CommandHandler/AddCartRuleToCartHandler.php](), [src/Adapter/Cart/CommandHandler/UpdateCartLanguageHandler.php](), [src/Adapter/Order/CommandHandler/DuplicateOrderCartHandler.php]()

---

# Page: Currencies, CLDR and Locale Data

# Currencies, CLDR and Locale Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Adapter/Currency/CommandHandler/AbstractCurrencyHandler.php](src/Adapter/Currency/CommandHandler/AbstractCurrencyHandler.php)
- [src/Adapter/Currency/CommandHandler/AddOfficialCurrencyHandler.php](src/Adapter/Currency/CommandHandler/AddOfficialCurrencyHandler.php)
- [src/Adapter/Currency/CommandHandler/AddUnofficialCurrencyHandler.php](src/Adapter/Currency/CommandHandler/AddUnofficialCurrencyHandler.php)
- [src/Adapter/Currency/CommandHandler/BulkDeleteCurrenciesHandler.php](src/Adapter/Currency/CommandHandler/BulkDeleteCurrenciesHandler.php)
- [src/Adapter/Currency/CommandHandler/BulkToggleCurrenciesStatusHandler.php](src/Adapter/Currency/CommandHandler/BulkToggleCurrenciesStatusHandler.php)
- [src/Adapter/Currency/CommandHandler/EditOfficialCurrencyHandler.php](src/Adapter/Currency/CommandHandler/EditOfficialCurrencyHandler.php)
- [src/Adapter/Currency/CommandHandler/EditUnofficialCurrencyHandler.php](src/Adapter/Currency/CommandHandler/EditUnofficialCurrencyHandler.php)
- [src/Adapter/Currency/CurrencyDataProvider.php](src/Adapter/Currency/CurrencyDataProvider.php)
- [src/Adapter/Currency/QueryHandler/GetCurrencyForEditingHandler.php](src/Adapter/Currency/QueryHandler/GetCurrencyForEditingHandler.php)
- [src/Core/Currency/CurrencyDataProviderInterface.php](src/Core/Currency/CurrencyDataProviderInterface.php)
- [src/Core/Domain/Currency/Command/AddCurrencyCommand.php](src/Core/Domain/Currency/Command/AddCurrencyCommand.php)
- [src/Core/Domain/Currency/Command/BulkDeleteCurrenciesCommand.php](src/Core/Domain/Currency/Command/BulkDeleteCurrenciesCommand.php)
- [src/Core/Domain/Currency/Command/BulkToggleCurrenciesStatusCommand.php](src/Core/Domain/Currency/Command/BulkToggleCurrenciesStatusCommand.php)
- [src/Core/Domain/Currency/Command/EditCurrencyCommand.php](src/Core/Domain/Currency/Command/EditCurrencyCommand.php)
- [src/Core/Domain/Currency/CommandHandler/BulkDeleteCurrenciesHandlerInterface.php](src/Core/Domain/Currency/CommandHandler/BulkDeleteCurrenciesHandlerInterface.php)
- [src/Core/Domain/Currency/CommandHandler/BulkToggleCurrenciesStatusHandlerInterface.php](src/Core/Domain/Currency/CommandHandler/BulkToggleCurrenciesStatusHandlerInterface.php)
- [src/Core/Domain/Currency/Exception/CurrencyConstraintException.php](src/Core/Domain/Currency/Exception/CurrencyConstraintException.php)
- [src/Core/Domain/Currency/Query/GetCurrencyForEditing.php](src/Core/Domain/Currency/Query/GetCurrencyForEditing.php)
- [src/Core/Domain/Currency/QueryHandler/GetCurrencyForEditingHandlerInterface.php](src/Core/Domain/Currency/QueryHandler/GetCurrencyForEditingHandlerInterface.php)
- [src/Core/Domain/Currency/QueryResult/EditableCurrency.php](src/Core/Domain/Currency/QueryResult/EditableCurrency.php)
- [src/Core/Form/ChoiceProvider/CurrencyNameByIsoCodeChoiceProvider.php](src/Core/Form/ChoiceProvider/CurrencyNameByIsoCodeChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CurrencyFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CurrencyFormDataProvider.php)
- [src/Core/Localization/CLDR/Currency.php](src/Core/Localization/CLDR/Currency.php)
- [src/Core/Localization/CLDR/CurrencyData.php](src/Core/Localization/CLDR/CurrencyData.php)
- [src/Core/Localization/CLDR/CurrencyInterface.php](src/Core/Localization/CLDR/CurrencyInterface.php)
- [src/Core/Localization/CLDR/DataLayer/CurrencyCache.php](src/Core/Localization/CLDR/DataLayer/CurrencyCache.php)
- [src/Core/Localization/CLDR/Locale.php](src/Core/Localization/CLDR/Locale.php)
- [src/Core/Localization/CLDR/LocaleData.php](src/Core/Localization/CLDR/LocaleData.php)
- [src/Core/Localization/CLDR/LocaleDataSource.php](src/Core/Localization/CLDR/LocaleDataSource.php)
- [src/Core/Localization/CLDR/LocaleInterface.php](src/Core/Localization/CLDR/LocaleInterface.php)
- [src/Core/Localization/CLDR/LocaleRepository.php](src/Core/Localization/CLDR/LocaleRepository.php)
- [src/Core/Localization/CLDR/NumberSymbolsData.php](src/Core/Localization/CLDR/NumberSymbolsData.php)
- [src/Core/Localization/CLDR/Reader.php](src/Core/Localization/CLDR/Reader.php)
- [src/Core/Localization/Currency.php](src/Core/Localization/Currency.php)
- [src/Core/Localization/Currency/CurrencyCollection.php](src/Core/Localization/Currency/CurrencyCollection.php)
- [src/Core/Localization/Currency/CurrencyData.php](src/Core/Localization/Currency/CurrencyData.php)
- [src/Core/Localization/Currency/CurrencyDataSource.php](src/Core/Localization/Currency/CurrencyDataSource.php)
- [src/Core/Localization/Currency/DataLayer/CurrencyCache.php](src/Core/Localization/Currency/DataLayer/CurrencyCache.php)
- [src/Core/Localization/Currency/DataLayer/CurrencyDatabase.php](src/Core/Localization/Currency/DataLayer/CurrencyDatabase.php)
- [src/Core/Localization/Currency/DataLayer/CurrencyInstalled.php](src/Core/Localization/Currency/DataLayer/CurrencyInstalled.php)
- [src/Core/Localization/Currency/DataLayer/CurrencyReference.php](src/Core/Localization/Currency/DataLayer/CurrencyReference.php)
- [src/Core/Localization/Currency/DataSourceInterface.php](src/Core/Localization/Currency/DataSourceInterface.php)
- [src/Core/Localization/Currency/Repository.php](src/Core/Localization/Currency/Repository.php)
- [src/Core/Localization/Currency/RepositoryInterface.php](src/Core/Localization/Currency/RepositoryInterface.php)
- [src/Core/Localization/CurrencyInterface.php](src/Core/Localization/CurrencyInterface.php)
- [src/Core/Localization/Exception/LocalizationException.php](src/Core/Localization/Exception/LocalizationException.php)
- [src/Core/Localization/Locale.php](src/Core/Localization/Locale.php)
- [src/Core/Localization/Locale/Repository.php](src/Core/Localization/Locale/Repository.php)
- [src/Core/Localization/LocaleInterface.php](src/Core/Localization/LocaleInterface.php)
- [src/Core/Localization/Number/Formatter.php](src/Core/Localization/Number/Formatter.php)
- [src/Core/Localization/Specification/Factory.php](src/Core/Localization/Specification/Factory.php)
- [src/Core/Localization/Specification/Number.php](src/Core/Localization/Specification/Number.php)
- [src/Core/Localization/Specification/NumberCollection.php](src/Core/Localization/Specification/NumberCollection.php)
- [src/Core/Localization/Specification/NumberInterface.php](src/Core/Localization/Specification/NumberInterface.php)
- [src/Core/Localization/Specification/NumberSymbolList.php](src/Core/Localization/Specification/NumberSymbolList.php)
- [src/Core/Localization/Specification/Percentage.php](src/Core/Localization/Specification/Percentage.php)
- [src/Core/Localization/Specification/Price.php](src/Core/Localization/Specification/Price.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php](src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/international/currencies.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/international/currencies.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/currency.yml](src/PrestaShopBundle/Resources/config/services/adapter/currency.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/edit.html.twig)
- [tests/Integration/Behaviour/Features/Context/CurrencyFeatureContext.php](tests/Integration/Behaviour/Features/Context/CurrencyFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/CurrencyFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CurrencyFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Currency/currency_data.feature](tests/Integration/Behaviour/Features/Scenario/Currency/currency_data.feature)
- [tests/Integration/Behaviour/Features/Scenario/Currency/currency_management.feature](tests/Integration/Behaviour/Features/Scenario/Currency/currency_management.feature)
- [tests/Integration/Core/MailTemplate/MailTemplateGeneratorTest.php](tests/Integration/Core/MailTemplate/MailTemplateGeneratorTest.php)
- [tests/Unit/Core/Domain/Currency/ValueObject/CurrencyExchangeRateTest.php](tests/Unit/Core/Domain/Currency/ValueObject/CurrencyExchangeRateTest.php)
- [tests/Unit/Core/Domain/Currency/ValueObject/CurrencyIsoCodeTest.php](tests/Unit/Core/Domain/Currency/ValueObject/CurrencyIsoCodeTest.php)
- [tests/Unit/Core/Localization/CLDR/CurrencyTest.php](tests/Unit/Core/Localization/CLDR/CurrencyTest.php)
- [tests/Unit/Core/Localization/CLDR/LocaleDataSourceTest.php](tests/Unit/Core/Localization/CLDR/LocaleDataSourceTest.php)
- [tests/Unit/Core/Localization/CLDR/LocaleTest.php](tests/Unit/Core/Localization/CLDR/LocaleTest.php)
- [tests/Unit/Core/Localization/CLDR/ReaderTest.php](tests/Unit/Core/Localization/CLDR/ReaderTest.php)
- [tests/Unit/Core/Localization/Currency/CurrencyTest.php](tests/Unit/Core/Localization/Currency/CurrencyTest.php)
- [tests/Unit/Core/Localization/Currency/RepositoryTest.php](tests/Unit/Core/Localization/Currency/RepositoryTest.php)
- [tests/Unit/Core/Localization/DataLayer/CurrencyCacheTest.php](tests/Unit/Core/Localization/DataLayer/CurrencyCacheTest.php)
- [tests/Unit/Core/Localization/DataLayer/CurrencyReferenceTest.php](tests/Unit/Core/Localization/DataLayer/CurrencyReferenceTest.php)
- [tests/Unit/Core/Localization/Locale/LocaleTest.php](tests/Unit/Core/Localization/Locale/LocaleTest.php)
- [tests/Unit/Core/Localization/Locale/RepositoryTest.php](tests/Unit/Core/Localization/Locale/RepositoryTest.php)
- [tests/Unit/Core/Localization/LocaleTest.php](tests/Unit/Core/Localization/LocaleTest.php)
- [tests/Unit/Core/Localization/Number/FormatterTest.php](tests/Unit/Core/Localization/Number/FormatterTest.php)
- [tests/Unit/Core/Localization/ReaderTest.php](tests/Unit/Core/Localization/ReaderTest.php)
- [tests/Unit/Core/Localization/Specification/NumberTest.php](tests/Unit/Core/Localization/Specification/NumberTest.php)
- [tests/Unit/Core/Localization/Specification/PercentageTest.php](tests/Unit/Core/Localization/Specification/PercentageTest.php)
- [var/cache/.gitkeep](var/cache/.gitkeep)

</details>



This page details PrestaShop's handling of currencies, localization data, and the integration with CLDR (Common Locale Data Repository). It covers the architecture of the CLDR reader, how locale specifications are derived, the layered approach to currency data, and the structure of the `localization/` data directory.

## CLDR Reader and Locale Data

PrestaShop leverages the Common Locale Data Repository (CLDR) to provide accurate and comprehensive localization data. The `PrestaShop\PrestaShop\Core\Localization\CLDR\Reader` class [src/Core/Localization/CLDR/Reader.php:19-20]() is central to reading and processing CLDR XML files.

The CLDR reader is responsible for:
- Loading CLDR XML files from the `localization/CLDR/` directory [src/Core/Localization/CLDR/Reader.php:21-23]().
- Validating locale codes [src/Core/Localization/CLDR/Reader.php:97-111]().
- Building a lookup stack for locale inheritance, allowing for fallback to parent locales when specific data is missing [src/Core/Localization/CLDR/Reader.php:140-159]().
- Extracting various locale-specific data such as number formats, currency patterns, and symbols.

The `readLocaleData` method [src/Core/Localization/CLDR/Reader.php:71-94]() takes a locale code (e.g., `fr-FR`, `en-US`) and returns a `LocaleData` object. This object aggregates data from the locale itself and its parent locales, ensuring a complete set of localization information.

### CLDR Data Structure

The CLDR data is organized into several XML files:
- `core/common/main/`: Contains main locale data for specific languages and regions (e.g., `en.xml`, `fr.xml`, `en_US.xml`).
- `core/common/supplemental/supplementalData.xml`: Provides supplemental data like currency information, language data, and parent locale mappings [src/Core/Localization/CLDR/Reader.php:48-49]().
- `core/common/supplemental/numberingSystems.xml`: Contains data about different numbering systems and their digits [src/Core/Localization/CLDR/Reader.php:56-57]().

The `initSupplementalData` method [src/Core/Localization/CLDR/Reader.php:114-137]() loads these supplemental XML files into memory.

```mermaid
graph TD
    A["Locale Code (e.g., 'fr-FR')"] --> B{CLDR Reader::readLocaleData()};
    B --> C{Validate Locale Code};
    C --> D{Get Lookup Stack (e.g., ['root', 'fr', 'fr_FR'])};
    D --> E{Load supplementalData.xml};
    D --> F{Load numberingSystems.xml};
    E --> G{Get Parent Locale};
    F --> H{Get Locale Data (from main/*.xml)};
    H --> I{Override with Parent Data};
    I --> J["LocaleData Object"];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: CLDR Data Reading Process**
Sources: [src/Core/Localization/CLDR/Reader.php:19-20](), [src/Core/Localization/CLDR/Reader.php:21-23](), [src/Core/Localization/CLDR/Reader.php:48-49](), [src/Core/Localization/CLDR/Reader.php:56-57](), [src/Core/Localization/CLDR/Reader.php:71-94](), [src/Core/Localization/CLDR/Reader.php:97-111](), [src/Core/Localization/CLDR/Reader.php:114-137](), [src/Core/Localization/CLDR/Reader.php:140-159]()

## Locale Specifications

The `PrestaShop\PrestaShop\Core\Localization\Specification\Factory` class [src/Core/Localization/Specification/Factory.php:18-21]() is responsible for building number and price specifications based on CLDR data. These specifications define how numbers, prices, and percentages should be formatted for a given locale.

Key methods include:
- `buildNumberSpecification()`: Creates a `NumberSpecification` object, defining decimal patterns, grouping, and digit precision [src/Core/Localization/Specification/Factory.php:38-54]().
- `buildPriceSpecification()`: Creates a `PriceSpecification` object, which extends number specification with currency-specific details like symbol, ISO code, and currency display type [src/Core/Localization/Specification/Factory.php:72-97]().

These specifications are then used by the `PrestaShop\PrestaShop\Core\Localization\Locale` class [src/Core/Localization/Locale.php:20-21]() to format numbers and prices. The `Locale` object holds a `NumberFormatter` [src/Core/Localization/Locale.php:38-39]() and collections of `NumberInterface` specifications [src/Core/Localization/Locale.php:43-44]().

```mermaid
graph TD
    A["CLDR Locale Data"] --> B{Specification Factory};
    B -- "buildNumberSpecification()" --> C["NumberSpecification"];
    B -- "buildPriceSpecification()" --> D["PriceSpecification"];
    C --> E["Locale::formatNumber()"];
    D --> F["Locale::formatPrice()"];
    E --> G["Formatted Number"];
    F --> H["Formatted Price"];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Locale Specification Flow**
Sources: [src/Core/Localization/Specification/Factory.php:18-21](), [src/Core/Localization/Specification/Factory.php:38-54](), [src/Core/Localization/Specification/Factory.php:72-97](), [src/Core/Localization/Locale.php:20-21](), [src/Core/Localization/Locale.php:38-39](), [src/Core/Localization/Locale.php:43-44]()

## Currency Data Layers

PrestaShop manages currency data through a layered architecture, combining CLDR data with database-stored information and cached values. This ensures flexibility and performance.

The `PrestaShop\PrestaShop\Core\Localization\Currency\Repository` [src/Core/Localization/Currency/Repository.php]() acts as the main entry point for accessing currency data. It utilizes several data sources:
- **`CurrencyReference`**: Provides base currency data from CLDR.
- **`CurrencyDatabase`**: Retrieves currency information stored in the PrestaShop database.
- **`CurrencyInstalled`**: Filters for currencies that are actively installed in the shop.
- **`CurrencyCache`**: Caches currency data for faster retrieval.

This layered approach allows PrestaShop to:
- **Retrieve official currency data**: From CLDR, including ISO codes, symbols, and default patterns.
- **Store custom currency data**: In the database, allowing merchants to define unofficial currencies or override CLDR defaults.
- **Manage currency activation**: Track which currencies are enabled for use in the shop.
- **Optimize performance**: By caching frequently accessed currency information.

The `CurrencyController` [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:56-56]() in the back office handles the administration of currencies, allowing creation, editing, and deletion. It interacts with command handlers like `AddCurrencyCommand` [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:12-12]() and `EditCurrencyCommand` [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:16-16]() to persist changes.

```mermaid
graph TD
    A["CLDR Data (localization/CLDR/)"] --> B["CurrencyReference (CLDR)"];
    C["PrestaShop Database (ps_currency, ps_currency_lang)"] --> D["CurrencyDatabase"];
    B --> E["CurrencyInstalled"];
    D --> E;
    E --> F["CurrencyCache"];
    F --> G["Currency Repository"];
    G --> H["Admin Currency Controller"];
    H --> I["Currency Forms (CurrencyType)"];
    I --> J["Command Bus (Add/Edit/Delete Currency Commands)"];
    J --> D;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Currency Data Flow**
Sources: [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:56-56](), [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:12-12](), [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:16-16](), [src/Core/Localization/Currency/Repository.php]()

### Currency Management in Back Office

The `CurrencyController` [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:56-56]() manages the "Improve -> International -> Localization -> Currencies" page.
- `indexAction()`: Displays the list of currencies using a grid and the currency settings form [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:76-94]().
- `createAction()`: Handles the creation of new currencies, utilizing `CurrencyType` form and `CurrencyFormDataHandler` [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:105-130]().

The `CurrencyType` form [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php:33-33]() defines the fields for currency creation and editing, including ISO code, exchange rate, name, symbol, and shop association. It distinguishes between official and unofficial currencies [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php:68-91]().

The `CurrencyFormDataHandler` [src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php:20-21]() processes form submissions, dispatching `AddCurrencyCommand`, `AddUnofficialCurrencyCommand`, `EditCurrencyCommand`, or `EditUnofficialCurrencyCommand` to the command bus [src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php:47-100]().

## `localization/` Data Directory

The `localization/` directory at the root of the PrestaShop installation contains various localization-related data.
- `CLDR/`: This subdirectory holds the CLDR XML files, which are the primary source of locale data for PrestaShop. It includes `core/common/main/` for locale-specific data and `core/common/supplemental/` for global supplemental data like currency and numbering systems.
- Other files/directories within `localization/` might include:
    - `install/`: Contains SQL files for installing default localization data (e.g., countries, states, currencies, languages).
    - `tax_rules/`: Defines tax rules for different countries.

This directory is crucial for ensuring PrestaShop can operate correctly in various international contexts, providing accurate currency formatting, date/time formats, and other locale-specific information.

Sources: [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:56-56](), [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:76-94](), [src/PrestaShopBundle/Controller/Admin/Improve/International/CurrencyController.php:105-130](), [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php:33-33](), [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyType.php:68-91](), [src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php:20-21](), [src/Core/Form/IdentifiableObject/DataHandler/CurrencyFormDataHandler.php:47-100]()

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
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
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php](src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php)
- [src/Adapter/Product/CommandHandler/AddProductHandler.php](src/Adapter/Product/CommandHandler/AddProductHandler.php)
- [src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php](src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php)
- [src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php](src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php)
- [src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php](src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php)
- [src/Adapter/Product/Pack/Repository/ProductPackRepository.php](src/Adapter/Product/Pack/Repository/ProductPackRepository.php)
- [src/Adapter/Product/Pack/Update/ProductPackUpdater.php](src/Adapter/Product/Pack/Update/ProductPackUpdater.php)
- [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php](src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php)
- [src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php](src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php)
- [src/Adapter/Product/Repository/ProductRepository.php](src/Adapter/Product/Repository/ProductRepository.php)
- [src/Adapter/Product/Update/ProductShopUpdater.php](src/Adapter/Product/Update/ProductShopUpdater.php)
- [src/Adapter/Product/Validate/ProductValidator.php](src/Adapter/Product/Validate/ProductValidator.php)
- [src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php)
- [src/Core/Domain/Product/Exception/CannotUpdateProductException.php](src/Core/Domain/Product/Exception/CannotUpdateProductException.php)
- [src/Core/Domain/Product/Exception/ProductConstraintException.php](src/Core/Domain/Product/Exception/ProductConstraintException.php)
- [src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php](src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php)
- [src/Core/Domain/Product/Pack/Query/GetPackedProducts.php](src/Core/Domain/Product/Pack/Query/GetPackedProducts.php)
- [src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php](src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php)
- [src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php](src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php)
- [src/Core/Domain/Product/Query/GetRelatedProducts.php](src/Core/Domain/Product/Query/GetRelatedProducts.php)
- [src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php](src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php)
- [src/Core/Domain/Product/QueryResult/ProductBasicInformation.php](src/Core/Domain/Product/QueryResult/ProductBasicInformation.php)
- [src/Core/Domain/Product/QueryResult/ProductForEditing.php](src/Core/Domain/Product/QueryResult/ProductForEditing.php)
- [src/Core/Domain/Product/QueryResult/ProductOptions.php](src/Core/Domain/Product/QueryResult/ProductOptions.php)
- [src/Core/Domain/Product/QueryResult/ProductPricesInformation.php](src/Core/Domain/Product/QueryResult/ProductPricesInformation.php)
- [src/Core/Domain/Product/QueryResult/RelatedProduct.php](src/Core/Domain/Product/QueryResult/RelatedProduct.php)
- [src/Core/Domain/Product/ValueObject/ProductCondition.php](src/Core/Domain/Product/ValueObject/ProductCondition.php)
- [src/Core/Domain/Product/ValueObject/ProductType.php](src/Core/Domain/Product/ValueObject/ProductType.php)
- [src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php](src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/product.yml](src/PrestaShopBundle/Resources/config/services/adapter/product.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)

</details>



## Purpose and Scope

Product Management encompasses the complete lifecycle of products in PrestaShop, from data modeling and storage to administration interfaces and frontend display. This system handles product creation, modification, pricing, categorization, inventory tracking, and presentation to customers.

This document provides an overview of the product management architecture. For detailed information about:
- Product data models and services, see [Product Data Model and Services](#3.1)
- Admin UI and form handling, see [Product Administration Interface](#3.2)
- Stock tracking and availability, see [Stock and Inventory Management](#3.3)
- Frontend display and templates, see [Product Display and Frontend Integration](#3.4)
- Pricing architecture and the modern calculator pipeline, see [Pricing Architecture](#3.5)
- Data persistence patterns, see [ObjectModel and ORM Layer](#2.1)
- Multi-shop configuration, see [Multi-Shop and Localization Architecture](#2.3)

---

## Core Product Architecture

### Product Class Hierarchy

The `Product` class extends `ObjectModel`, inheriting the Active Record pattern for database operations, validation, and lifecycle management. Products are stored in the `ps_product` table with associations to `ps_product_shop` (multi-shop data) and `ps_product_lang` (multilingual fields).

```mermaid
graph TB
    ObjectModel["ObjectModel<br/>classes/ObjectModel.php<br/>Base Active Record<br/>CRUD Operations"]
    Product["Product<br/>classes/Product.php<br/>$definition array"]
    Category["Category<br/>classes/Category.php<br/>Nested Set Model"]
    Manufacturer["Manufacturer<br/>classes/Manufacturer.php"]
    Supplier["Supplier<br/>classes/Supplier.php"]
    
    ObjectModel --> Product
    ObjectModel --> Category
    ObjectModel --> Manufacturer
    ObjectModel --> Supplier
    
    Product -.->|"Many-to-Many"| Category
    Product -.->|"Many-to-One"| Manufacturer
    Product -.->|"Many-to-Many"| Supplier
    
    DBProduct[("PREFIX_product<br/>Core Fields")]
    DBProductShop[("PREFIX_product_shop<br/>Shop-Specific Fields")]
    DBProductLang[("PREFIX_product_lang<br/>Multilingual Fields")]
    DBCategoryProduct[("PREFIX_category_product<br/>Association + Position")]
    
    Product --> DBProduct
    Product --> DBProductShop
    Product --> DBProductLang
    Product --> DBCategoryProduct
    Category --> DBCategoryProduct
```

**Sources**: [classes/Product.php:27-28](), [classes/ObjectModel.php:10-11](), [classes/Category.php:15-16](), [install-dev/data/db_structure.sql:77-81]()

---

## Product Definition Schema

The `Product::$definition` array declares the complete data structure, validation rules, and persistence configuration for products.

| Property Category | Storage Location | Key Fields |
|------------------|------------------|------------|
| **Core Fields** | `PREFIX_product` | `id_product`, `reference`, `ean13`, `isbn`, `upc`, `mpn`, `product_type`, `state` |
| **Shop Fields** | `PREFIX_product_shop` | `id_category_default`, `id_tax_rules_group`, `price`, `wholesale_price`, `ecotax`, `active`, `visibility`, `cache_default_attribute` |
| **Multilang Fields** | `PREFIX_product_lang` | `name`, `description`, `description_short`, `link_rewrite`, `meta_title`, `meta_description`, `available_now`, `available_later` |
| **Associations** | Various | `manufacturer`, `supplier`, `categories`, `stock_availables`, `attachments` |

**Field Type Examples**:
- `TYPE_INT`: `id_manufacturer`, `id_supplier`, `minimal_quantity` [classes/Product.php:40-75]()
- `TYPE_FLOAT`: `price`, `wholesale_price`, `weight`, `width`, `height`, `depth` [classes/Product.php:89-147]()
- `TYPE_BOOL`: `active`, `on_sale`, `online_only`, `show_price`, `available_for_order` [classes/Product.php:102-217]()
- `TYPE_STRING`: `reference`, `name`, `link_rewrite`, `condition`, `visibility` [classes/Product.php:58-223]()
- `TYPE_HTML`: `description`, `description_short` [classes/Product.php:61-64]()
- `TYPE_DATE`: `available_date`, `date_add`, `date_upd` [classes/Product.php:208-229]()

**Sources**: [classes/Product.php:27-236](), [classes/ObjectModel.php:15-23](), [classes/ObjectModel.php:104-105]()

---

## Product Types and Variants

PrestaShop supports distinct product types, each with specialized behavior and storage patterns. Modern implementation uses the `ProductType` value object.

```mermaid
graph LR
    subgraph "Product Types"
        Standard["TYPE_STANDARD<br/>ProductType::TYPE_STANDARD<br/>Simple Product"]
        Combinations["TYPE_COMBINATIONS<br/>ProductType::TYPE_COMBINATIONS<br/>Product with Attributes"]
        Pack["TYPE_PACK<br/>ProductType::TYPE_PACK<br/>Bundle of Products"]
        Virtual["TYPE_VIRTUAL<br/>ProductType::TYPE_VIRTUAL<br/>Downloadable Product"]
    end
    
    subgraph "Storage Tables"
        PSProduct[("PREFIX_product<br/>product_type field")]
        PSProductAttribute[("PREFIX_product_attribute<br/>Combination Data")]
        PSPack[("PREFIX_pack<br/>Pack Composition")]
        PSProductDownload[("PREFIX_product_download<br/>Virtual File Data")]
    end
    
    Standard --> PSProduct
    Combinations --> PSProduct
    Combinations --> PSProductAttribute
    Pack --> PSProduct
    Pack --> PSPack
    Virtual --> PSProduct
    Virtual --> PSProductDownload
```

**Type Constants**:
- `ProductType::TYPE_STANDARD`: Modern value object for standard products [classes/Product.php:16]()
- `ProductType::TYPE_COMBINATIONS`: Products with attribute variations [classes/Product.php:16]()
- `ProductType::TYPE_PACK`: Bundles of multiple products [classes/Product.php:16]()
- `ProductType::TYPE_VIRTUAL`: Downloadable products without shipping [classes/Product.php:16]()

**Combinations/Attributes**: Variations are stored in the `PREFIX_product_attribute` table. Each combination can have its own price, weight, and stock levels. The `Combination` class handles these entities.

**Sources**: [classes/Product.php:10-20](), [classes/Pack.php:1-5](), [install-dev/data/db_structure.sql:77-81]()

---

## Product Pricing Architecture

Product pricing involves base prices, tax calculations, specific prices (discounts), and context-dependent calculations. PrestaShop is migrating to a modern composable pricing system.

### Modern Pricing Pipeline

The new pricing architecture uses a calculator pipeline and value objects like `TaxablePrice`.

```mermaid
graph LR
    subgraph "Pricing Components"
        ProductCalculatorInterface["ProductCalculatorInterface<br/>PrestaShop\PrestaShop\Core\Pricing\Product\Calculator\ProductCalculatorInterface"]
        SpecificPrice["SpecificPrice<br/>classes/SpecificPrice.php"]
        TaxRulesGroup["TaxRulesGroup"]
    end

    subgraph "Data Transfer"
        ProductPrice["ProductPrice VO<br/>PrestaShop\PrestaShop\Core\Pricing\Product\ProductPrice"]
        TaxablePrice["TaxablePrice VO"]
    end

    ProductCalculatorInterface --> SpecificPrice
    ProductCalculatorInterface --> TaxRulesGroup
    ProductCalculatorInterface --> ProductPrice
    ProductPrice --> TaxablePrice
```

**Key Price Fields**:
- `price`: Base price excluding tax (stored in `PREFIX_product_shop`) [classes/Product.php:90]()
- `wholesale_price`: Purchase cost from supplier [classes/Product.php:99]()
- `unit_price`: Price per unit of measurement [classes/Product.php:111]()
- `ecotax`: Environmental tax amount [classes/Product.php:117]()
- `specificPrice`: Populated during price calculation [classes/Product.php:93]()

**Sources**: [classes/Product.php:89-117](), [classes/Product.php:22-23]()

---

## Category Association and Positioning

Products are associated with categories through a many-to-many relationship with positional ordering per category. Each product has a default category (`id_category_default`) used for canonical URLs.

### Category-Product Relationship

```mermaid
graph TB
    Product["Product<br/>id_product<br/>id_category_default"]
    Category["Category<br/>id_category<br/>Nested Set (nleft, nright)"]
    
    Product -->|"Many-to-Many"| CategoryProduct
    Category -->|"Many-to-Many"| CategoryProduct
    
    CategoryProduct["PREFIX_category_product<br/>id_category + id_product<br/>position field"]
    
    DefaultCat["Default Category<br/>Used for URLs<br/>Breadcrumbs"]
    Product -->|"id_category_default"| DefaultCat
```

**Key Category Attributes**:
- `id_parent`: Parent category ID [classes/Category.php:38]()
- `level_depth`: Depth in the category tree [classes/Category.php:44]()
- `nleft` / `nright`: Nested set model values for efficient tree traversal [classes/Category.php:47-50]()
- `id_category_default`: Product's primary category [classes/Product.php:46]()

**Sources**: [classes/Product.php:46-47](), [classes/Category.php:15-53](), [install-dev/data/db_structure.sql:77-81]()

---

## Modern Product Administration

The product administration interface uses Symfony forms with a CQRS pattern, separating read operations (Queries) from write operations (Commands). The `ProductFormDataProvider` orchestrates data retrieval.

### Product Form System Architecture

```mermaid
graph TB
    subgraph "Form Layer"
        ProductType["ProductType Form<br/>PrestaShopBundle\Form\Admin\Product\ProductType"]
        FormBuilder["FormBuilder Service"]
    end
    
    subgraph "Data Layer"
        DataProvider["ProductFormDataProvider<br/>PrestaShop\PrestaShop\Core\Form\IdentifiableObject\DataProvider\ProductFormDataProvider"]
        DataHandler["ProductFormDataHandler<br/>PrestaShop\PrestaShop\Core\Form\IdentifiableObject\Handler\ProductFormDataHandler"]
    end
    
    subgraph "CQRS Pattern"
        QueryBus["Query Bus"]
        CommandBus["Command Bus"]
        GetProductForEditing["GetProductForEditing Query<br/>PrestaShop\PrestaShop\Adapter\Product\Query\GetProductForEditing"]
        UpdateProductCommand["UpdateProductCommand<br/>PrestaShop\PrestaShop\Adapter\Product\Command\UpdateProductCommand"]
    end
    
    ProductType --> DataProvider
    ProductType --> DataHandler
    
    DataProvider --> QueryBus
    QueryBus --> GetProductForEditing
    
    DataHandler --> CommandBus
    CommandBus --> UpdateProductCommand
```

**Core Services**:
- `ProductFormDataProvider`: Loads data for the product form.
- `GetProductForEditingHandler`: Handles the retrieval query for product editing [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php:60-65]().
- `AddProductHandler`: Processes the add product command [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:71-74]().
- `UpdateProductHandler`: Processes the update command.

**Sources**: [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:60-170](), [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php:60-65](), [src/Adapter/Product/CommandHandler/AddProductHandler.php:1-5]()

---

## Product Hooks and Extensibility

PrestaShop's hook system allows modules to interact with product lifecycle events.

**Common Product Hooks**:
- `actionProductAdd`: Triggered after a product is created.
- `actionProductUpdate`: Triggered after a product is modified.
- `actionProductDelete`: Triggered before a product is removed.
- `displayAdminProductsExtra`: Allows modules to add extra tabs/content to the admin product form.

**Sources**: [classes/ObjectModel.php:11-12](), [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:1-10]()

---

## Multi-Shop and Multi-Language Support

Products support both multi-shop and multi-language configurations via the `ObjectModel` and `Shop` systems.

**Multi-Shop Fields** (`PREFIX_product_shop`):
- `price`, `active`, `visibility`, `id_category_default`, `id_tax_rules_group`.

**Multi-Language Fields** (`PREFIX_product_lang`):
- `name`, `description`, `description_short`, `link_rewrite`, `meta_title`.

**Sources**: [classes/Product.php:58-64](), [classes/shop/Shop.php:141-182](), [classes/ObjectModel.php:27-30]()

---

## Search and Indexation

Products are indexed for search functionality. The `indexed` field tracks status, and the `Search` class handles keyword extraction.

**Key Search Components**:
- `Product::$indexed`: Boolean flag for search index status [classes/Product.php:219-220]()
- `Search`: Core class for search operations and index management [classes/Search.php:1-10]()
- `AdminSearchConfController`: Manages search configuration and weightings.

**Sources**: [classes/Product.php:219-220](), [classes/Search.php:1-10]()

---

# Page: Product Data Model and Services

# Product Data Model and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/pages/attribute/form/attribute-form-map.ts](admin-dev/themes/new-theme/js/pages/attribute/form/attribute-form-map.ts)
- [admin-dev/themes/new-theme/js/pages/attribute/form/index.ts](admin-dev/themes/new-theme/js/pages/attribute/form/index.ts)
- [admin-dev/themes/new-theme/js/pages/category/category-map.ts](admin-dev/themes/new-theme/js/pages/category/category-map.ts)
- [admin-dev/themes/new-theme/js/pages/category/edit/index.ts](admin-dev/themes/new-theme/js/pages/category/edit/index.ts)
- [admin-dev/themes/new-theme/js/pages/feature/feature-value/form.ts](admin-dev/themes/new-theme/js/pages/feature/feature-value/form.ts)
- [admin-dev/themes/new-theme/js/pages/feature/feature-value/index.ts](admin-dev/themes/new-theme/js/pages/feature/feature-value/index.ts)
- [src/Adapter/Attribute/CommandHandler/AddAttributeHandler.php](src/Adapter/Attribute/CommandHandler/AddAttributeHandler.php)
- [src/Adapter/Attribute/CommandHandler/EditAttributeHandler.php](src/Adapter/Attribute/CommandHandler/EditAttributeHandler.php)
- [src/Adapter/Attribute/QueryHandler/GetAttributeForEditingHandler.php](src/Adapter/Attribute/QueryHandler/GetAttributeForEditingHandler.php)
- [src/Adapter/Attribute/Repository/AttributeRepository.php](src/Adapter/Attribute/Repository/AttributeRepository.php)
- [src/Adapter/Attribute/Validate/AttributeValidator.php](src/Adapter/Attribute/Validate/AttributeValidator.php)
- [src/Adapter/AttributeGroup/CommandHandler/AddAttributeGroupHandler.php](src/Adapter/AttributeGroup/CommandHandler/AddAttributeGroupHandler.php)
- [src/Adapter/AttributeGroup/CommandHandler/EditAttributeGroupHandler.php](src/Adapter/AttributeGroup/CommandHandler/EditAttributeGroupHandler.php)
- [src/Adapter/AttributeGroup/QueryHandler/GetAttributeGroupForEditingHandler.php](src/Adapter/AttributeGroup/QueryHandler/GetAttributeGroupForEditingHandler.php)
- [src/Adapter/AttributeGroup/Repository/AttributeGroupRepository.php](src/Adapter/AttributeGroup/Repository/AttributeGroupRepository.php)
- [src/Adapter/AttributeGroup/Validate/AttributeGroupValidator.php](src/Adapter/AttributeGroup/Validate/AttributeGroupValidator.php)
- [src/Adapter/Category/CommandHandler/AddCategoryHandler.php](src/Adapter/Category/CommandHandler/AddCategoryHandler.php)
- [src/Adapter/Category/CommandHandler/AddRootCategoryHandler.php](src/Adapter/Category/CommandHandler/AddRootCategoryHandler.php)
- [src/Adapter/Category/CommandHandler/EditCategoryHandler.php](src/Adapter/Category/CommandHandler/EditCategoryHandler.php)
- [src/Adapter/Category/CommandHandler/EditRootCategoryHandler.php](src/Adapter/Category/CommandHandler/EditRootCategoryHandler.php)
- [src/Adapter/Category/QueryHandler/GetCategoryForEditingHandler.php](src/Adapter/Category/QueryHandler/GetCategoryForEditingHandler.php)
- [src/Adapter/Language/ContextLanguageProvider.php](src/Adapter/Language/ContextLanguageProvider.php)
- [src/Adapter/Product/AttributeGroup/QueryHandler/GetProductAttributeGroupsHandler.php](src/Adapter/Product/AttributeGroup/QueryHandler/GetProductAttributeGroupsHandler.php)
- [src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php](src/Adapter/Product/Combination/QueryHandler/SearchCombinationsForAssociationHandler.php)
- [src/Adapter/Product/CommandHandler/AddProductHandler.php](src/Adapter/Product/CommandHandler/AddProductHandler.php)
- [src/Adapter/Product/CommandHandler/BulkDeleteProductHandler.php](src/Adapter/Product/CommandHandler/BulkDeleteProductHandler.php)
- [src/Adapter/Product/CommandHandler/DeleteProductHandler.php](src/Adapter/Product/CommandHandler/DeleteProductHandler.php)
- [src/Adapter/Product/Image/ProductImageProvider.php](src/Adapter/Product/Image/ProductImageProvider.php)
- [src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php](src/Adapter/Product/Pack/CommandHandler/RemoveAllProductsFromPackHandler.php)
- [src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php](src/Adapter/Product/Pack/CommandHandler/SetPackProductsHandler.php)
- [src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php](src/Adapter/Product/Pack/QueryHandler/GetPackedProductsHandler.php)
- [src/Adapter/Product/Pack/Repository/ProductPackRepository.php](src/Adapter/Product/Pack/Repository/ProductPackRepository.php)
- [src/Adapter/Product/Pack/Update/ProductPackUpdater.php](src/Adapter/Product/Pack/Update/ProductPackUpdater.php)
- [src/Adapter/Product/ProductDeleter.php](src/Adapter/Product/ProductDeleter.php)
- [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php](src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php)
- [src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php](src/Adapter/Product/QueryHandler/GetRelatedProductsHandler.php)
- [src/Adapter/Product/Repository/ProductRepository.php](src/Adapter/Product/Repository/ProductRepository.php)
- [src/Adapter/Product/Shop/CommandHandler/SetProductShopsHandler.php](src/Adapter/Product/Shop/CommandHandler/SetProductShopsHandler.php)
- [src/Adapter/Product/Update/ProductDuplicator.php](src/Adapter/Product/Update/ProductDuplicator.php)
- [src/Adapter/Product/Update/ProductShopUpdater.php](src/Adapter/Product/Update/ProductShopUpdater.php)
- [src/Adapter/Product/Validate/ProductValidator.php](src/Adapter/Product/Validate/ProductValidator.php)
- [src/Adapter/Shop/Repository/ShopGroupRepository.php](src/Adapter/Shop/Repository/ShopGroupRepository.php)
- [src/Core/Domain/AttributeGroup/Attribute/Command/AddAttributeCommand.php](src/Core/Domain/AttributeGroup/Attribute/Command/AddAttributeCommand.php)
- [src/Core/Domain/AttributeGroup/Attribute/Command/EditAttributeCommand.php](src/Core/Domain/AttributeGroup/Attribute/Command/EditAttributeCommand.php)
- [src/Core/Domain/AttributeGroup/Attribute/Exception/AttributeConstraintException.php](src/Core/Domain/AttributeGroup/Attribute/Exception/AttributeConstraintException.php)
- [src/Core/Domain/AttributeGroup/Attribute/QueryResult/EditableAttribute.php](src/Core/Domain/AttributeGroup/Attribute/QueryResult/EditableAttribute.php)
- [src/Core/Domain/AttributeGroup/Attribute/ValueObject/AttributeId.php](src/Core/Domain/AttributeGroup/Attribute/ValueObject/AttributeId.php)
- [src/Core/Domain/AttributeGroup/Command/AddAttributeGroupCommand.php](src/Core/Domain/AttributeGroup/Command/AddAttributeGroupCommand.php)
- [src/Core/Domain/AttributeGroup/Command/EditAttributeGroupCommand.php](src/Core/Domain/AttributeGroup/Command/EditAttributeGroupCommand.php)
- [src/Core/Domain/AttributeGroup/Exception/AttributeGroupConstraintException.php](src/Core/Domain/AttributeGroup/Exception/AttributeGroupConstraintException.php)
- [src/Core/Domain/AttributeGroup/Exception/AttributeGroupException.php](src/Core/Domain/AttributeGroup/Exception/AttributeGroupException.php)
- [src/Core/Domain/AttributeGroup/Exception/AttributeGroupNotFoundException.php](src/Core/Domain/AttributeGroup/Exception/AttributeGroupNotFoundException.php)
- [src/Core/Domain/AttributeGroup/Exception/CannotAddAttributeGroupException.php](src/Core/Domain/AttributeGroup/Exception/CannotAddAttributeGroupException.php)
- [src/Core/Domain/AttributeGroup/Exception/CannotUpdateAttributeGroupException.php](src/Core/Domain/AttributeGroup/Exception/CannotUpdateAttributeGroupException.php)
- [src/Core/Domain/AttributeGroup/Exception/InvalidAttributeGroupTypeException.php](src/Core/Domain/AttributeGroup/Exception/InvalidAttributeGroupTypeException.php)
- [src/Core/Domain/AttributeGroup/QueryResult/EditableAttributeGroup.php](src/Core/Domain/AttributeGroup/QueryResult/EditableAttributeGroup.php)
- [src/Core/Domain/AttributeGroup/ValueObject/AttributeGroupId.php](src/Core/Domain/AttributeGroup/ValueObject/AttributeGroupId.php)
- [src/Core/Domain/AttributeGroup/ValueObject/AttributeGroupType.php](src/Core/Domain/AttributeGroup/ValueObject/AttributeGroupType.php)
- [src/Core/Domain/Category/CategorySettings.php](src/Core/Domain/Category/CategorySettings.php)
- [src/Core/Domain/Category/Command/AddCategoryCommand.php](src/Core/Domain/Category/Command/AddCategoryCommand.php)
- [src/Core/Domain/Category/Command/AddRootCategoryCommand.php](src/Core/Domain/Category/Command/AddRootCategoryCommand.php)
- [src/Core/Domain/Category/Command/EditCategoryCommand.php](src/Core/Domain/Category/Command/EditCategoryCommand.php)
- [src/Core/Domain/Category/Command/EditRootCategoryCommand.php](src/Core/Domain/Category/Command/EditRootCategoryCommand.php)
- [src/Core/Domain/Category/QueryResult/EditableCategory.php](src/Core/Domain/Category/QueryResult/EditableCategory.php)
- [src/Core/Domain/Category/SeoSettings.php](src/Core/Domain/Category/SeoSettings.php)
- [src/Core/Domain/Feature/FeatureValueSettings.php](src/Core/Domain/Feature/FeatureValueSettings.php)
- [src/Core/Domain/Product/AttributeGroup/Query/GetProductAttributeGroups.php](src/Core/Domain/Product/AttributeGroup/Query/GetProductAttributeGroups.php)
- [src/Core/Domain/Product/AttributeGroup/QueryHandler/GetProductAttributeGroupsHandlerInterface.php](src/Core/Domain/Product/AttributeGroup/QueryHandler/GetProductAttributeGroupsHandlerInterface.php)
- [src/Core/Domain/Product/Command/BulkDeleteProductCommand.php](src/Core/Domain/Product/Command/BulkDeleteProductCommand.php)
- [src/Core/Domain/Product/Command/DeleteProductCommand.php](src/Core/Domain/Product/Command/DeleteProductCommand.php)
- [src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/AddProductHandlerInterface.php)
- [src/Core/Domain/Product/CommandHandler/BulkDeleteProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/BulkDeleteProductHandlerInterface.php)
- [src/Core/Domain/Product/CommandHandler/DeleteProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/DeleteProductHandlerInterface.php)
- [src/Core/Domain/Product/Exception/CannotBulkDeleteProductException.php](src/Core/Domain/Product/Exception/CannotBulkDeleteProductException.php)
- [src/Core/Domain/Product/Exception/CannotDeleteProductException.php](src/Core/Domain/Product/Exception/CannotDeleteProductException.php)
- [src/Core/Domain/Product/Exception/CannotUpdateProductException.php](src/Core/Domain/Product/Exception/CannotUpdateProductException.php)
- [src/Core/Domain/Product/Exception/InvalidProductShopAssociationException.php](src/Core/Domain/Product/Exception/InvalidProductShopAssociationException.php)
- [src/Core/Domain/Product/Exception/ProductConstraintException.php](src/Core/Domain/Product/Exception/ProductConstraintException.php)
- [src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php](src/Core/Domain/Product/Pack/Command/SetPackProductsCommand.php)
- [src/Core/Domain/Product/Pack/Query/GetPackedProducts.php](src/Core/Domain/Product/Pack/Query/GetPackedProducts.php)
- [src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php](src/Core/Domain/Product/Pack/QueryHandler/GetPackedProductsHandlerInterface.php)
- [src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php](src/Core/Domain/Product/Pack/QueryResult/PackedProductDetails.php)
- [src/Core/Domain/Product/Query/GetProductForEditing.php](src/Core/Domain/Product/Query/GetProductForEditing.php)
- [src/Core/Domain/Product/Query/GetRelatedProducts.php](src/Core/Domain/Product/Query/GetRelatedProducts.php)
- [src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php](src/Core/Domain/Product/QueryHandler/GetRelatedProductsHandlerInterface.php)
- [src/Core/Domain/Product/QueryResult/ProductBasicInformation.php](src/Core/Domain/Product/QueryResult/ProductBasicInformation.php)
- [src/Core/Domain/Product/QueryResult/ProductForEditing.php](src/Core/Domain/Product/QueryResult/ProductForEditing.php)
- [src/Core/Domain/Product/QueryResult/ProductOptions.php](src/Core/Domain/Product/QueryResult/ProductOptions.php)
- [src/Core/Domain/Product/QueryResult/ProductPricesInformation.php](src/Core/Domain/Product/QueryResult/ProductPricesInformation.php)
- [src/Core/Domain/Product/QueryResult/RelatedProduct.php](src/Core/Domain/Product/QueryResult/RelatedProduct.php)
- [src/Core/Domain/Product/Shop/Command/SetProductShopsCommand.php](src/Core/Domain/Product/Shop/Command/SetProductShopsCommand.php)
- [src/Core/Domain/Product/ValueObject/ProductCondition.php](src/Core/Domain/Product/ValueObject/ProductCondition.php)
- [src/Core/Domain/Product/ValueObject/ProductType.php](src/Core/Domain/Product/ValueObject/ProductType.php)
- [src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php](src/Core/Form/ChoiceProvider/ProductConditionChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/DataHandler/AttributeFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/AttributeFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/AttributeGroupFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/AttributeGroupFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CategoryFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CategoryFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/FeatureValueFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/FeatureValueFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/RootCategoryFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/RootCategoryFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/AttributeFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/AttributeFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/AttributeGroupFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/AttributeGroupFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CategoryFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CategoryFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/FeatureValueFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/FeatureValueFormDataProvider.php)
- [src/Core/Grid/Action/Type/LinkGridAction.php](src/Core/Grid/Action/Type/LinkGridAction.php)
- [src/Core/Grid/Definition/Factory/AttributeGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/AttributeGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/AttributeGroupGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/AttributeGroupGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/CategoryGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CategoryGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/FeatureGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/FeatureGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/FeatureValueGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/FeatureValueGridDefinitionFactory.php)
- [src/Core/Grid/Factory/CategoryGridFactoryDecorator.php](src/Core/Grid/Factory/CategoryGridFactoryDecorator.php)
- [src/Core/Grid/Factory/FeatureValueGridFactory.php](src/Core/Grid/Factory/FeatureValueGridFactory.php)
- [src/Core/Grid/Query/AttributeGroupQueryBuilder.php](src/Core/Grid/Query/AttributeGroupQueryBuilder.php)
- [src/Core/Grid/Query/AttributeQueryBuilder.php](src/Core/Grid/Query/AttributeQueryBuilder.php)
- [src/Core/Grid/Query/CategoryQueryBuilder.php](src/Core/Grid/Query/CategoryQueryBuilder.php)
- [src/Core/Grid/Query/FeatureValueQueryBuilder.php](src/Core/Grid/Query/FeatureValueQueryBuilder.php)
- [src/Core/Grid/Search/ShopSearchCriteriaInterface.php](src/Core/Grid/Search/ShopSearchCriteriaInterface.php)
- [src/Core/Language/ContextLanguageProviderInterface.php](src/Core/Language/ContextLanguageProviderInterface.php)
- [src/Core/Search/Builder/TypedBuilder/FeatureValueFiltersBuilder.php](src/Core/Search/Builder/TypedBuilder/FeatureValueFiltersBuilder.php)
- [src/Core/Search/Filters/AttributeGroupFilters.php](src/Core/Search/Filters/AttributeGroupFilters.php)
- [src/Core/Search/Filters/CategoryFilters.php](src/Core/Search/Filters/CategoryFilters.php)
- [src/Core/Search/ShopFilters.php](src/Core/Search/ShopFilters.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttributeController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttributeController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttributeGroupController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttributeGroupController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CategoryController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CategoryController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/FeatureController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/FeatureController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/FeatureValueController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/FeatureValueController.php)
- [src/PrestaShopBundle/Form/Admin/Catalog/Category/AbstractCategoryType.php](src/PrestaShopBundle/Form/Admin/Catalog/Category/AbstractCategoryType.php)
- [src/PrestaShopBundle/Form/Admin/Catalog/Category/CategoryType.php](src/PrestaShopBundle/Form/Admin/Catalog/Category/CategoryType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Catalog/AttributeGroupType.php](src/PrestaShopBundle/Form/Admin/Sell/Catalog/AttributeGroupType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Catalog/AttributeType.php](src/PrestaShopBundle/Form/Admin/Sell/Catalog/AttributeType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Catalog/FeatureValueType.php](src/PrestaShopBundle/Form/Admin/Sell/Catalog/FeatureValueType.php)
- [src/PrestaShopBundle/Form/Admin/Type/CategorySeoPreviewType.php](src/PrestaShopBundle/Form/Admin/Type/CategorySeoPreviewType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ImageWithPreviewType.php](src/PrestaShopBundle/Form/Admin/Type/ImageWithPreviewType.php)
- [src/PrestaShopBundle/Form/Admin/Type/TextWithRecommendedLengthType.php](src/PrestaShopBundle/Form/Admin/Type/TextWithRecommendedLengthType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/_catalog.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/_catalog.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/categories.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/categories.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/features.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/features.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/attribute.yml](src/PrestaShopBundle/Resources/config/services/adapter/attribute.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/attribute_group.yml](src/PrestaShopBundle/Resources/config/services/adapter/attribute_group.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/category.yml](src/PrestaShopBundle/Resources/config/services/adapter/category.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product.yml](src/PrestaShopBundle/Resources/config/services/adapter/product.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_pack.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Grid/link.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Grid/link.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/pagination.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/pagination.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Attribute/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Attribute/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/AttributeGroup/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/FormTheme/category.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/FormTheme/category.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/create_root.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/create_root.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/edit_root.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/edit_root.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/FeatureValue/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Features/index.html.twig)
- [tests/Integration/Behaviour/Features/Context/Domain/AttributeFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/AttributeFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/AttributeGroupFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/AttributeGroupFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/AbstractShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/AbstractShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/CombinationShopFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/CombinationShopFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/SearchCombinationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/CommonProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/DeleteProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/DeleteProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/DuplicateProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/DuplicateProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/OptionsAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/OptionsAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/PricesAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/PricesAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/ProductShopFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/ProductShopFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/RelatedProductsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/SearchProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/SeoAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/SeoAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/ShippingAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/ShippingAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/StockAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/StockAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdatePackFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateTagsFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Attribute/attribute_management.feature](tests/Integration/Behaviour/Features/Scenario/Attribute/attribute_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/AttributeGroup/attribute_group_management.feature](tests/Integration/Behaviour/Features/Scenario/AttributeGroup/attribute_group_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/search_combinations_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/bulk_delete_product_multishop.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/bulk_delete_product_multishop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/delete_product_multishop.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/delete_product_multishop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/duplicate_product_multishop.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/duplicate_product_multishop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/set_product_images_for_all_shops.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/set_product_images_for_all_shops.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/shop_management.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/shop_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Shop/update_pack_multishop.feature](tests/Integration/Behaviour/Features/Scenario/Product/Shop/update_pack_multishop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/unit_price_with_specific_price.feature](tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/unit_price_with_specific_price.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/add_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/bulk_duplicate_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/bulk_duplicate_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/delete_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/delete_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/duplicate_product.feature](tests/Integration/Behaviour/Features/Scenario/Product/duplicate_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/product_indexation.feature](tests/Integration/Behaviour/Features/Scenario/Product/product_indexation.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature](tests/Integration/Behaviour/Features/Scenario/Product/search_products_for_association.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_basic_information.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_customization_fields.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_details.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_options.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_pack.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_related_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_seo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_tags.feature)
- [tests/Resources/SampleShopFilters.php](tests/Resources/SampleShopFilters.php)
- [tests/Unit/Adapter/Product/Image/ProductImageProviderTest.php](tests/Unit/Adapter/Product/Image/ProductImageProviderTest.php)

</details>



## Purpose and Scope

This document details the data models and service layer for product management in PrestaShop. It covers the `Product` entity model, related entities (categories, manufacturers, suppliers, features, attributes), multi-language/multi-shop support, and the CQRS-based service layer for product operations.

For information about the admin UI for managing products, see [Product Administration Interface](#3.2). For stock and inventory tracking, see [Stock and Inventory Management](#3.3). For frontend product display, see [Product Display and Frontend Integration](#3.4).

---

## Product ObjectModel

The `Product` class extends `ObjectModel`, PrestaShop's Active Record ORM pattern, providing CRUD operations, validation, and lifecycle hooks.

### Core Product Definition

The `Product::$definition` array maps object properties to the database schema. Important fields include:

| Property               | Type    | Description                          | Scope        |
|------------------------|---------|------------------------------------|--------------|
| `id_manufacturer`      | INT     | Manufacturer identifier             | Classic      |
| `id_supplier`          | INT     | Supplier identifier                 | Classic      |
| `id_category_default`  | INT     | Default category ID                 | Shop-specific|
| `reference`            | STRING  | Product reference code              | Classic      |
| `price`                | FLOAT   | Base price (tax excluded)           | Shop-specific|
| `wholesale_price`      | FLOAT   | Wholesale cost                     | Shop-specific|
| `ean13`, `isbn`, `upc`, `mpn` | STRING | Product identifiers           | Classic      |
| `width`, `height`, `depth`, `weight` | FLOAT | Physical dimensions         | Classic      |
| `active`               | BOOL    | Product visibility status          | Shop-specific|
| `redirect_type`        | STRING  | Redirection type on 404            | Shop-specific|
| `name`                 | STRING (multilang) | Product name               | Multi-language|
| `description`          | HTML (multilang) | Long description              | Multi-language|
| `description_short`    | HTML (multilang) | Short description             | Multi-language|
| `link_rewrite`         | STRING (multilang) | SEO-friendly URL slug        | Multi-language|

**Product Types (`ProductType` constants):**

- `TYPE_STANDARD` - Regular single product.
- `TYPE_PACK` - Bundle of multiple products.
- `TYPE_VIRTUAL` - Downloadable or service product.
- `TYPE_COMBINATIONS` - Product with attribute variations.

These types support different product behaviors and data structures in the system.

Sources: [classes/Product.php:40-235](), [classes/Product.php:431-551]()

### Product Lifecycle and Hooks

The main lifecycle for creating a product involves several steps with validation and persistence hooks:

```mermaid
graph TB
    subgraph "Product_Persistence_Flow"
        New["new Product()"]
        Add["Product::add()"]
        BeforeAdd["Hook: actionObjectProductAddBefore"]
        Validate["ObjectModel::validateFields()"]
        InsertDB["Insert into ps_product"]
        InsertShop["Insert into ps_product_shop"]
        InsertLang["Insert into ps_product_lang"]
        StockInit["StockAvailable::setProductOutOfStock()"]
        GroupReduction["Product::setGroupReduction()"]
        UnitRatio["Product::updateUnitRatio()"]
        SaveHook["Hook: actionProductSave"]
        AfterAdd["Hook: actionObjectProductAddAfter"]
    end

    New --> Add
    Add --> BeforeAdd
    BeforeAdd --> Validate
    Validate --> InsertDB
    InsertDB --> InsertShop
    InsertShop --> InsertLang
    InsertLang --> StockInit
    StockInit --> GroupReduction
    GroupReduction --> UnitRatio
    UnitRatio --> SaveHook
    SaveHook --> AfterAdd
```

The `add()` method manages multi-table insertion, calculates `level_depth` for the default category, initializes stock, and triggers legacy hooks for module integrations.

Sources: [classes/Product.php:758-793](), [classes/ObjectModel.php:503-596](), [classes/ObjectModel.php:194-199]()

---

## Related Entity Models

### Category Model

Categories organize products hierarchically with a nested set model, using `nleft` and `nright` fields to represent tree structure.

```mermaid
graph LR
    Category["CategoryCore"]
    CategoryLang["ps_category_lang"]
    CategoryShop["ps_category_shop"]
    
    Category --> |"nleft, nright"| NestedSet["Nested Set Tree"]
    Category --> |"id_parent"| ParentChild["Parent-Child Hierarchy"]
    Category --> CategoryLang
    Category --> CategoryShop
    
    CategoryFields["Key Fields:<br/>• name (multilang)<br/>• description (multilang)<br/>• active<br/>• level_depth<br/>• position"]
```

The model supports translations via `ps_category_lang` and shop-specific data via `ps_category_shop`. Tree operations like `calcLevelDepth()` maintain category hierarchy depth.

Categories support SEO and redirection features similarly to products.

Sources: [classes/Category.php:15-131](), [classes/Category.php:192-194]()

### Manufacturer and Supplier Models

These models represent external product associations:

| Model        | Purpose             | Key Fields    |
|--------------|---------------------|---------------|
| `Manufacturer`| Brands or producers | `name`, `active` |
| `Supplier`    | Product sources     | `name`, `active` |

Products link to a default manufacturer and supplier via IDs. Complex source relations are handled separately by the `ProductSupplier` entity.

Sources: [classes/Manufacturer.php](), [classes/Supplier.php:1-50](), [classes/Product.php:40-43]()

### Combinations and Attributes

Product variants are managed via combinations which group attribute values.

- **AttributeGroup**: Defines groups like "Color" or "Size".
- **Attribute**: Specific value within a group, e.g., "Red".
- **Combination** (internally `ProductAttribute`): Specific attribute sets assigned to a product with their own properties (price impact, EAN13, weight).

These support variant-specific pricing and availability.

Sources: [classes/Combination.php:1-100](), [classes/AttributeGroup.php:1-50](), [controllers/admin/AdminImportController.php:105-132]()

---

## Multi-Language and Multi-Shop Support

### Multi-Language Architecture

Fields with `'lang' => true` in `ObjectModel::$definition` are stored in language-specific tables suffixed with `_lang`.

```mermaid
graph LR
    subgraph "ps_product"
        ProductID["id_product"]
        Reference["reference"]
    end

    subgraph "ps_product_lang"
        LangKey["id_product + id_lang + id_shop"]
        Name["name"]
        Description["description"]
        LinkRewrite["link_rewrite"]
    end

    ProductID --> LangKey
```

`ObjectModel` handles multi-language via arrays keyed by language IDs for translating fields like name, description, and SEO info.

Sources: [classes/ObjectModel.php:108-112](), [classes/Product.php:431-551]()

### Multi-Shop Architecture

PrestaShop supports multiple shops within one installation, with selective data sharing or isolation.

Product data shared or overridden per shop is stored in `ps_product_shop` table, holding fields such as:

- `price`
- `active` status
- `id_category_default`

Shop context constants:

- `Shop::CONTEXT_SHOP` - affects one specific shop.
- `Shop::CONTEXT_ALL` - affects all shops (global).

This allows per-shop customization of product data.

Sources: [classes/shop/Shop.php:85-108](), [classes/Product.php:48-49]()

---

## Pricing Model

Product pricing in PrestaShop is a multi-layered composite involving base price, taxes, specific price rules, and discounts.

```mermaid
graph TB
    BasePrice["Product::price (base)"]
    TaxRules["TaxRulesGroup entity"]
    SpecificPrice["SpecificPrice entity"]

    BasePrice --> PriceCalculator["Product price calculation pipeline"]
    TaxRules --> PriceCalculator
    SpecificPrice --> PriceCalculator
    
    PriceCalculator --> FinalPrice["Final computed price"]
```

- **Base Price:** Raw product price set in the database.
- **Tax Rules:** Applied according to regional rules and tax groups.
- **Specific Prices:** Special price rules for quantities, customers, or promotional time periods.

This system supports complex price computations dynamically at runtime.

Sources: [classes/Product.php:89-94](), [classes/SpecificPrice.php](), [classes/Product.php:822-867]()

---

## Service Layer (CQRS Pattern)

PrestaShop 8+ uses a modern CQRS (Command Query Responsibility Segregation) architecture implemented with Symfony Messenger to decouple reads and writes in product management.

### Data Providers (Queries)

Product data retrieval for edit forms and display is handled by data providers such as `ProductFormDataProvider`.

They package product data from multiple repositories and legacy models into a read-optimized data structure (`ProductForEditing`).

Sources: [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php]()

### Command Handlers (Writes)

Commands encapsulate write operations on products. Examples include:

| Service                                  | Responsibility                                    |
|------------------------------------------|-------------------------------------------------|
| `AddProductHandler`                      | Handles product creation                          |
| `DeleteProductHandler`                   | Handles product deletion and cleanup             |
| `SetProductTagsHandler`                  | Updates product search tags                       |
| `UpdateProductsPositionsHandler`        | Updates product positioning in categories grids  |
| `SetAssociatedProductCategoriesHandler` | Updates product-category associations             |

These command handlers execute business logic for each operation, interacting directly with repositories and legacy models as needed.

Sources: [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:8-170]()

### Form Handlers

`ProductFormDataHandler` is a coordinating service that receives form input, validates it, and dispatches a sequence of commands to update different parts of the product data (basic info, categories, attachments, suppliers).

This service orchestrates the full update cycle for a product form submission.

Sources: [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml:1-50]()

---

## Complete Product Data Flow

The following diagram illustrates the main flow from the admin UI to the persistence layer and domain repositories via the CQRS approach.

```mermaid
graph TB
    subgraph "Presentation_Layer"
        AdminUI["Symfony Form (ProductType)"]
    end
    
    subgraph "Application_Layer"
        DataHandler["ProductFormDataHandler"]
        CommandBus["Symfony Messenger Command Bus"]
    end
    
    subgraph "Domain_Layer"
        Handler["UpdateProductHandler and Other Command Handlers"]
        Repository["ProductRepository (DBAL)"]
        LegacyModel["ProductCore (ObjectModel)"]
    end
    
    subgraph "Persistence"
        DB[("MySQL Database")]
    end
    
    AdminUI --> DataHandler
    DataHandler --> CommandBus
    CommandBus --> Handler
    Handler --> Repository
    Handler --> LegacyModel
    Repository --> DB
    LegacyModel --> DB
```

This decouples the form submission and UI concerns from the domain logic and persistence.

Sources: [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:142-155](), [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml:1-20]()

---

## Summary

PrestaShop's Product data model is a complex system that integrates legacy ObjectModel ORM with modern Symfony CQRS service layers. It supports multi-language and multi-shop capabilities and separates read and write operations through command handlers and query handlers. Related entities such as categories, manufacturers, suppliers, features, attributes, and combinations are tightly integrated in the domain model supporting rich product functionalities including pricing, stock, SEO, and presentation.

---

## Sources

- [src/PrestaShopBundle/Resources/config/services/adapter/product.yml:8-170]()
- [src/Adapter/Product/Repository/ProductRepository.php:1-177]()
- [src/Adapter/Product/QueryHandler/GetProductForEditingHandler.php:1-170]()
- [classes/Product.php:40-235]()
- [classes/Product.php:431-551]()
- [classes/ObjectModel.php:194-199]()
- [classes/ObjectModel.php:503-596]()
- [classes/Category.php:15-131]()
- [classes/Category.php:192-194]()
- [classes/Manufacturer.php]()
- [classes/Supplier.php]()
- [controllers/admin/AdminImportController.php:105-132]()
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/features.yml]()
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/FeatureController.php:39-162]()
- [classes/Combination.php]()
- [classes/AttributeGroup.php]()
- [classes/shop/Shop.php:85-108]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml:1-50]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml:1-20]()

---

# Page: Product Administration Interface

# Product Administration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/js/bundle/modal-confirmation.js](admin-dev/themes/default/js/bundle/modal-confirmation.js)
- [admin-dev/themes/default/js/bundle/product/default-category.js](admin-dev/themes/default/js/bundle/product/default-category.js)
- [admin-dev/themes/default/js/bundle/product/form.js](admin-dev/themes/default/js/bundle/product/form.js)
- [admin-dev/themes/default/js/bundle/product/product-category-tags.js](admin-dev/themes/default/js/bundle/product/product-category-tags.js)
- [admin-dev/themes/default/js/bundle/product/product-combinations.js](admin-dev/themes/default/js/bundle/product/product-combinations.js)
- [admin-dev/themes/default/js/bundle/product/product-manufacturer.js](admin-dev/themes/default/js/bundle/product/product-manufacturer.js)
- [admin-dev/themes/default/js/bundle/product/product-related.js](admin-dev/themes/default/js/bundle/product/product-related.js)
- [admin-dev/themes/default/js/bundle/right-sidebar.js](admin-dev/themes/default/js/bundle/right-sidebar.js)
- [admin-dev/themes/default/js/bundle/utils/animations.js](admin-dev/themes/default/js/bundle/utils/animations.js)
- [admin-dev/themes/default/js/modernizr-loads.js](admin-dev/themes/default/js/modernizr-loads.js)
- [admin-dev/themes/new-theme/js/app/utils/serp/index.js](admin-dev/themes/new-theme/js/app/utils/serp/index.js)
- [admin-dev/themes/new-theme/js/app/utils/serp/serp.vue](admin-dev/themes/new-theme/js/app/utils/serp/serp.vue)
- [admin-dev/themes/new-theme/js/pages/product/edit/index.ts](admin-dev/themes/new-theme/js/pages/product/edit/index.ts)
- [admin-dev/themes/new-theme/js/pages/product/edit/product-partial-updater.ts](admin-dev/themes/new-theme/js/pages/product/edit/product-partial-updater.ts)
- [admin-dev/themes/new-theme/js/pages/product/edit/product-type-switcher.ts](admin-dev/themes/new-theme/js/pages/product/edit/product-type-switcher.ts)
- [admin-dev/themes/new-theme/js/pages/product/product-event-map.ts](admin-dev/themes/new-theme/js/pages/product/product-event-map.ts)
- [admin-dev/themes/new-theme/js/pages/product/product-map.ts](admin-dev/themes/new-theme/js/pages/product/product-map.ts)
- [admin-dev/themes/new-theme/js/product-page/attributes.js](admin-dev/themes/new-theme/js/product-page/attributes.js)
- [admin-dev/themes/new-theme/js/product-page/category-tree.js](admin-dev/themes/new-theme/js/product-page/category-tree.js)
- [admin-dev/themes/new-theme/js/product-page/combination.js](admin-dev/themes/new-theme/js/product-page/combination.js)
- [admin-dev/themes/new-theme/js/product-page/index.js](admin-dev/themes/new-theme/js/product-page/index.js)
- [admin-dev/themes/new-theme/js/product-page/nested-categories.js](admin-dev/themes/new-theme/js/product-page/nested-categories.js)
- [admin-dev/themes/new-theme/js/product-page/product-bulk-combinations.js](admin-dev/themes/new-theme/js/product-page/product-bulk-combinations.js)
- [admin-dev/themes/new-theme/js/product-page/product-header.js](admin-dev/themes/new-theme/js/product-page/product-header.js)
- [admin-dev/themes/new-theme/scss/img/helper-card/content-background@3x.png](admin-dev/themes/new-theme/scss/img/helper-card/content-background@3x.png)
- [admin-dev/themes/new-theme/scss/pages/_cms_page.scss](admin-dev/themes/new-theme/scss/pages/_cms_page.scss)
- [admin-dev/themes/new-theme/scss/pages/product/_multi_shop_list.scss](admin-dev/themes/new-theme/scss/pages/product/_multi_shop_list.scss)
- [admin-dev/themes/new-theme/scss/pages/product/product_page.scss](admin-dev/themes/new-theme/scss/pages/product/product_page.scss)
- [js/admin/products.js](js/admin/products.js)
- [js/admin/tinymce_loader.js](js/admin/tinymce_loader.js)
- [js/tools.js](js/tools.js)
- [src/Adapter/Attachment/AbstractAttachmentHandler.php](src/Adapter/Attachment/AbstractAttachmentHandler.php)
- [src/Adapter/Attachment/AttachmentRepository.php](src/Adapter/Attachment/AttachmentRepository.php)
- [src/Adapter/Attachment/CommandHandler/AddAttachmentHandler.php](src/Adapter/Attachment/CommandHandler/AddAttachmentHandler.php)
- [src/Adapter/Attachment/CommandHandler/BulkDeleteAttachmentsHandler.php](src/Adapter/Attachment/CommandHandler/BulkDeleteAttachmentsHandler.php)
- [src/Adapter/Attachment/CommandHandler/DeleteAttachmentHandler.php](src/Adapter/Attachment/CommandHandler/DeleteAttachmentHandler.php)
- [src/Adapter/Attachment/CommandHandler/EditAttachmentHandler.php](src/Adapter/Attachment/CommandHandler/EditAttachmentHandler.php)
- [src/Adapter/Attachment/QueryHandler/GetAttachmentHandler.php](src/Adapter/Attachment/QueryHandler/GetAttachmentHandler.php)
- [src/Adapter/Attachment/QueryHandler/GetAttachmentInformationHandler.php](src/Adapter/Attachment/QueryHandler/GetAttachmentInformationHandler.php)
- [src/Adapter/Attachment/QueryHandler/SearchAttachmentHandler.php](src/Adapter/Attachment/QueryHandler/SearchAttachmentHandler.php)
- [src/Adapter/Currency/Repository/CurrencyRepository.php](src/Adapter/Currency/Repository/CurrencyRepository.php)
- [src/Adapter/File/Uploader/AttachmentFileUploader.php](src/Adapter/File/Uploader/AttachmentFileUploader.php)
- [src/Adapter/Product/AbstractProductSupplierHandler.php](src/Adapter/Product/AbstractProductSupplierHandler.php)
- [src/Adapter/Product/Combination/CommandHandler/RemoveAllCombinationImagesHandler.php](src/Adapter/Product/Combination/CommandHandler/RemoveAllCombinationImagesHandler.php)
- [src/Adapter/Product/Combination/CommandHandler/SetCombinationImagesHandler.php](src/Adapter/Product/Combination/CommandHandler/SetCombinationImagesHandler.php)
- [src/Adapter/Product/Combination/CommandHandler/UpdateCombinationStockAvailableHandler.php](src/Adapter/Product/Combination/CommandHandler/UpdateCombinationStockAvailableHandler.php)
- [src/Adapter/Product/Combination/Create/CombinationCreator.php](src/Adapter/Product/Combination/Create/CombinationCreator.php)
- [src/Adapter/Product/Combination/QueryHandler/GetCombinationForEditingHandler.php](src/Adapter/Product/Combination/QueryHandler/GetCombinationForEditingHandler.php)
- [src/Adapter/Product/Combination/QueryHandler/GetCombinationSuppliersHandler.php](src/Adapter/Product/Combination/QueryHandler/GetCombinationSuppliersHandler.php)
- [src/Adapter/Product/Combination/QueryHandler/GetEditableCombinationsListHandler.php](src/Adapter/Product/Combination/QueryHandler/GetEditableCombinationsListHandler.php)
- [src/Adapter/Product/Combination/Repository/CombinationRepository.php](src/Adapter/Product/Combination/Repository/CombinationRepository.php)
- [src/Adapter/Product/Combination/Update/CombinationDeleter.php](src/Adapter/Product/Combination/Update/CombinationDeleter.php)
- [src/Adapter/Product/Combination/Update/CombinationImagesUpdater.php](src/Adapter/Product/Combination/Update/CombinationImagesUpdater.php)
- [src/Adapter/Product/Combination/Update/CombinationStockProperties.php](src/Adapter/Product/Combination/Update/CombinationStockProperties.php)
- [src/Adapter/Product/Combination/Update/CombinationStockUpdater.php](src/Adapter/Product/Combination/Update/CombinationStockUpdater.php)
- [src/Adapter/Product/Combination/Update/DefaultCombinationUpdater.php](src/Adapter/Product/Combination/Update/DefaultCombinationUpdater.php)
- [src/Adapter/Product/Combination/Validate/CombinationValidator.php](src/Adapter/Product/Combination/Validate/CombinationValidator.php)
- [src/Adapter/Product/Grid/Data/Factory/ProductGridDataFactoryDecorator.php](src/Adapter/Product/Grid/Data/Factory/ProductGridDataFactoryDecorator.php)
- [src/Adapter/Product/Grid/Data/Factory/ProductShopsGridDataFactoryDecorator.php](src/Adapter/Product/Grid/Data/Factory/ProductShopsGridDataFactoryDecorator.php)
- [src/Adapter/Product/Image/CommandHandler/AddProductImageHandler.php](src/Adapter/Product/Image/CommandHandler/AddProductImageHandler.php)
- [src/Adapter/Product/Image/CommandHandler/UpdateProductImageHandler.php](src/Adapter/Product/Image/CommandHandler/UpdateProductImageHandler.php)
- [src/Adapter/Product/Image/ProductImagePathFactory.php](src/Adapter/Product/Image/ProductImagePathFactory.php)
- [src/Adapter/Product/Image/QueryHandler/GetProductImageHandler.php](src/Adapter/Product/Image/QueryHandler/GetProductImageHandler.php)
- [src/Adapter/Product/Image/QueryHandler/GetProductImagesHandler.php](src/Adapter/Product/Image/QueryHandler/GetProductImagesHandler.php)
- [src/Adapter/Product/Image/Repository/ProductImageRepository.php](src/Adapter/Product/Image/Repository/ProductImageRepository.php)
- [src/Adapter/Product/Image/Update/ProductImageUpdater.php](src/Adapter/Product/Image/Update/ProductImageUpdater.php)
- [src/Adapter/Product/Image/Uploader/ProductImageUploader.php](src/Adapter/Product/Image/Uploader/ProductImageUploader.php)
- [src/Adapter/Product/QueryHandler/GetProductSupplierOptionsHandler.php](src/Adapter/Product/QueryHandler/GetProductSupplierOptionsHandler.php)
- [src/Adapter/Product/Repository/ProductSupplierRepository.php](src/Adapter/Product/Repository/ProductSupplierRepository.php)
- [src/Adapter/Product/Stock/Update/ProductStockProperties.php](src/Adapter/Product/Stock/Update/ProductStockProperties.php)
- [src/Adapter/Product/Stock/Update/ProductStockUpdater.php](src/Adapter/Product/Stock/Update/ProductStockUpdater.php)
- [src/Adapter/Product/Update/ProductSupplierUpdater.php](src/Adapter/Product/Update/ProductSupplierUpdater.php)
- [src/Adapter/Product/Update/ProductTypeUpdater.php](src/Adapter/Product/Update/ProductTypeUpdater.php)
- [src/Adapter/Shop/Url/ProductPreviewProvider.php](src/Adapter/Shop/Url/ProductPreviewProvider.php)
- [src/Core/Domain/Attachment/AttachmentFileUploaderInterface.php](src/Core/Domain/Attachment/AttachmentFileUploaderInterface.php)
- [src/Core/Domain/Attachment/Command/AddAttachmentCommand.php](src/Core/Domain/Attachment/Command/AddAttachmentCommand.php)
- [src/Core/Domain/Attachment/Command/BulkDeleteAttachmentsCommand.php](src/Core/Domain/Attachment/Command/BulkDeleteAttachmentsCommand.php)
- [src/Core/Domain/Attachment/Command/DeleteAttachmentCommand.php](src/Core/Domain/Attachment/Command/DeleteAttachmentCommand.php)
- [src/Core/Domain/Attachment/Command/EditAttachmentCommand.php](src/Core/Domain/Attachment/Command/EditAttachmentCommand.php)
- [src/Core/Domain/Attachment/CommandHandler/AddAttachmentHandlerInterface.php](src/Core/Domain/Attachment/CommandHandler/AddAttachmentHandlerInterface.php)
- [src/Core/Domain/Attachment/CommandHandler/BulkDeleteAttachmentsHandlerInterface.php](src/Core/Domain/Attachment/CommandHandler/BulkDeleteAttachmentsHandlerInterface.php)
- [src/Core/Domain/Attachment/CommandHandler/EditAttachmentHandlerInterface.php](src/Core/Domain/Attachment/CommandHandler/EditAttachmentHandlerInterface.php)
- [src/Core/Domain/Attachment/Configuration/AttachmentConstraint.php](src/Core/Domain/Attachment/Configuration/AttachmentConstraint.php)
- [src/Core/Domain/Attachment/Exception/AttachmentConstraintException.php](src/Core/Domain/Attachment/Exception/AttachmentConstraintException.php)
- [src/Core/Domain/Attachment/Exception/AttachmentException.php](src/Core/Domain/Attachment/Exception/AttachmentException.php)
- [src/Core/Domain/Attachment/Exception/AttachmentNotFoundException.php](src/Core/Domain/Attachment/Exception/AttachmentNotFoundException.php)
- [src/Core/Domain/Attachment/Exception/BulkDeleteAttachmentsException.php](src/Core/Domain/Attachment/Exception/BulkDeleteAttachmentsException.php)
- [src/Core/Domain/Attachment/Exception/DeleteAttachmentException.php](src/Core/Domain/Attachment/Exception/DeleteAttachmentException.php)
- [src/Core/Domain/Attachment/Query/GetAttachment.php](src/Core/Domain/Attachment/Query/GetAttachment.php)
- [src/Core/Domain/Attachment/Query/GetAttachmentForEditing.php](src/Core/Domain/Attachment/Query/GetAttachmentForEditing.php)
- [src/Core/Domain/Attachment/Query/GetAttachmentInformation.php](src/Core/Domain/Attachment/Query/GetAttachmentInformation.php)
- [src/Core/Domain/Attachment/Query/SearchAttachment.php](src/Core/Domain/Attachment/Query/SearchAttachment.php)
- [src/Core/Domain/Attachment/QueryHandler/GetAttachmentHandlerInterface.php](src/Core/Domain/Attachment/QueryHandler/GetAttachmentHandlerInterface.php)
- [src/Core/Domain/Attachment/QueryHandler/GetAttachmentInformationHandlerInterface.php](src/Core/Domain/Attachment/QueryHandler/GetAttachmentInformationHandlerInterface.php)
- [src/Core/Domain/Attachment/QueryResult/Attachment.php](src/Core/Domain/Attachment/QueryResult/Attachment.php)
- [src/Core/Domain/Attachment/QueryResult/AttachmentInformation.php](src/Core/Domain/Attachment/QueryResult/AttachmentInformation.php)
- [src/Core/Domain/Attachment/QueryResult/EditableAttachment.php](src/Core/Domain/Attachment/QueryResult/EditableAttachment.php)
- [src/Core/Domain/Attachment/ValueObject/AttachmentId.php](src/Core/Domain/Attachment/ValueObject/AttachmentId.php)
- [src/Core/Domain/Product/Combination/Command/UpdateCombinationStockAvailableCommand.php](src/Core/Domain/Product/Combination/Command/UpdateCombinationStockAvailableCommand.php)
- [src/Core/Domain/Product/Combination/Exception/CombinationShopAssociationNotFoundException.php](src/Core/Domain/Product/Combination/Exception/CombinationShopAssociationNotFoundException.php)
- [src/Core/Domain/Product/Combination/Query/GetCombinationForEditing.php](src/Core/Domain/Product/Combination/Query/GetCombinationForEditing.php)
- [src/Core/Domain/Product/Combination/Query/GetEditableCombinationsList.php](src/Core/Domain/Product/Combination/Query/GetEditableCombinationsList.php)
- [src/Core/Domain/Product/Combination/QueryHandler/GetCombinationForEditingHandlerInterface.php](src/Core/Domain/Product/Combination/QueryHandler/GetCombinationForEditingHandlerInterface.php)
- [src/Core/Domain/Product/Combination/QueryHandler/GetCombinationSuppliersHandlerInterface.php](src/Core/Domain/Product/Combination/QueryHandler/GetCombinationSuppliersHandlerInterface.php)
- [src/Core/Domain/Product/Combination/QueryResult/CombinationDetails.php](src/Core/Domain/Product/Combination/QueryResult/CombinationDetails.php)
- [src/Core/Domain/Product/Combination/QueryResult/CombinationForEditing.php](src/Core/Domain/Product/Combination/QueryResult/CombinationForEditing.php)
- [src/Core/Domain/Product/Combination/QueryResult/CombinationPrices.php](src/Core/Domain/Product/Combination/QueryResult/CombinationPrices.php)
- [src/Core/Domain/Product/Combination/QueryResult/CombinationStock.php](src/Core/Domain/Product/Combination/QueryResult/CombinationStock.php)
- [src/Core/Domain/Product/Combination/QueryResult/EditableCombinationForListing.php](src/Core/Domain/Product/Combination/QueryResult/EditableCombinationForListing.php)
- [src/Core/Domain/Product/Exception/CannotBulkDeleteProductFromShopsException.php](src/Core/Domain/Product/Exception/CannotBulkDeleteProductFromShopsException.php)
- [src/Core/Domain/Product/Exception/InvalidProductTypeException.php](src/Core/Domain/Product/Exception/InvalidProductTypeException.php)
- [src/Core/Domain/Product/Exception/ProductShopAssociationNotFoundException.php](src/Core/Domain/Product/Exception/ProductShopAssociationNotFoundException.php)
- [src/Core/Domain/Product/Image/Command/AddProductImageCommand.php](src/Core/Domain/Product/Image/Command/AddProductImageCommand.php)
- [src/Core/Domain/Product/Image/Query/GetProductImage.php](src/Core/Domain/Product/Image/Query/GetProductImage.php)
- [src/Core/Domain/Product/Image/Query/GetProductImages.php](src/Core/Domain/Product/Image/Query/GetProductImages.php)
- [src/Core/Domain/Product/Image/QueryHandler/GetProductImagesHandlerInterface.php](src/Core/Domain/Product/Image/QueryHandler/GetProductImagesHandlerInterface.php)
- [src/Core/Domain/Product/Image/QueryResult/ProductImage.php](src/Core/Domain/Product/Image/QueryResult/ProductImage.php)
- [src/Core/Domain/Product/QueryResult/ProductStockInformation.php](src/Core/Domain/Product/QueryResult/ProductStockInformation.php)
- [src/Core/Domain/Product/Supplier/Exception/InvalidProductSupplierAssociationException.php](src/Core/Domain/Product/Supplier/Exception/InvalidProductSupplierAssociationException.php)
- [src/Core/Domain/Product/Supplier/Query/GetProductSupplierOptions.php](src/Core/Domain/Product/Supplier/Query/GetProductSupplierOptions.php)
- [src/Core/Domain/Product/Supplier/QueryHandler/GetProductSupplierOptionsHandlerInterface.php](src/Core/Domain/Product/Supplier/QueryHandler/GetProductSupplierOptionsHandlerInterface.php)
- [src/Core/Domain/Product/Supplier/QueryResult/ProductSupplierOptions.php](src/Core/Domain/Product/Supplier/QueryResult/ProductSupplierOptions.php)
- [src/Core/Form/ChoiceProvider/ProductImagesChoiceProvider.php](src/Core/Form/ChoiceProvider/ProductImagesChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/DataHandler/AttachmentFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/AttachmentFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ProductImageFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ProductImageFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/AttachmentFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/AttachmentFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProductImageFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProductImageFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/OptionProvider/ProductFormOptionsProvider.php](src/Core/Form/IdentifiableObject/OptionProvider/ProductFormOptionsProvider.php)
- [src/Core/Grid/Column/Type/Common/EmptyColumn.php](src/Core/Grid/Column/Type/Common/EmptyColumn.php)
- [src/Core/Grid/Column/Type/Product/ShopListColumn.php](src/Core/Grid/Column/Type/Product/ShopListColumn.php)
- [src/Core/Grid/Column/Type/Product/ShopNameColumn.php](src/Core/Grid/Column/Type/Product/ShopNameColumn.php)
- [src/Core/Grid/Data/Factory/AttachmentGridDataFactoryDecorator.php](src/Core/Grid/Data/Factory/AttachmentGridDataFactoryDecorator.php)
- [src/Core/Grid/Definition/Factory/AttachmentGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/AttachmentGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/ProductGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ProductGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/ProductShopsGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ProductShopsGridDefinitionFactory.php)
- [src/Core/Grid/Exception/InvalidFilterDataException.php](src/Core/Grid/Exception/InvalidFilterDataException.php)
- [src/Core/Grid/Query/Filter/DoctrineFilterApplicator.php](src/Core/Grid/Query/Filter/DoctrineFilterApplicator.php)
- [src/Core/Grid/Query/ProductCombinationQueryBuilder.php](src/Core/Grid/Query/ProductCombinationQueryBuilder.php)
- [src/Core/Grid/Query/ProductQueryBuilder.php](src/Core/Grid/Query/ProductQueryBuilder.php)
- [src/Core/Grid/Query/ProductShopsQueryBuilder.php](src/Core/Grid/Query/ProductShopsQueryBuilder.php)
- [src/Core/Search/Filters/AttachmentFilters.php](src/Core/Search/Filters/AttachmentFilters.php)
- [src/Core/Search/Filters/ProductFilters.php](src/Core/Search/Filters/ProductFilters.php)
- [src/Core/Util/File/FileSizeConverter.php](src/Core/Util/File/FileSizeConverter.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttachmentController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/AttachmentController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/CombinationController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/CombinationController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ImageController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ImageController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ProductController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ProductController.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Attachment/AttachmentType.php](src/PrestaShopBundle/Form/Admin/Sell/Attachment/AttachmentType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationItemType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationItemType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/EditProductFormType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/EditProductFormType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/FooterType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/FooterType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/HeaderType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/HeaderType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Image/ProductImageType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Image/ProductImageType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ButtonCollectionType.php](src/PrestaShopBundle/Form/Admin/Type/ButtonCollectionType.php)
- [src/PrestaShopBundle/Form/Admin/Type/CustomMoneyType.php](src/PrestaShopBundle/Form/Admin/Type/CustomMoneyType.php)
- [src/PrestaShopBundle/Form/Admin/Type/TextWithLengthCounterType.php](src/PrestaShopBundle/Form/Admin/Type/TextWithLengthCounterType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/attachment.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/attachment.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/attachment.yml](src/PrestaShopBundle/Resources/config/services/adapter/attachment.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_combination.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_combination.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_image.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_image.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_stock.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_stock.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_extension.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_extension.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_options_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_options_provider.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/empty.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/empty.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/shop_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/shop_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/shop_name.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/shop_name.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Attachment/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Attachment/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Blocks/footer.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Blocks/footer.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Blocks/header.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Blocks/header.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/empty_filters_state.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/empty_filters_state.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list_header.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list_header.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/combination_listing.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/combination_listing.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/header.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/header.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/bootstrap_4_horizontal_layout.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/bootstrap_4_horizontal_layout.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit_base.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/prestashop_ui_kit_base.html.twig)
- [tests/Integration/Adapter/Shop/Url/ProductPreviewProviderTest.php](tests/Integration/Adapter/Shop/Url/ProductPreviewProviderTest.php)
- [tests/Integration/Behaviour/Features/Context/Domain/AttachmentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/AttachmentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/AbstractCombinationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/AbstractCombinationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/CombinationListingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/CombinationListingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/GenerateCombinationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/GenerateCombinationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationStockFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationStockFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationSuppliersFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationSuppliersFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/ProductImageFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/ProductImageFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/ProductTypeFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/ProductTypeFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateAttachmentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateAttachmentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateProductSuppliersFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateProductSuppliersFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Attachment/attachment_management.feature](tests/Integration/Behaviour/Features/Scenario/Attachment/attachment_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Attachment/attachment_search.feature](tests/Integration/Behaviour/Features/Scenario/Attachment/attachment_search.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/combinations_listing.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/combinations_listing.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/generate_combinations.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/generate_combinations.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_details.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_details.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_prices.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_prices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_stock.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_stock.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_suppliers.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_suppliers.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Image/add_image.feature](tests/Integration/Behaviour/Features/Scenario/Product/Image/add_image.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Image/delete_image.feature](tests/Integration/Behaviour/Features/Scenario/Product/Image/delete_image.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/Image/update_image.feature](tests/Integration/Behaviour/Features/Scenario/Product/Image/update_image.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_attachments.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_attachments.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_product_type.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_product_type.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_suppliers.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_suppliers.feature)
- [tests/Unit/Adapter/Product/Image/ProductImagePathFactoryTest.php](tests/Unit/Adapter/Product/Image/ProductImagePathFactoryTest.php)
- [tests/Unit/Core/Form/ChoiceProvider/ProductImagesChoiceProviderTest.php](tests/Unit/Core/Form/ChoiceProvider/ProductImagesChoiceProviderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/OptionsProvider/ProductFormOptionsProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/OptionsProvider/ProductFormOptionsProviderTest.php)
- [tests/Unit/Core/Util/File/FileSizeConverterTest.php](tests/Unit/Core/Util/File/FileSizeConverterTest.php)

</details>



## Purpose and Scope

This page documents the product management interface in PrestaShop’s back office, covering the core Symfony form system, the rich JavaScript-driven UI behaviors, product combinations management, and the product listing grid. It elaborates the implementation details, data flow, and key functions/classes relevant to product administration.

For related domains, see the adjacent pages: 
- [3.1 Product Data Model and Services] for underlying domain logic, 
- [3.3 Stock and Inventory Management] for stock controls, and 
- [3.4 Product Display and Frontend Integration] for front office display.

---

## Architecture Overview

The Product Administration Interface is a complex integration of Symfony-based form rendering, domain-driven commands and queries, AJAX-supported combination management, and a fully-featured product listing via the Grid component. 

The data flow couples user interactions in the admin UI with Symfony controllers, form handlers, and domain commands, providing a clean separation of concerns.

### System Entity Mapping

This diagram bridges from the UI terminology to the key code entities managing products:

```mermaid
graph TD
    subgraph "UI / Natural Language"
        UI_List["Product List Grid"]
        UI_Edit["Product Edit Form"]
        UI_Comb["Combinations Tab"]
    end

    subgraph "Code Entity Space (Controller/Grid)"
        P_Controller["ProductController<br/>PrestaShopBundle\Controller\Admin\Sell\Catalog\Product\ProductController"]
        P_GridFactory["ProductGridDefinitionFactory<br/>PrestaShop\PrestaShop\Core\Grid\Definition\Factory\ProductGridDefinitionFactory"]
        P_QueryBuilder["ProductQueryBuilder<br/>PrestaShop\PrestaShop\Core\Grid\Query\ProductQueryBuilder"]
    end

    subgraph "Code Entity Space (Form System)"
        F_EditType["EditProductFormType<br/>PrestaShopBundle\Form\Admin\Sell\Product\EditProductFormType"]
        F_HeaderType["HeaderType<br/>PrestaShopBundle\Form\Admin\Sell\Product\HeaderType"]
        F_CombType["CombinationFormType<br/>PrestaShopBundle\Form\Admin\Sell\Product\Combination\CombinationFormType"]
    end

    UI_List --> P_Controller
    P_Controller --> P_GridFactory
    P_GridFactory --> P_QueryBuilder
    
    UI_Edit --> P_Controller
    P_Controller --> F_EditType
    F_EditType --> F_HeaderType
    F_EditType --> F_CombType
```

**Sources:**  
[src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ProductController.php:87-110](),  
[src/Core/Grid/Definition/Factory/ProductGridDefinitionFactory.php:53-107](),  
[src/Core/Grid/Query/ProductQueryBuilder.php:26-68]()

---

## Form System Components

### Core Form Structure

The product edit form is a composite Symfony form (`EditProductFormType`) encompassing many sub-forms. It integrates inputs like product name, pricing, shipping, combinations, stock, and more.

Key compositional sub-forms:

| Component      | Form Class                                               | Details                                               |
|----------------|----------------------------------------------------------|-------------------------------------------------------|
| Header         | `HeaderType`                                             | Manages product name, type, and activation status [HeaderType]() |
| Pricing        | `PricingType`                                            | Handles base prices, tax rules, unit pricing           |
| Combinations   | `CombinationFormType`                                    | Manages attribute combinations and variant generation  |
| Footer         | `FooterType`                                             | Contains save buttons, preview and other form actions |

Rendering is handled in the Symfony Twig template `edit.html.twig` which arranges the form and tabs in the admin interface.

### Service Configuration and Injection

Form services are registered and wired with dependencies in configuration files such as `form_type.yml`, binding contextual parameters like multistore status and default currency into form constructors.

**Sources:**  
[src/PrestaShopBundle/Form/Admin/Sell/Product/EditProductFormType.php]() (implied),  
[src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-43](),  
[src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/edit.html.twig:17-64]()

---

## JavaScript Architecture

The product admin interface is enhanced with a robust JavaScript layer to maintain a dynamic, user-friendly behavior for product creation and editing.

### Initialization and Module Coordination

The main JavaScript entry for the product form is `form.js` located at `admin-dev/themes/default/js/bundle/product/form.js`. On document ready, it initializes diverse submodules managing stock, pricing, features, images, custom fields, SEO, combinations, and more.

Key modules initialized:

- `displayFieldsManager`: Manages visibility of fields based on product type.
- `priceCalculation`: Validates and recalculates prices interactively.
- `stock`: Manages stock-related UI components.
- `combinations`: Manages combination variant editing and synchronization.

The following diagram captures main JS module interaction during form initialization:

```mermaid
graph TB
    "window.form.init()" --> "displayFieldsManager.init()"
    "window.form.init()" --> "priceCalculation.init()"
    "window.form.init()" --> "stock.init()"
    "window.form.init()" --> "combinations.init()"

    subgraph "Logic Modules"
        "displayFieldsManager"["displayFieldsManager<br/>admin-dev/themes/default/js/bundle/product/form.js"]
        "priceCalculation"["priceCalculation<br/>admin-dev/themes/default/js/bundle/product/form.js"]
        "combinations"["combinations<br/>admin-dev/themes/default/js/bundle/product/product-combinations.js"]
    end

    "displayFieldsManager" -- "Refreshes visibility on product type change" --> "form_step1_type_product"
    "priceCalculation" -- "Validates price fields on change" --> "money-type input"
    "combinations" -- "Manages combination row and form synchronization" --> "CombinationForms"
```

### Field Visibility Management

`displayFieldsManager` dynamically shows or hides form sections depending on the selected product type (Standard product, Pack, or Virtual product). This is critical to avoid exposing irrelevant fields.

- For **Virtual Products (type = 2)**: the `#virtual_product` section is shown, and tab navigation text changes to "Virtual product" [admin-dev/themes/default/js/bundle/product/form.js:165-171]().
- For **Packs (type = 1)**: pack stock inputs (`#pack_stock_type`, `#js_form_step1_inputPackItems`) are shown; combinations variations UI is hidden.
- For **Standard Products**: combinations variation selectors are visible, and virtual product fields are hidden.

### Event Handlers and UI Details

- TinyMCE editors for multi-language product descriptions are reset on language switch or tab change to ensure content refresh without focus loss.
- Tooltips and popovers are hidden on tab switches to avoid persistent UI clutter.
- Price inputs are normalized and truncated to 6 decimals on change to maintain valid numeric input.
- Shortcut dropdowns, such as tax rule selectors, are dynamically duplicated and synchronized between form fields.

**Sources:**  
[admin-dev/themes/default/js/bundle/product/form.js:6-54, 84-189]()

---

## Combinations Management

Product combinations (variants) are managed within a dedicated sub-interface combining server-rendered paginated lists and client-side dynamic interaction.

### Paginated List Rendering

On the backend, combinations are rendered using a Twig partial supporting pagination to avoid slow rendering on large sets [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list.html.twig:1-20]().

### AJAX Variant Generation

The user can generate new combinations dynamically by selecting attribute values. The attribute generator emits a serialized POST request upon generation to the combination controller, leveraging Symfony commands to perform creation.

This process is managed in the `combination.js` frontend script, which handles form serialization, AJAX POST, and updates UI upon generation success or failure [admin-dev/themes/new-theme/js/product-page/combination.js:185-195]().

### Real-time Synchronization of Combination Data

The JS module `product-combinations.js` manages synchronization of combination data inputs between the information table rows and detailed combination forms:

- When quantity or price inputs change in one place (row or form), the other updates instantly.
- Final prices, including ecotax, recompute immediately on price impact changes.

The dynamic behavior is illustrated in this sequence:

```mermaid
sequenceDiagram
    participant UI as "Combination Form Input"
    participant JS as "product-combinations.js"
    participant Row as "Combination Table Row"

    UI->>JS: keyup/change event on quantity or price input
    JS->>Row: update corresponding input field and recalculate final price
    Row->>JS: retrieve final price with tax rules applied
    JS->>Row: Update UI label with new final price and ecotax if present
```

**Sources:**  
[admin-dev/themes/default/js/bundle/product/product-combinations.js:60-87, 143-158](),  
[admin-dev/themes/new-theme/js/product-page/combination.js:185-195](),  
[src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list.html.twig:1-20]()

---

## Product Listing (Grid System)

The back office product list uses the PrestaShop Grid component, a reusable grid system handling data display, paging, filtering, sorting, and row/bulk actions.

### Grid Definition

`ProductGridDefinitionFactory` defines the product grid's columns, filters, and actions:

- Bulk select checkbox (`BulkActionColumn`)
- Columns for product ID (`id_product`), image, name (linked to editing route), reference, price, stock quantity, and toggles for status.
- Actions include editing, deleting, enabling/disabling products.

Example of key columns configuration excerpt:

| Column           | Code Entity & Key                                   | Description                            |
|------------------|----------------------------------------------------|------------------------------------|
| ID               | `DataColumn('id_product')`                         | Displays product id                  |
| Image            | `ImageColumn('image')`                             | Shows main product image             |
| Name             | `LinkColumn('name')`, route `admin_products_edit` | Click to edit product                |
| Reference        | `LinkColumn('reference')`                          | Product reference                   |
| Final Price      | `DataColumn('final_price_tax_excluded')`          | Price excluding tax                  |

### Query Builder

The SQL query for fetching product grid data is built by `ProductQueryBuilder`. It:

- Joins product tables (`product`, `product_shop`, `product_lang`, `category_lang`, `image`) to fetch relevant fields.
- Includes an expression for `final_price_tax_excluded` that adds the ecotax if enabled (`ps.price + ps.ecotax`).
- Adapts joins and data according to active shop context for multistore support (`addShopCondition()`).
- Includes filters on category, active status, and search.

**Sources:**  
[src/Core/Grid/Definition/Factory/ProductGridDefinitionFactory.php:128-230](),  
[src/Core/Grid/Query/ProductQueryBuilder.php:73-174]()

---

## Summary

PrestaShop's product administration interface is a highly modular and complex piece integrating Symfony Forms, dynamic JS modules, a performant grid system, and a clear domain-driven backend controller strategy. This interface allows for comprehensive product creation, editing, combination management, and listing within a professional-grade admin panel.

---

# File Sources

- `src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/ProductController.php:87-110`  
- `src/Core/Grid/Definition/Factory/ProductGridDefinitionFactory.php:53-107, 128-230`  
- `src/Core/Grid/Query/ProductQueryBuilder.php:26-68, 73-174`  
- `admin-dev/themes/default/js/bundle/product/form.js:6-54, 84-189`  
- `admin-dev/themes/default/js/bundle/product/product-combinations.js:60-87, 143-158`  
- `admin-dev/themes/new-theme/js/product-page/combination.js:185-195`  
- `src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/edit.html.twig:17-64`  
- `src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/paginated_list.html.twig:1-20`  
- `src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-43`

---

# Page: Stock and Inventory Management

# Stock and Inventory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php](src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php)
- [src/Adapter/Import/CsvFileOpener.php](src/Adapter/Import/CsvFileOpener.php)
- [src/Adapter/Import/Handler/ImportHandlerFinder.php](src/Adapter/Import/Handler/ImportHandlerFinder.php)
- [src/Adapter/Import/ImportDataFormatter.php](src/Adapter/Import/ImportDataFormatter.php)
- [src/Core/Domain/Product/Command/AddProductCommand.php](src/Core/Domain/Product/Command/AddProductCommand.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php)
- [src/Core/Import/File/FileOpenerInterface.php](src/Core/Import/File/FileOpenerInterface.php)
- [src/Core/Import/Handler/ImportHandlerFinderInterface.php](src/Core/Import/Handler/ImportHandlerFinderInterface.php)
- [src/PrestaShopBundle/Api/QueryParamsCollection.php](src/PrestaShopBundle/Api/QueryParamsCollection.php)
- [src/PrestaShopBundle/Api/QueryStockMovementParamsCollection.php](src/PrestaShopBundle/Api/QueryStockMovementParamsCollection.php)
- [src/PrestaShopBundle/Api/QueryStockParamsCollection.php](src/PrestaShopBundle/Api/QueryStockParamsCollection.php)
- [src/PrestaShopBundle/Api/QueryTranslationParamsCollection.php](src/PrestaShopBundle/Api/QueryTranslationParamsCollection.php)
- [src/PrestaShopBundle/Api/Stock/Movement.php](src/PrestaShopBundle/Api/Stock/Movement.php)
- [src/PrestaShopBundle/Api/Stock/MovementsCollection.php](src/PrestaShopBundle/Api/Stock/MovementsCollection.php)
- [src/PrestaShopBundle/Command/UpdateSchemaCommand.php](src/PrestaShopBundle/Command/UpdateSchemaCommand.php)
- [src/PrestaShopBundle/Component/CsvResponse.php](src/PrestaShopBundle/Component/CsvResponse.php)
- [src/PrestaShopBundle/Controller/Api/ApiController.php](src/PrestaShopBundle/Controller/Api/ApiController.php)
- [src/PrestaShopBundle/Controller/Api/StockController.php](src/PrestaShopBundle/Controller/Api/StockController.php)
- [src/PrestaShopBundle/Controller/Api/StockMovementController.php](src/PrestaShopBundle/Controller/Api/StockMovementController.php)
- [src/PrestaShopBundle/Entity/Repository/NormalizeFieldTrait.php](src/PrestaShopBundle/Entity/Repository/NormalizeFieldTrait.php)
- [src/PrestaShopBundle/Entity/Repository/StockManagementRepository.php](src/PrestaShopBundle/Entity/Repository/StockManagementRepository.php)
- [src/PrestaShopBundle/Entity/Repository/StockMovementRepository.php](src/PrestaShopBundle/Entity/Repository/StockMovementRepository.php)
- [src/PrestaShopBundle/Entity/Repository/StockRepository.php](src/PrestaShopBundle/Entity/Repository/StockRepository.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php](src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/form.yml](src/PrestaShopBundle/Resources/config/services/adapter/form.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig)
- [src/PrestaShopBundle/Service/Command/AbstractCommand.php](src/PrestaShopBundle/Service/Command/AbstractCommand.php)
- [src/PrestaShopBundle/Translation/Api/AbstractApi.php](src/PrestaShopBundle/Translation/Api/AbstractApi.php)
- [src/PrestaShopBundle/Translation/Api/StockApi.php](src/PrestaShopBundle/Translation/Api/StockApi.php)
- [tests/Integration/Adapter/SqlManager/QueryHandler/GetSqlRequestExecutionResultHandlerTest.php](tests/Integration/Adapter/SqlManager/QueryHandler/GetSqlRequestExecutionResultHandlerTest.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature)
- [tests/Integration/Classes/GetFrontFeaturesStaticTest.php](tests/Integration/Classes/GetFrontFeaturesStaticTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Api/ApiTestCase.php](tests/Integration/PrestaShopBundle/Controller/Api/ApiTestCase.php)
- [tests/Integration/PrestaShopBundle/Controller/Api/I18nControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Api/I18nControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Api/StockManagementControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Api/StockManagementControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Api/TranslationControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Api/TranslationControllerTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php)
- [tests/Unit/PrestaShopBundle/Api/QueryParamsCollectionTest.php](tests/Unit/PrestaShopBundle/Api/QueryParamsCollectionTest.php)
- [tests/Unit/PrestaShopBundle/Command/UpdateSchemaCommandTest.php](tests/Unit/PrestaShopBundle/Command/UpdateSchemaCommandTest.php)

</details>



## Purpose and Scope

This document explains PrestaShop's stock and inventory management system, which tracks product availability, manages stock quantities, records stock movements, and handles out-of-stock behaviors. The system supports both simple products and products with combinations (variants), with multi-shop stock tracking capabilities.

For product data model information, see **3.1 Product Data Model and Services**. For order processing that affects stock, see **4.2 Order Creation and Payment Validation**.

---

## Core Stock Architecture

PrestaShop's stock management separates stock data from the core `Product` entity. Stock quantities are managed through the `StockAvailable` system, providing shop-specific and combination-specific tracking.

### Stock Data Model

```mermaid
graph TB
    Product["Product<br/>(ps_product)"]
    ProductShop["Product Shop Data<br/>(ps_product_shop)"]
    StockAvailable["StockAvailable<br/>(ps_stock_available)"]
    Combination["Combination<br/>(ps_product_attribute)"]
    
    Product -->|"has base properties"| ProductShop
    Product -->|"minimal_quantity<br/>low_stock_threshold<br/>low_stock_alert"| StockConfig["Stock Configuration"]
    
    StockAvailable -->|"id_product"| Product
    StockAvailable -->|"id_product_attribute"| Combination
    StockAvailable -->|"id_shop"| Shop["Shop"]
    StockAvailable -->|"quantity<br/>out_of_stock<br/>location"| StockData["Stock Data"]
    
    Product -.->|"deprecated: quantity"| LegacyQty["Legacy Quantity"]
    Product -.->|"deprecated: location"| LegacyLoc["Legacy Location"]
```

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:149-151](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:218-219]()

### StockAvailable Entity

The `StockAvailable` class is the primary entity for stock tracking. Each record represents stock for a specific product (or combination) in a specific shop.

**Key Fields:**
- `id_product`: Product identifier.
- `id_product_attribute`: Combination identifier (0 for simple products).
- `id_shop`: Shop identifier for multi-shop stock.
- `id_shop_group`: Shop group identifier.
- `quantity`: Available stock quantity.
- `out_of_stock`: Behavior when product is out of stock (see `OutOfStockType`).
- `location`: Physical warehouse location.

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:149-151]()

### Deprecated Product Stock Properties

The `Product` class contains several deprecated stock-related properties that remain for backward compatibility but are superseded by `StockAvailable`:

- `quantity`: Deprecated since 1.7.8.
- `location`: Deprecated since 1.7.8.

---

## Stock Availability Configuration

### Product-Level Stock Settings

Products have configuration options that control stock behavior and alerts:

| Property | Type | Purpose |
|----------|------|---------|
| `minimal_quantity` | int | Minimum quantity required to add to cart. |
| `low_stock_threshold` | int\|null | Quantity threshold for mail alerts. |
| `low_stock_alert` | bool | Whether the low stock mail alert is activated. |
| `available_now` | string[] | Text shown when product is in stock (multilang). |
| `available_later` | string[] | Text shown when out of stock but orderable (multilang). |

These settings are extracted by `ProductFormDataProvider` when preparing data for the product form [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:118]().

**Sources:** [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:118](), [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:390-400]()

### Out of Stock Behavior

The behavior when quantity reaches zero is governed by `OutOfStockType`:
- `OUT_OF_STOCK_DENIED` (0): Deny orders.
- `OUT_OF_STOCK_AVAILABLE` (1): Allow orders.
- `OUT_OF_STOCK_DEFAULT` (2): Use global shop configuration.

This is managed through the `out_of_stock_type` field in the product and combination forms [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:128-129](), [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php:110]().

**Sources:** [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:128-129](), [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php:110]()

---

## Stock Movements

Stock movements track all changes to product quantities, providing an audit trail.

### Data Structure and Flow

```mermaid
graph LR
    PaymentModule["PaymentModule<br/>validateOrder()"]
    AdminImport["AdminImportController<br/>Product/Combination Import"]
    StockMvt["StockMvt<br/>(ps_stock_mvt)"]
    StockManagerCore["StockManagerCore<br/>(Core/Stock/StockManager)"]
    StockRepository["StockRepository<br/>(PrestaShopBundle/Entity/Repository)"]

    PaymentModule -->|"decrements"| StockManagerCore
    AdminImport -->|"updates quantity"| StockManagerCore
    StockRepository -->|"updates quantity"| StockManagerCore
    StockManagerCore -->|"records"| StockMvt
```

The `StockManagerCore` class is responsible for updating quantities and recording stock movements [src/PrestaShopBundle/Entity/Repository/StockRepository.php:109-118](). The `StockRepository` uses this core service for bulk and individual stock updates [src/PrestaShopBundle/Entity/Repository/StockRepository.php:83-87](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:98-127]().

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:83-87](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:98-127](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:109-118]()

### Stock Movement Data Provider

The `ProductFormDataProvider` and `CombinationFormDataProvider` can retrieve stock movement history for display in the administration interface.
- `ProductFormDataProvider` uses `GetProductStockMovements` query [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:30]().
- `CombinationFormDataProvider` uses `GetCombinationStockMovements` query [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php:20]().

**Sources:** [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:30](), [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php:20]()

---

## Pack Stock Management

PrestaShop supports packs (bundles). Pack stock management determines how pack availability relates to the stock of its components.

### Pack Stock Types

The `pack_stock_type` field uses the `PackStockType` value object:

| Type | Strategy |
|------|----------|
| `STOCK_TYPE_DEFAULT` | Use global `PS_PACK_STOCK_TYPE` configuration. |
| `STOCK_TYPE_PRODUCTS_ONLY` | Decrement only packed product stock. |
| `STOCK_TYPE_PACK_ONLY` | Decrement only pack stock. |
| `STOCK_TYPE_BOTH` | Decrement both pack and component stock. |

**Sources:** [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php:30]()

---

## Multi-Shop Stock Management

In multi-shop configurations, stock can be managed independently or shared across shops depending on shop group settings.

### Shop Association Logic

The `StockAvailable` entity is associated with shops via the `id_shop` field. The system identifies this association in the `Shop` class initialization.
The `StockRepository` retrieves the contextual shop ID for stock operations [src/PrestaShopBundle/Entity/Repository/StockRepository.php:179]().

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:179]()

### Configuration for Stock Management

The `PS_STOCK_MANAGEMENT` configuration flag determines if stock management is enabled globally. This is injected into form types via the Symfony service container [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:23]().

**Sources:** [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:23]()

---

## Database Schema

### Key Inventory Tables

| Table | Purpose |
|-------|---------|
| `PREFIX_stock_available` | Current stock levels per product/combination and shop. |
| `PREFIX_product` | Base product definitions including `minimal_quantity`. |
| `PREFIX_product_attribute` | Combination definitions and their specific references/codes. |
| `PREFIX_warehouse` | Physical storage locations (Advanced Stock Management). |
| `PREFIX_stock_mvt` | Records of all stock movements. |

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:149-151](), [src/PrestaShopBundle/Entity/Repository/StockMovementRepository.php:10-10]()

---

## Import and Mass Updates

Stock can be updated in bulk via the `AdminImportController`.

- **Products Import:** Allows updating `minimal_quantity`, `low_stock_threshold`, and `low_stock_alert`.
- **Combinations Import:** Supports updating `quantity`, `minimal_quantity`, `low_stock_threshold`, and `location`.

The `StockRepository` provides `bulkUpdateStock` and `updateStock` methods for programmatic updates [src/PrestaShopBundle/Entity/Repository/StockRepository.php:83-87](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:98-127](). The import process uses validators like `isUnsignedInt` to ensure data integrity during inventory synchronization.

**Sources:** [src/PrestaShopBundle/Entity/Repository/StockRepository.php:83-87](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:98-127]()

---

## Summary of Implementation Entities

```mermaid
classDiagram
    class Product {
        +int minimal_quantity
        +int low_stock_threshold
        +bool low_stock_alert
        +string reference
    }
    class StockAvailable {
        +int id_product
        +int id_product_attribute
        +int id_shop
        +int quantity
        +int out_of_stock
    }
    class Pack {
        +int pack_stock_type
    }
    class StockManagerCore {
        +updateQuantity()
    }
    class StockRepository {
        +bulkUpdateStock()
        +updateStock()
        +getData()
    }
    class ProductFormDataProvider {
        +extractStockData()
    }
    class CombinationFormDataProvider {
        +extractStockData()
    }
    
    Product "1" -- "0..*" StockAvailable : tracked by
    Pack --|> Product : is a
    StockManagerCore ..> StockAvailable : manipulates
    StockRepository ..> StockManagerCore : uses
    ProductFormDataProvider ..> StockAvailable : retrieves data from
    CombinationFormDataProvider ..> StockAvailable : retrieves data from
```

**Sources:** [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:118](), [src/PrestaShop/PrestaShop/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php:110](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:83-87](), [src/PrestaShopBundle/Entity/Repository/StockRepository.php:98-127]()

---

# Page: Product Display and Frontend Integration

# Product Display and Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/ImageManager.php](classes/ImageManager.php)
- [classes/Smarty/TemplateFinder.php](classes/Smarty/TemplateFinder.php)
- [controllers/front/CmsController.php](controllers/front/CmsController.php)
- [controllers/front/PageNotFoundController.php](controllers/front/PageNotFoundController.php)
- [controllers/front/listing/BestSalesController.php](controllers/front/listing/BestSalesController.php)
- [controllers/front/listing/CategoryController.php](controllers/front/listing/CategoryController.php)
- [controllers/front/listing/ManufacturerController.php](controllers/front/listing/ManufacturerController.php)
- [controllers/front/listing/NewProductsController.php](controllers/front/listing/NewProductsController.php)
- [controllers/front/listing/PricesDropController.php](controllers/front/listing/PricesDropController.php)
- [controllers/front/listing/SearchController.php](controllers/front/listing/SearchController.php)
- [controllers/front/listing/SupplierController.php](controllers/front/listing/SupplierController.php)
- [install-dev/data/xml/category.xml](install-dev/data/xml/category.xml)
- [install-dev/fixtures/fashion/data/category.xml](install-dev/fixtures/fashion/data/category.xml)
- [src/Adapter/Category/CommandHandler/AbstractEditCategoryHandler.php](src/Adapter/Category/CommandHandler/AbstractEditCategoryHandler.php)
- [src/Adapter/Image/ImageGenerator.php](src/Adapter/Image/ImageGenerator.php)
- [src/Adapter/Image/ImageRetriever.php](src/Adapter/Image/ImageRetriever.php)
- [src/Adapter/Image/ImageValidator.php](src/Adapter/Image/ImageValidator.php)
- [src/Adapter/Image/ProductImageFileValidator.php](src/Adapter/Image/ProductImageFileValidator.php)
- [src/Adapter/Image/Uploader/AbstractImageUploader.php](src/Adapter/Image/Uploader/AbstractImageUploader.php)
- [src/Adapter/Image/Uploader/CategoryCoverImageUploader.php](src/Adapter/Image/Uploader/CategoryCoverImageUploader.php)
- [src/Adapter/Image/Uploader/CategoryThumbnailImageUploader.php](src/Adapter/Image/Uploader/CategoryThumbnailImageUploader.php)
- [src/Adapter/Image/Uploader/ManufacturerImageUploader.php](src/Adapter/Image/Uploader/ManufacturerImageUploader.php)
- [src/Adapter/Manufacturer/CommandHandler/DeleteManufacturerLogoImageHandler.php](src/Adapter/Manufacturer/CommandHandler/DeleteManufacturerLogoImageHandler.php)
- [src/Adapter/Presenter/AbstractLazyArray.php](src/Adapter/Presenter/AbstractLazyArray.php)
- [src/Adapter/Presenter/Cart/CartLazyArray.php](src/Adapter/Presenter/Cart/CartLazyArray.php)
- [src/Adapter/Presenter/Cart/CartPresenter.php](src/Adapter/Presenter/Cart/CartPresenter.php)
- [src/Adapter/Presenter/Category/CategoryLazyArray.php](src/Adapter/Presenter/Category/CategoryLazyArray.php)
- [src/Adapter/Presenter/Category/CategoryPresenter.php](src/Adapter/Presenter/Category/CategoryPresenter.php)
- [src/Adapter/Presenter/Manufacturer/ManufacturerLazyArray.php](src/Adapter/Presenter/Manufacturer/ManufacturerLazyArray.php)
- [src/Adapter/Presenter/Manufacturer/ManufacturerPresenter.php](src/Adapter/Presenter/Manufacturer/ManufacturerPresenter.php)
- [src/Adapter/Presenter/Module/ModulePresenter.php](src/Adapter/Presenter/Module/ModulePresenter.php)
- [src/Adapter/Presenter/Order/OrderDetailLazyArray.php](src/Adapter/Presenter/Order/OrderDetailLazyArray.php)
- [src/Adapter/Presenter/Order/OrderLazyArray.php](src/Adapter/Presenter/Order/OrderLazyArray.php)
- [src/Adapter/Presenter/Order/OrderPresenter.php](src/Adapter/Presenter/Order/OrderPresenter.php)
- [src/Adapter/Presenter/Order/OrderReturnLazyArray.php](src/Adapter/Presenter/Order/OrderReturnLazyArray.php)
- [src/Adapter/Presenter/Order/OrderReturnPresenter.php](src/Adapter/Presenter/Order/OrderReturnPresenter.php)
- [src/Adapter/Presenter/Order/OrderSubtotalLazyArray.php](src/Adapter/Presenter/Order/OrderSubtotalLazyArray.php)
- [src/Adapter/Presenter/Product/ProductLazyArray.php](src/Adapter/Presenter/Product/ProductLazyArray.php)
- [src/Adapter/Presenter/Product/ProductListingLazyArray.php](src/Adapter/Presenter/Product/ProductListingLazyArray.php)
- [src/Adapter/Presenter/Product/ProductListingPresenter.php](src/Adapter/Presenter/Product/ProductListingPresenter.php)
- [src/Adapter/Presenter/Product/ProductPresenter.php](src/Adapter/Presenter/Product/ProductPresenter.php)
- [src/Adapter/Presenter/Store/StoreLazyArray.php](src/Adapter/Presenter/Store/StoreLazyArray.php)
- [src/Adapter/Presenter/Store/StorePresenter.php](src/Adapter/Presenter/Store/StorePresenter.php)
- [src/Adapter/Presenter/Supplier/SupplierLazyArray.php](src/Adapter/Presenter/Supplier/SupplierLazyArray.php)
- [src/Adapter/Presenter/Supplier/SupplierPresenter.php](src/Adapter/Presenter/Supplier/SupplierPresenter.php)
- [src/Adapter/Product/Image/Validate/ProductImageValidator.php](src/Adapter/Product/Image/Validate/ProductImageValidator.php)
- [src/Core/Domain/Category/ValueObject/RedirectType.php](src/Core/Domain/Category/ValueObject/RedirectType.php)
- [src/Core/Domain/Product/Image/Exception/CannotUpdateProductImageException.php](src/Core/Domain/Product/Image/Exception/CannotUpdateProductImageException.php)
- [src/Core/Domain/Product/Image/Exception/ProductImageConstraintException.php](src/Core/Domain/Product/Image/Exception/ProductImageConstraintException.php)
- [src/Core/Domain/Product/Image/Exception/ProductImageException.php](src/Core/Domain/Product/Image/Exception/ProductImageException.php)
- [src/Core/Domain/Product/Image/ValueObject/ImageId.php](src/Core/Domain/Product/Image/ValueObject/ImageId.php)
- [src/Core/Image/Uploader/Exception/ImageFileNotFoundException.php](src/Core/Image/Uploader/Exception/ImageFileNotFoundException.php)
- [src/Core/Image/Uploader/Exception/ImageUploadException.php](src/Core/Image/Uploader/Exception/ImageUploadException.php)
- [src/Core/Image/Uploader/Exception/MemoryLimitException.php](src/Core/Image/Uploader/Exception/MemoryLimitException.php)
- [src/Core/Image/Uploader/Exception/UploadedImageConstraintException.php](src/Core/Image/Uploader/Exception/UploadedImageConstraintException.php)
- [src/Core/Image/Uploader/Exception/UploadedImageSizeException.php](src/Core/Image/Uploader/Exception/UploadedImageSizeException.php)
- [src/Core/Shop/LogoUploader.php](src/Core/Shop/LogoUploader.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Category/EventListener/RedirectOptionListener.php](src/PrestaShopBundle/Form/Admin/Sell/Category/EventListener/RedirectOptionListener.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Category/SEO/RedirectOptionType.php](src/PrestaShopBundle/Form/Admin/Sell/Category/SEO/RedirectOptionType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/image.yml](src/PrestaShopBundle/Resources/config/services/adapter/image.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_position_definition_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_position_definition_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/shop.yml](src/PrestaShopBundle/Resources/config/services/core/shop.yml)
- [tests/Integration/Adapter/Presenter/Product/ProductLazyArrayTest.php](tests/Integration/Adapter/Presenter/Product/ProductLazyArrayTest.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ShopFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ShopFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Shop/shop.feature](tests/Integration/Behaviour/Features/Scenario/Shop/shop.feature)
- [tests/Integration/Classes/Controller/EmptyBreadcrumbPagesTest.php](tests/Integration/Classes/Controller/EmptyBreadcrumbPagesTest.php)
- [tests/Resources/DummyFileUploader.php](tests/Resources/DummyFileUploader.php)
- [tests/Resources/ResourceResetter.php](tests/Resources/ResourceResetter.php)
- [tests/Resources/assets/new_logo.jpg](tests/Resources/assets/new_logo.jpg)
- [tests/Resources/config/services.yml](tests/Resources/config/services.yml)
- [tests/Resources/dummyFile/test_text_file.txt](tests/Resources/dummyFile/test_text_file.txt)
- [tests/Unit/Adapter/Image/ImageValidatorTest.php](tests/Unit/Adapter/Image/ImageValidatorTest.php)
- [tests/Unit/Adapter/Image/ProductImageFileValidatorTest.php](tests/Unit/Adapter/Image/ProductImageFileValidatorTest.php)
- [tests/Unit/Adapter/Presenter/DummyLog.php](tests/Unit/Adapter/Presenter/DummyLog.php)
- [tests/Unit/Adapter/Presenter/LazyArrayImplementation.php](tests/Unit/Adapter/Presenter/LazyArrayImplementation.php)
- [tests/Unit/Adapter/Presenter/LazyArrayTest.php](tests/Unit/Adapter/Presenter/LazyArrayTest.php)

</details>



This document covers how products are displayed and presented on the PrestaShop frontend, including URL generation, page rendering, pricing display, variant selection, and interactive features.

## Product Page and Listing Architecture

PrestaShop uses a hierarchical controller system to manage product displays. Individual product pages are handled by `ProductController`, while listing pages (categories, brands, search) inherit from `ProductListingFrontController`.

### Product Listing Pipeline
The `ProductListingFrontController` provides a standardized way to search for and display products across different listing types.

```mermaid
graph TD
    A["Controller::initContent()"] --> B["doProductSearch()"]
    B --> C["getProductSearchQuery()"]
    B --> D["getDefaultProductSearchProvider()"]
    B --> E["SearchProvider::runQuery()"]
    E --> F["ProductSearchResult"]
    F --> G["prepareTemporaryResult()"]
    G --> H["render()"]
    
    subgraph "Implementation Classes"
        C1["CategoryController"]
        C2["ManufacturerController"]
        C3["SearchController"]
    end
    
    C1 -.-> C
    C2 -.-> C
    C3 -.-> C
```

**Category Page Initialization**
The `CategoryControllerCore` handles category-specific logic, including redirections for inactive categories and access control.

*   **Access Validation**: Checks if the customer belongs to a group allowed to view the category [controllers/front/listing/CategoryController.php:131-138]().
*   **Redirection**: If a category is inactive, it follows the `redirect_type` (301, 302, 404, or 410) [controllers/front/listing/CategoryController.php:97-124]().
*   **Data Assignment**: Assigns the category object and subcategories to Smarty [controllers/front/listing/CategoryController.php:143-146]().

Sources: [controllers/front/listing/CategoryController.php:61-147](), [controllers/front/listing/ManufacturerController.php:51-68]()

## Product Presentation Layer

PrestaShop uses a dedicated presentation layer to transform raw database results into display-ready structures. This is primarily handled by "Presenters" and "LazyArrays".

### ProductLazyArray
The `ProductLazyArray` class is the core data structure passed to frontend templates. It uses the `AbstractLazyArray` pattern to defer expensive calculations until the data is actually requested in the template.

| Feature | Implementation Detail |
| :--- | :--- |
| **Images** | Automatically retrieved via `ImageRetriever` during construction [src/Adapter/Presenter/Product/ProductLazyArray.php:124](). |
| **Pricing** | Includes tax-calculated prices and specific price reductions [src/Adapter/Presenter/Product/ProductLazyArray.php:127](). |
| **Availability** | Computes messages like "In Stock" or "Backorder" based on stock levels and configuration [src/Adapter/Presenter/Product/ProductLazyArray.php:130](). |
| **URLs** | Generates canonical and add-to-cart URLs using the `Link` service [src/Adapter/Presenter/Product/ProductLazyArray.php:216-255](). |

### Data Flow to Template
The following diagram illustrates how system entities are transformed into the `product` variable used in `product.tpl`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DB[("Database Record")]
        PA["ProductAssembler"]
        PP["ProductPresenter"]
        PLA["ProductLazyArray"]
    end

    subgraph "Natural Language Space"
        TPL["Smarty Template Variable: $product"]
    end

    DB --> PA
    PA --> PP
    PP --> PLA
    PLA --> TPL
    
    PLA -- "Lazy Property" --> IR["ImageRetriever::getAllProductImages()"]
    PLA -- "Lazy Property" --> PF["PriceFormatter::format()"]
```

Sources: [src/Adapter/Presenter/Product/ProductLazyArray.php:94-131](), [src/Adapter/Presenter/Cart/CartProductPresenter.php:43-53]()

### Image Management
The `ImageManagerCore` class provides functionalities for image manipulation, including resizing, cropping, and generating thumbnails. It also handles memory limit checks for image processing [classes/ImageManager.php:14-147]().

The `ImageRetriever` class is responsible for fetching and preparing image URLs for various entities like products, categories, manufacturers, and suppliers. It uses the `Link` service to generate image links and `ImageManager` for thumbnail generation [src/Adapter/Image/ImageRetriever.php:29-39]().

```mermaid
graph TD
    A[("Image File")] --> B["ImageManager::resize()"]
    B --> C["ImageManager::thumbnail()"]
    C --> D["ImageManager::getThumbnailPath()"]
    D --> E["ImageRetriever::getImage()"]
    E --> F["ProductLazyArray::fillImages()"]
    F --> G["Frontend Display"]

    subgraph "Image Types"
        IT1["Product Images"]
        IT2["Category Images"]
        IT3["Manufacturer Logos"]
        IT4["Supplier Logos"]
        IT5["Store Images"]
    end

    E -- "Handles" --> IT1
    E -- "Handles" --> IT2
    E -- "Handles" --> IT3
    E -- "Handles" --> IT4
    E -- "Handles" --> IT5
```
Sources: [classes/ImageManager.php:14-191](), [src/Adapter/Image/ImageRetriever.php:29-198](), [src/Adapter/Presenter/Product/ProductLazyArray.php:124]()

## Frontend Interactions (JavaScript)

PrestaShop's frontend interactivity is driven by a core set of JavaScript modules that handle AJAX refreshes for prices, combinations, and cart actions.

### Dynamic Product Updates
When a user selects a different combination (e.g., Size: Large), the `product.js` script triggers an AJAX request to refresh the page components without a full reload.

```mermaid
graph TD
    A["User changes variant/quantity"] --> B["product.js: updateProduct()"]
    B --> C["AJAX POST /product-url?action=refresh"]
    C --> D["ProductController::displayAjaxRefresh()"]
    D --> E["JSON Response (HTML fragments)"]
    E --> F["DOM Update"]

    subgraph "Updated Fragments"
        F1[".product-prices"]
        F2[".product-variants"]
        F3[".product-cover-thumbnails"]
        F4[".product-availability"]
    end
    
    F --> F1
    F --> F2
    F --> F3
    F --> F4
```

*   **Debouncing**: Quantity changes are debounced by 750ms to prevent flooding the server with requests [themes/_core/js/product.js:150-154]().
*   **Request Aborting**: If a new selection is made while a request is pending, the previous request is aborted [themes/_core/js/product.js:176-180]().

Sources: [themes/_core/js/product.js:100-235](), [themes/_core/js/theme.js:1-20]()

### Cart and Checkout Integration
The frontend cart logic manages adding products to the cart and updating the cart summary dynamically.

*   **Add to Cart**: Intercepts the form submission, validates minimal quantity, and performs a POST request to the cart URL [themes/_core/js/cart.js:77-123]().
*   **Cart Refresh**: Upon a successful `updateCart` event, the UI refreshes totals, vouchers, and product lines [themes/_core/js/cart.js:10-73]().
*   **Checkout Validation**: Before finalizing an order, the system performs a final check to ensure products are still orderable [themes/_core/js/checkout-payment.js:153-156]().

The `CartLazyArray` class presents the cart data, including products, totals, subtotals, and vouchers. It uses `CartPresenter` to add customized data to products [src/Adapter/Presenter/Cart/CartLazyArray.php:75-100](). The `OrderLazyArray` class presents order details, including products, totals, and shipping information, leveraging `CartPresenter` for product presentation [src/Adapter/Presenter/Order/OrderLazyArray.php:74-86]().

Sources: [themes/_core/js/cart.js:9-194](), [themes/_core/js/checkout-payment.js:143-166](), [src/Adapter/Presenter/Cart/CartLazyArray.php:92-121](), [src/Adapter/Presenter/Order/OrderLazyArray.php:74-86]()

## CMS and Static Content
Static pages and categories are handled by the `CmsController`.

*   **Page vs Category**: The controller determines if the request is for a single CMS page or a CMS category [controllers/front/CmsController.php:46-50]().
*   **Hooks**: CMS content can be filtered by modules using the `filterCmsContent` and `filterCmsCategoryContent` hooks [controllers/front/CmsController.php:94-103](), [controllers/front/CmsController.php:124-133]().
*   **SSL Enforcement**: Specific CMS pages (like terms and conditions) can be forced to SSL if required [controllers/front/CmsController.php:52-55]().

Sources: [controllers/front/CmsController.php:44-145]()

---

# Page: Pricing Architecture

# Pricing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/components/auto-complete-search.ts](admin-dev/themes/new-theme/js/components/auto-complete-search.ts)
- [admin-dev/themes/new-theme/js/components/entity-search-input.ts](admin-dev/themes/new-theme/js/components/entity-search-input.ts)
- [admin-dev/themes/new-theme/js/components/form/date-range.ts](admin-dev/themes/new-theme/js/components/form/date-range.ts)
- [admin-dev/themes/new-theme/js/pages/cart-rule/cart-rule-event-map.ts](admin-dev/themes/new-theme/js/pages/cart-rule/cart-rule-event-map.ts)
- [admin-dev/themes/new-theme/scss/components/_entity_search.scss](admin-dev/themes/new-theme/scss/components/_entity_search.scss)
- [admin-dev/themes/new-theme/scss/components/_twitter_typeahead.scss](admin-dev/themes/new-theme/scss/components/_twitter_typeahead.scss)
- [admin-dev/themes/new-theme/scss/pages/_product_preferences.scss](admin-dev/themes/new-theme/scss/pages/_product_preferences.scss)
- [classes/AttributeGroup.php](classes/AttributeGroup.php)
- [classes/Combination.php](classes/Combination.php)
- [classes/SpecificPrice.php](classes/SpecificPrice.php)
- [classes/SpecificPriceRule.php](classes/SpecificPriceRule.php)
- [controllers/admin/AdminSpecificPriceRuleController.php](controllers/admin/AdminSpecificPriceRuleController.php)
- [src/Adapter/CatalogPriceRule/AbstractCatalogPriceRuleHandler.php](src/Adapter/CatalogPriceRule/AbstractCatalogPriceRuleHandler.php)
- [src/Adapter/CatalogPriceRule/CommandHandler/BulkDeleteCatalogPriceRuleHandler.php](src/Adapter/CatalogPriceRule/CommandHandler/BulkDeleteCatalogPriceRuleHandler.php)
- [src/Adapter/CatalogPriceRule/CommandHandler/DeleteCatalogPriceRuleHandler.php](src/Adapter/CatalogPriceRule/CommandHandler/DeleteCatalogPriceRuleHandler.php)
- [src/Adapter/CatalogPriceRule/QueryHandler/GetCatalogPriceRuleListForProductHandler.php](src/Adapter/CatalogPriceRule/QueryHandler/GetCatalogPriceRuleListForProductHandler.php)
- [src/Adapter/CatalogPriceRule/Repository/CatalogPriceRuleRepository.php](src/Adapter/CatalogPriceRule/Repository/CatalogPriceRuleRepository.php)
- [src/Adapter/Product/SpecificPrice/QueryHandler/GetSpecificPriceForEditingHandler.php](src/Adapter/Product/SpecificPrice/QueryHandler/GetSpecificPriceForEditingHandler.php)
- [src/Adapter/Product/SpecificPrice/QueryHandler/GetSpecificPriceListHandler.php](src/Adapter/Product/SpecificPrice/QueryHandler/GetSpecificPriceListHandler.php)
- [src/Adapter/Product/SpecificPrice/Repository/SpecificPriceRepository.php](src/Adapter/Product/SpecificPrice/Repository/SpecificPriceRepository.php)
- [src/Adapter/Product/SpecificPrice/Validate/SpecificPriceValidator.php](src/Adapter/Product/SpecificPrice/Validate/SpecificPriceValidator.php)
- [src/Core/Cart/AmountImmutable.php](src/Core/Cart/AmountImmutable.php)
- [src/Core/Cart/Calculator.php](src/Core/Cart/Calculator.php)
- [src/Core/Cart/CartRow.php](src/Core/Cart/CartRow.php)
- [src/Core/Cart/CartRowCollection.php](src/Core/Cart/CartRowCollection.php)
- [src/Core/Cart/CartRuleCalculator.php](src/Core/Cart/CartRuleCalculator.php)
- [src/Core/Cart/CartRuleData.php](src/Core/Cart/CartRuleData.php)
- [src/Core/Cart/Fees.php](src/Core/Cart/Fees.php)
- [src/Core/Domain/CatalogPriceRule/Command/BulkDeleteCatalogPriceRuleCommand.php](src/Core/Domain/CatalogPriceRule/Command/BulkDeleteCatalogPriceRuleCommand.php)
- [src/Core/Domain/CatalogPriceRule/Command/DeleteCatalogPriceRuleCommand.php](src/Core/Domain/CatalogPriceRule/Command/DeleteCatalogPriceRuleCommand.php)
- [src/Core/Domain/CatalogPriceRule/CommandHandler/BulkDeleteCatalogPriceRuleHandlerInterface.php](src/Core/Domain/CatalogPriceRule/CommandHandler/BulkDeleteCatalogPriceRuleHandlerInterface.php)
- [src/Core/Domain/CatalogPriceRule/CommandHandler/DeleteCatalogPriceRuleHandlerInterface.php](src/Core/Domain/CatalogPriceRule/CommandHandler/DeleteCatalogPriceRuleHandlerInterface.php)
- [src/Core/Domain/CatalogPriceRule/Exception/CannotDeleteCatalogPriceRuleException.php](src/Core/Domain/CatalogPriceRule/Exception/CannotDeleteCatalogPriceRuleException.php)
- [src/Core/Domain/CatalogPriceRule/Exception/CannotUpdateCatalogPriceRuleException.php](src/Core/Domain/CatalogPriceRule/Exception/CannotUpdateCatalogPriceRuleException.php)
- [src/Core/Domain/CatalogPriceRule/Exception/CatalogPriceRuleException.php](src/Core/Domain/CatalogPriceRule/Exception/CatalogPriceRuleException.php)
- [src/Core/Domain/CatalogPriceRule/Exception/CatalogPriceRuleNotFoundException.php](src/Core/Domain/CatalogPriceRule/Exception/CatalogPriceRuleNotFoundException.php)
- [src/Core/Domain/CatalogPriceRule/QueryResult/CatalogPriceRuleForListing.php](src/Core/Domain/CatalogPriceRule/QueryResult/CatalogPriceRuleForListing.php)
- [src/Core/Domain/CatalogPriceRule/ValueObject/CatalogPriceRuleId.php](src/Core/Domain/CatalogPriceRule/ValueObject/CatalogPriceRuleId.php)
- [src/Core/Domain/Product/SpecificPrice/Exception/SpecificPriceConstraintException.php](src/Core/Domain/Product/SpecificPrice/Exception/SpecificPriceConstraintException.php)
- [src/Core/Domain/Product/SpecificPrice/QueryResult/SpecificPriceForEditing.php](src/Core/Domain/Product/SpecificPrice/QueryResult/SpecificPriceForEditing.php)
- [src/Core/Domain/Product/SpecificPrice/QueryResult/SpecificPriceForListing.php](src/Core/Domain/Product/SpecificPrice/QueryResult/SpecificPriceForListing.php)
- [src/Core/Domain/Product/SpecificPrice/ValueObject/FixedPrice.php](src/Core/Domain/Product/SpecificPrice/ValueObject/FixedPrice.php)
- [src/Core/Domain/Product/SpecificPrice/ValueObject/FixedPriceInterface.php](src/Core/Domain/Product/SpecificPrice/ValueObject/FixedPriceInterface.php)
- [src/Core/Domain/Product/SpecificPrice/ValueObject/InitialPrice.php](src/Core/Domain/Product/SpecificPrice/ValueObject/InitialPrice.php)
- [src/Core/Form/IdentifiableObject/DataHandler/SpecificPriceFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/SpecificPriceFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/SpecificPriceFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/SpecificPriceFormDataProvider.php)
- [src/Core/Grid/Data/Factory/CatalogPriceRuleGridDataFactory.php](src/Core/Grid/Data/Factory/CatalogPriceRuleGridDataFactory.php)
- [src/Core/Grid/Definition/Factory/CatalogPriceRuleGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CatalogPriceRuleGridDefinitionFactory.php)
- [src/Core/Grid/Query/CatalogPriceRuleQueryBuilder.php](src/Core/Grid/Query/CatalogPriceRuleQueryBuilder.php)
- [src/Core/Search/Filters/CatalogPriceRuleFilters.php](src/Core/Search/Filters/CatalogPriceRuleFilters.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CatalogPriceRuleController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CatalogPriceRuleController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/SpecificPriceController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/SpecificPriceController.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Customer/SearchedCustomerType.php](src/PrestaShopBundle/Form/Admin/Sell/Customer/SearchedCustomerType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Options/AttachedFileType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Options/AttachedFileType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Options/OptionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Options/OptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Options/ProductAttachmentsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Options/ProductAttachmentsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Options/ProductSupplierCollectionType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Options/ProductSupplierCollectionType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Options/SuppliersType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Options/SuppliersType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/CatalogPriceRulesType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/CatalogPriceRulesType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/PricingType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/PricingType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/ProductSpecificPricePriorityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/ProductSpecificPricePriorityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/RetailPriceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/RetailPriceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPricePriorityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPricePriorityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPriceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPriceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPricesType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPricesType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/UnitPriceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/UnitPriceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/SearchedProductItemType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/SearchedProductItemType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/PackedProductType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/PackedProductType.php)
- [src/PrestaShopBundle/Form/Admin/Type/CustomerSearchType.php](src/PrestaShopBundle/Form/Admin/Type/CustomerSearchType.php)
- [src/PrestaShopBundle/Form/Admin/Type/DateRangeType.php](src/PrestaShopBundle/Form/Admin/Type/DateRangeType.php)
- [src/PrestaShopBundle/Form/Admin/Type/EntityItemType.php](src/PrestaShopBundle/Form/Admin/Type/EntityItemType.php)
- [src/PrestaShopBundle/Form/Admin/Type/EntitySearchInputType.php](src/PrestaShopBundle/Form/Admin/Type/EntitySearchInputType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/catalog_price_rule.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/catalog_price_rule.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/catalog_price_rule.yml](src/PrestaShopBundle/Resources/config/services/adapter/catalog_price_rule.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_specific_prices.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_specific_prices.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Permission/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Permission/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/CatalogPriceRule/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/CatalogPriceRule/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/catalog_price_rules.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/catalog_price_rules.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/product_suppliers.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/product_suppliers.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/specific_prices.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/specific_prices.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/Blocks/list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/Blocks/list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/FormTheme/specific_price.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/FormTheme/specific_price.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/SpecificPrice/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/entity_search_input.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/entity_search_input.html.twig)
- [tests/Integration/Behaviour/Features/Context/Configuration/PriceDisplayMethodConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/PriceDisplayMethodConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/CatalogPriceRuleContext.php](tests/Integration/Behaviour/Features/Context/Domain/CatalogPriceRuleContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/SpecificPriceContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/SpecificPriceContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_item.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_item.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_line.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_line.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_total.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_total.feature)
- [tests/Integration/Behaviour/Features/Scenario/CatalogPriceRule/catalog_price_rules_listing.feature](tests/Integration/Behaviour/Features/Scenario/CatalogPriceRule/catalog_price_rules_listing.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_free_gift_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_free_gift_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_order_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_order_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/free_gift_discount_eligibility.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/free_gift_discount_eligibility.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_cart_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_cart_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_free_gift_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_free_gift_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_order_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_order_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_priority_by_type.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_priority_by_type.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_cart_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_cart_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_gift.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_gift.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_order_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_order_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_product_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_product_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_two_discounts.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_two_discounts.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_rounding_type.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_rounding_type.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_shipping_recalculate.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_shipping_recalculate.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/add_specific_price.feature](tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/add_specific_price.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/edit_specific_price.feature](tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/edit_specific_price.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/specific_prices_listing.feature](tests/Integration/Behaviour/Features/Scenario/Product/SpecificPrice/specific_prices_listing.feature)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/SpecificPriceFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/SpecificPriceFormDataProviderTest.php)

</details>



The pricing architecture in PrestaShop has evolved from a monolithic logic contained within `Product::getPriceStatic` to a modern, composable system. This architecture now uses a calculator pipeline, value objects to represent prices and taxes, and distinct data objects and forms for managing specific prices and catalog price rules.

---

## 1. Core Pricing Concepts

The modern pricing system separates raw pricing data from the calculation steps, clearly distinguishing between persistent data, runtime calculations, and UI form handling.

### 1.1 TaxablePrice Value Object

PrestaShop uses value objects to represent prices containing both tax-excluded and tax-included amounts with high precision.

- **Role**: Encapsulates base price and taxes as immutable value objects ensuring consistent use of prices with or without tax consideration throughout the system.
- **Purpose**: Avoids floating-point errors and inconsistencies when calculating taxes and applying discounts.
- **Key classes**: `TaxablePrice`, `DecimalNumber`.
- **Samples of use**: Used as outputs from the price calculators and inputs to UI renders.

### 1.2 Product Calculator Pipeline

Instead of tightly coupling pricing calculation logic inside Product or Cart models, the architecture uses a **pipeline design**:

- Implements `ProductCalculatorInterface` which defines the contract for price calculation.
- Separate calculators exist for different product types (e.g., standard product, pack).
- The calculator pipeline takes product base price, applies tax rules, reductions (like specific prices and group reductions), and outputs a `TaxablePrice` VO.
- This design allows easier extension and testing of pricing logic.

---

## 2. Specific Prices and Catalog Price Rules

### 2.1 Specific Prices (`SpecificPrice`)

Specific Prices model discounts or special pricing rules applied to products under certain conditions:

- Represented by the `SpecificPrice` class, which extends `ObjectModel`, persisting data in the `specific_price` table.
- Key fields include:
  - `id_product`, `id_product_attribute`: target product and combination.
  - `id_shop`, `id_shop_group`: shop context.
  - `from_quantity`: minimum quantity for price to apply.
  - `price`: fixed price override or `-1` if none.
  - `reduction`, `reduction_type`: amount or percentage discount.
  - `from` and `to`: date range validity.
  - Target filters like `id_currency`, `id_country`, `id_group`, `id_customer`.
- Caches are maintained internally for performance to speed up lookup and application.
- Adding, updating, or deleting specific prices flushes local caches to maintain consistency.

### 2.2 Catalog Price Rules (`SpecificPriceRule`)

Catalog Price Rules represent global or complex discounted pricing applied to groups of products.

- Stored in `specific_price_rule` table.
- Have conditions grouped and stored separately (`specific_price_rule_condition_group` and `specific_price_rule_condition`).
- Conditions can target product attributes or other features.
- The `SpecificPriceRule` class manages applying rules to multiple products by writing corresponding entries to the `specific_price` table.
- Rules can be enabled or disabled globally via static flags.
- Catalog price rules are managed via a dedicated admin controller `AdminSpecificPriceRuleController`.

### 2.3 Data Tables and Persistence

- `specific_price` table: Stores direct specific prices for products/combinations.
- `specific_price_rule` and condition tables: Store catalog price rules and conditions.
- `Product`, `Combination`, and other models link to these using foreign keys.

---

## 3. Pricing Calculation Pipeline and Data Flow

The pricing calculation moves through several steps from raw product data to the final output price shown to the customer:

1. **Input Entities**
   - Product base data (`ProductCore`)
   - Specific price entries (`SpecificPrice`)
   - Tax rules (`TaxRulesGroup`)
   - Cart or customer context (currency, country, customer group)
2. **Calculator Pipeline** (`ProductCalculatorInterface`)
   - Applies specific prices considering priority and conditions.
   - Applies group reductions.
   - Calculates tax inclusions/exclusions.
3. **Value Object**
   - Outputs a `TaxablePrice` representing the price with all adjustments applied.
4. **Output**
   - Front Office displays the final price.

---

### Pricing System Data Flow Diagram

```mermaid
graph TD
    subgraph DataLayer
        P["ProductCore (id_product)"]
        SP["SpecificPrice (discount conditions)"]
        TR["TaxRulesGroup (tax rates)"]
        CU["Customer/Group/Cart Context"]
    end

    subgraph PricingPipeline
        PC["ProductCalculatorInterface implementations"]
        VO["TaxablePrice (Value Object)"]
    end

    P --> PC
    SP --> PC
    TR --> PC
    CU --> PC
    PC -->|Calculates| VO
    VO -->|Displayed in FO| FrontOffice["Front Office UI"]
```

---

## 4. Cart and Order Pricing Integration

### 4.1 Cart Pricing

- The `CartCore` class uses the **`Calculator`** service for Cart pricing calculation.
- The calculator aggregates product row prices by adding products via `addCartRow()`, adding cart rules via `addCartRule()`, then processes calculation.
- Discounts and fees are applied in phases:
  - Row calculation (base prices, quantity, product price adjustments)
  - Fees (shipping, wrapping fees)
  - Cart rules (vouchers, discounts, free gifts)
- Final cart totals are rounded and computed using precision settings and tax configurations.
- The `CartRuleCalculator` is a special calculator inside the calculator pipeline managing voucher/cart rule effects.

### 4.2 Order Pricing

- Order pricing snapshot is done during order validation (`PaymentModule::validateOrder`).
- The final price, including taxes and discounts, is recorded in the `OrderDetail` model to ensure historic price integrity.
- Values such as `total_products_wt` (tax included) and `total_paid_tax_excl` are stored.

---

## 5. Admin Interface and Form Handling

Admin interfaces for pricing use Symfony Form components with dedicated form types managing product pricing fields.

### 5.1 Pricing Forms

- **`PricingType`**: Main product pricing form handling:
  - Retail price with tax group.
  - Wholesale (cost) price.
  - Unit price impact.
  - Specific prices block.
  - Catalog price rules block.
  - Priority management.
- **`SpecificPriceType`**: Form type to manage individual specific prices (discount rules).
- Forms include fields to filter by customer groups, currency, country, quantity, date range, product combinations, and discount impact.

---

### Pricing Forms to Services and Persistence Diagram

```mermaid
classDiagram
    class PricingType {
        +retail_price
        +wholesale_price
        +unit_price
        +specific_prices
        +catalog_price_rules
        +priority_management
    }
    class SpecificPriceType {
        +product_id
        +combination_id
        +groups
        +customer
        +from_quantity
        +date_range
        +impact
    }
    class Repository {
        +SpecificPriceRepository
        +CatalogPriceRuleRepository
    }
    class Persistence {
        +SpecificPriceCore
        +SpecificPriceRuleCore
    }
    class Controller {
        +SpecificPriceController
        +AdminSpecificPriceRuleController
    }

    PricingType --> SpecificPriceType : contains
    SpecificPriceType --> Repository : reads/writes data
    Repository --> Persistence : loads and saves entities
    Controller --> Repository : calls data repository
```

---

## 6. Legacy Migration Path and Adapters

PrestaShop maintains backward compatibility with older pricing logic:

- Legacy pricing logic resides in static methods like `Product::getPriceStatic`.
- A modern adapter called `PriceCalculator` wraps the legacy logic to implement the `ProductCalculatorInterface`.
- Feature flags control enabling new pricing functionalities without breaking existing workflows.
- This adapter enables gradual migration from legacy to modern pricing system with minimal disruption.

---

# Summary

PrestaShop’s pricing architecture provides a composable and extensible pricing system:

- Decouples raw pricing data, discount rules, and tax calculations.
- Uses value objects for precise price handling.
- Supports specific prices and catalog price rules with scoped conditions.
- Integrates into Cart and Order lifecycle ensuring consistent pricing persistence.
- Implements modern Symfony form handling for admin management.
- Supports legacy pricing logic via adapters and feature flags.

---

# Sources

- classes/SpecificPrice.php:1-180
- classes/SpecificPriceRule.php:1-172
- classes/Combination.php:1-191
- classes/Product.php:22-24, 89-94
- classes/Cart.php:14-18, 96-98, 1-228
- classes/CartRule.php:18-40
- classes/order/Order.php:80-86, 143-153, 193-201
- classes/PaymentModule.php:192-205
- controllers/admin/AdminSpecificPriceRuleController.php:1-176
- src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/PricingType.php:1-50
- src/PrestaShopBundle/Form/Admin/Sell/Product/Pricing/SpecificPriceType.php:1-164
- src/PrestaShopBundle/Controller/Admin/Sell/Catalog/Product/SpecificPriceController.php:1-159
- src/Core/Cart/Calculator.php:1-228
- src/Core/Cart/CartRuleCalculator.php:1-182

---

# Page: Order Processing

# Order Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Address.php](classes/Address.php)
- [classes/Cart.php](classes/Cart.php)
- [classes/CartRule.php](classes/CartRule.php)
- [classes/Category.php](classes/Category.php)
- [classes/Customer.php](classes/Customer.php)
- [classes/Employee.php](classes/Employee.php)
- [classes/Manufacturer.php](classes/Manufacturer.php)
- [classes/ObjectModel.php](classes/ObjectModel.php)
- [classes/Pack.php](classes/Pack.php)
- [classes/PaymentModule.php](classes/PaymentModule.php)
- [classes/Product.php](classes/Product.php)
- [classes/ProductSale.php](classes/ProductSale.php)
- [classes/ProductSupplier.php](classes/ProductSupplier.php)
- [classes/Search.php](classes/Search.php)
- [classes/Supplier.php](classes/Supplier.php)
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
- [controllers/admin/AdminSearchConfController.php](controllers/admin/AdminSearchConfController.php)
- [controllers/admin/AdminShopController.php](controllers/admin/AdminShopController.php)
- [controllers/admin/AdminShopGroupController.php](controllers/admin/AdminShopGroupController.php)
- [controllers/admin/AdminShopUrlController.php](controllers/admin/AdminShopUrlController.php)
- [install-dev/data/db_structure.sql](install-dev/data/db_structure.sql)
- [src/Adapter/Cart/Comparator/CartProductUpdate.php](src/Adapter/Cart/Comparator/CartProductUpdate.php)
- [src/Adapter/Cart/Comparator/CartProductsComparator.php](src/Adapter/Cart/Comparator/CartProductsComparator.php)
- [src/Adapter/Order/AbstractOrderHandler.php](src/Adapter/Order/AbstractOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php](src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php](src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php](src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php](src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php](src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php)
- [src/Adapter/Order/OrderAmountUpdater.php](src/Adapter/Order/OrderAmountUpdater.php)
- [src/Adapter/Order/OrderDetailUpdater.php](src/Adapter/Order/OrderDetailUpdater.php)
- [src/Adapter/Order/OrderProductQuantityUpdater.php](src/Adapter/Order/OrderProductQuantityUpdater.php)
- [src/Adapter/Order/Refund/OrderProductRemover.php](src/Adapter/Order/Refund/OrderProductRemover.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php)
- [src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php](src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php)
- [src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php](src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php)
- [src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php)
- [src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php](src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php)
- [src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php](src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php)
- [src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php](src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php)
- [src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/Exception/ProductException.php](src/Core/Domain/Order/Product/Exception/ProductException.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/order.yml](src/PrestaShopBundle/Resources/config/services/adapter/order.yml)
- [tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature](tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature](tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature)
- [tests/Integration/Classes/WebserviceKeyTest.php](tests/Integration/Classes/WebserviceKeyTest.php)
- [tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php](tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php)

</details>



This document describes the order processing flow in PrestaShop, covering the entire lifecycle from cart creation to order completion, including payment processing, order status management, and document generation.

For detailed technical implementations, see the following child pages:
- [Cart Management and Shopping Flow](#4.1) — Detail cart operations, product additions, cart rules, and checkout process.
- [Order Creation and Payment Validation](#4.2) — Explain order creation, `PaymentModule` validation, and order state management.
- [Order Management and Document Generation](#4.3) — Document order history, invoices, delivery slips, and administrative order management.
- [Shipment Management](#4.4) — Document the improved shipment system including split/merge shipments and multi-carrier handling.
- [Customer Accounts and Customer Service](#4.5) — Document customer and address models/admin, customer threads, merchandise returns, and transactional email sending.

## Overview

Order processing in PrestaShop involves converting a `Cart` into an `Order`, managing its lifecycle through various status changes, and generating documents like invoices and delivery slips. The system handles payment validation, stock management, and customer notifications throughout the process.

### Order Processing Lifecycle

```mermaid
flowchart TD
    subgraph "Cart Phase"
        Cart["Cart\nclasses/Cart.php"] --> |"Customer Checkout"| Checkout["Checkout Process"]
        Checkout --> |"Customer Chooses Payment"| Payment["Payment Selection"]
    end
    
    subgraph "Order Creation"
        Payment --> |"validateOrder()"| CreateOrder["Create Order\nclasses/PaymentModule.php"]
        CreateOrder --> |"addOrderPayment()"| RecordPayment["Record Payment\nclasses/order/OrderPayment.php"]
        CreateOrder --> |"addOrderDetail()"| ProductDetails["Order Products\nclasses/order/OrderDetail.php"]
        CreateOrder --> |"setInvoice()"| GenerateInvoice["Generate Invoice\nclasses/order/OrderInvoice.php"]
    end
    
    subgraph "Order Processing"
        RecordPayment --> |"changeIdOrderState()"| StatusChange["Status Change\nclasses/order/OrderHistory.php"]
        ProductDetails --> |"updateQuantity()"| StockUpdate["Stock Management\nclasses/stock/StockAvailable.php"]
        StatusChange --> |"Status Updates"| OrderStatus["Order Status Management"]
        OrderStatus --> |"Paid Status"| Paid["Payment Confirmed"]
        OrderStatus --> |"Shipped Status"| Shipped["Order Shipped"]
        OrderStatus --> |"Delivered Status"| Delivered["Order Delivered"]
        OrderStatus --> |"Canceled Status"| Canceled["Order Canceled"]
    end
    
    subgraph "Document Generation"
        OrderStatus --> |"Invoice Status"| InvoiceDoc["Invoice Generation\nHTMLTemplateInvoice.php"]
        OrderStatus --> |"Delivery Status"| DeliveryDoc["Delivery Slip\nHTMLTemplateDeliverySlip.php"]
        OrderStatus --> |"Refund Status"| CreditDoc["Credit Slip\nHTMLTemplateOrderSlip.php"]
        InvoiceDoc --> PDFGen["PDF Generator\nPDF.php"]
        DeliveryDoc --> PDFGen
        CreditDoc --> PDFGen
    end
    
    subgraph "Admin Management"
        AdminView["Admin Order View\nAdminOrdersController.php"] --> OrderStatus
        AdminView --> |"Add Products"| ProductDetails
        AdminView --> |"View Documents"| PDFGen
    end
```

Sources:
- [classes/PaymentModule.php:192-205]()
- [classes/order/Order.php:10-158]()
- [classes/order/OrderHistory.php:1-50]()
- [classes/order/OrderPayment.php]()
- [classes/order/OrderDetail.php]()
- [classes/stock/StockAvailable.php]()

## Core Order Components

### Main Classes and Their Relationships

```mermaid
classDiagram
    class CartCore {
        +int id
        +int id_customer
        +int id_currency
        +int id_carrier
        +getProducts()
        +getOrderTotal()
    }
    
    class CartRuleCore {
        +int id_cart_rule
        +string code
        +float reduction_percent
        +float reduction_amount
    }
    
    class PaymentModuleCore {
        +validateOrder()
        +currentOrder
    }
    
    class OrderCore {
        +int id
        +int id_cart
        +int current_state
        +float total_paid
        +string reference
        +setInvoice()
    }
    
    class OrderDetailCore {
        +int id_order
        +string product_name
        +int product_quantity
    }
    
    class OrderHistoryCore {
        +changeIdOrderState()
    }

    class CustomerCore {
        +int id
        +string email
        +string firstname
        +string lastname
    }

    class AddressCore {
        +int id
        +string alias
        +string address1
        +string postcode
    }
    
    CartCore <-- PaymentModuleCore : processes
    CartCore --> CartRuleCore : applies
    PaymentModuleCore --> OrderCore : creates
    OrderCore --> OrderDetailCore : contains
    OrderCore --> OrderHistoryCore : tracks
    CustomerCore --> CartCore : owns
    CustomerCore --> OrderCore : places
    AddressCore --> CartCore : uses_delivery/invoice
    AddressCore --> OrderCore : uses_delivery/invoice
```

Sources:
- [classes/Cart.php:26-140]()
- [classes/CartRule.php:18-157]()
- [classes/order/Order.php:10-172]()
- [classes/PaymentModule.php:14-191]()
- [classes/Customer.php:18-185]()
- [classes/Address.php]()

## Order Creation and Payment

The transition from a shopping cart to a finalized order is handled by the `PaymentModule::validateOrder()` method. This core function is responsible for:
1. Validating the cart contents and prices [classes/PaymentModule.php:192-205]().
2. Creating the `Order` entity and its associated `OrderDetail` lines [classes/order/Order.php:173-205]().
3. Recording the payment transaction via `OrderPayment` [classes/PaymentModule.php:17-18]().
4. Updating inventory levels through `StockAvailable` [classes/Product.php:67-72]().

For a deep dive into the validation logic and the creation of order references, see [Order Creation and Payment Validation](#4.2).

## Order Management and Documentation

Once created, an order's lifecycle is managed through status changes. The `OrderHistory` class records every state transition [classes/order/OrderHistory.php:1-50](). These transitions often trigger the generation of legal documents:
- **Invoices**: Generated when an order reaches a "Paid" status [classes/order/Order.php:118-125]().
- **Delivery Slips**: Generated when an order is "Shipped" [classes/order/Order.php:121-128]().

The administrative interface, managed by `AdminOrdersController`, allows merchants to modify orders, add private notes, and handle returns.

For details on the document rendering pipeline and administrative actions, see [Order Management and Document Generation](#4.3).

## Shipment and Fulfillment

Modern PrestaShop versions include an improved shipment system that supports complex fulfillment scenarios:
- **Split Shipments**: Dividing a single order into multiple packages [classes/Cart.php:87-89]().
- **Multi-Carrier Support**: Assigning different carriers to specific products within one order [classes/Cart.php:75-76]().
- **Tracking**: Management of tracking numbers via `OrderCarrier`.

For details on the shipment architecture and carrier selection logic, see [Shipment Management](#4.4).

## Customer Accounts and Service

The order processing flow is tightly integrated with customer accounts. `Customer` objects store essential information, and `Address` objects manage delivery and invoice details. Customer service interactions related to orders, such as returns and inquiries, are also managed within this ecosystem. Transactional emails are sent to customers at various stages of the order lifecycle to keep them informed.

For more information on customer data models and service features, see [Customer Accounts and Customer Service](#4.5).

## Data Structure

The order processing system relies on a set of core database tables:

| Table | Entity | Purpose |
|-------|--------|---------|
| `PREFIX_orders` | `Order` | Stores totals, current status, and references [install-dev/data/db_structure.sql:173-205]() |
| `PREFIX_order_detail` | `OrderDetail` | Stores product snapshots at the time of purchase |
| `PREFIX_cart` | `Cart` | The source data for order creation [install-dev/data/db_structure.sql:131-163]() |
| `PREFIX_order_history` | `OrderHistory` | Audit log of status changes |
| `PREFIX_order_invoice` | `OrderInvoice` | Financial records for generated invoices |
| `PREFIX_customer` | `Customer` | Stores customer account information [install-dev/data/db_structure.sql:207-239]() |
| `PREFIX_address` | `Address` | Stores customer addresses for delivery and invoicing [install-dev/data/db_structure.sql:12-45]() |

Sources:
- [install-dev/data/db_structure.sql:12-239]()
- [classes/order/Order.php:173-205]()
- [classes/Cart.php:117-140]()

---

# Page: Cart Management and Shopping Flow

# Cart Management and Shopping Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/carriers/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/carriers/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/actions.tpl](admin-dev/themes/default/template/controllers/cart_rules/actions.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/conditions.tpl](admin-dev/themes/default/template/controllers/cart_rules/conditions.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/form.js](admin-dev/themes/default/template/controllers/cart_rules/form.js)
- [admin-dev/themes/default/template/controllers/cart_rules/form.tpl](admin-dev/themes/default/template/controllers/cart_rules/form.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/informations.tpl](admin-dev/themes/default/template/controllers/cart_rules/informations.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/product_rule.tpl](admin-dev/themes/default/template/controllers/cart_rules/product_rule.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/product_rule_group.tpl](admin-dev/themes/default/template/controllers/cart_rules/product_rule_group.tpl)
- [admin-dev/themes/default/template/controllers/cart_rules/product_rule_itemlist.tpl](admin-dev/themes/default/template/controllers/cart_rules/product_rule_itemlist.tpl)
- [admin-dev/themes/default/template/controllers/countries/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/countries/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/groups/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/groups/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/groups/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/groups/helpers/view/view.tpl)
- [admin-dev/themes/default/template/controllers/scenes/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/scenes/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/specific_price_rule/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/specific_price_rule/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/tags/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/tags/helpers/form/form.tpl)
- [admin-dev/themes/new-theme/js/pages/discount/discount-map.ts](admin-dev/themes/new-theme/js/pages/discount/discount-map.ts)
- [admin-dev/themes/new-theme/js/pages/discount/form/create-free-gift-discount.ts](admin-dev/themes/new-theme/js/pages/discount/form/create-free-gift-discount.ts)
- [admin-dev/themes/new-theme/js/pages/discount/form/index.ts](admin-dev/themes/new-theme/js/pages/discount/form/index.ts)
- [admin-dev/themes/new-theme/js/pages/discount/form/services.ts](admin-dev/themes/new-theme/js/pages/discount/form/services.ts)
- [admin-dev/themes/new-theme/js/pages/discount/form/specific-products.ts](admin-dev/themes/new-theme/js/pages/discount/form/specific-products.ts)
- [classes/Group.php](classes/Group.php)
- [classes/ProductDownload.php](classes/ProductDownload.php)
- [classes/State.php](classes/State.php)
- [classes/ValidateConstraintTranslator.php](classes/ValidateConstraintTranslator.php)
- [classes/checkout/AbstractCheckoutStep.php](classes/checkout/AbstractCheckoutStep.php)
- [classes/checkout/CheckoutAddressesStep.php](classes/checkout/CheckoutAddressesStep.php)
- [classes/checkout/CheckoutDeliveryStep.php](classes/checkout/CheckoutDeliveryStep.php)
- [classes/checkout/CheckoutPaymentStep.php](classes/checkout/CheckoutPaymentStep.php)
- [classes/checkout/CheckoutPersonalInformationStep.php](classes/checkout/CheckoutPersonalInformationStep.php)
- [classes/checkout/CheckoutProcess.php](classes/checkout/CheckoutProcess.php)
- [classes/checkout/CheckoutSession.php](classes/checkout/CheckoutSession.php)
- [classes/checkout/CheckoutStepInterface.php](classes/checkout/CheckoutStepInterface.php)
- [classes/checkout/DeliveryOptionsFinder.php](classes/checkout/DeliveryOptionsFinder.php)
- [classes/form/AbstractForm.php](classes/form/AbstractForm.php)
- [classes/form/CustomerAddressForm.php](classes/form/CustomerAddressForm.php)
- [classes/form/CustomerAddressFormatter.php](classes/form/CustomerAddressFormatter.php)
- [classes/form/CustomerForm.php](classes/form/CustomerForm.php)
- [classes/form/CustomerFormatter.php](classes/form/CustomerFormatter.php)
- [classes/form/CustomerLoginForm.php](classes/form/CustomerLoginForm.php)
- [classes/form/CustomerLoginFormatter.php](classes/form/CustomerLoginFormatter.php)
- [classes/form/CustomerPersister.php](classes/form/CustomerPersister.php)
- [classes/form/FormField.php](classes/form/FormField.php)
- [classes/form/FormInterface.php](classes/form/FormInterface.php)
- [controllers/admin/AdminCartRulesController.php](controllers/admin/AdminCartRulesController.php)
- [controllers/admin/AdminGroupsController.php](controllers/admin/AdminGroupsController.php)
- [js/jquery/plugins/jquery.jscroll.js](js/jquery/plugins/jquery.jscroll.js)
- [src/Adapter/Discount/CommandHandler/AddDiscountHandler.php](src/Adapter/Discount/CommandHandler/AddDiscountHandler.php)
- [src/Adapter/Discount/CommandHandler/BulkUpdateDiscountsStatusHandler.php](src/Adapter/Discount/CommandHandler/BulkUpdateDiscountsStatusHandler.php)
- [src/Adapter/Discount/CommandHandler/UpdateDiscountHandler.php](src/Adapter/Discount/CommandHandler/UpdateDiscountHandler.php)
- [src/Adapter/Discount/QueryHandler/GetDiscountForEditingHandler.php](src/Adapter/Discount/QueryHandler/GetDiscountForEditingHandler.php)
- [src/Adapter/Discount/Repository/DiscountRepository.php](src/Adapter/Discount/Repository/DiscountRepository.php)
- [src/Adapter/Discount/Update/DiscountBuilder.php](src/Adapter/Discount/Update/DiscountBuilder.php)
- [src/Adapter/Discount/Update/DiscountConditionsUpdater.php](src/Adapter/Discount/Update/DiscountConditionsUpdater.php)
- [src/Adapter/Discount/Update/Filler/DiscountFiller.php](src/Adapter/Discount/Update/Filler/DiscountFiller.php)
- [src/Adapter/Discount/Validate/DiscountValidator.php](src/Adapter/Discount/Validate/DiscountValidator.php)
- [src/Adapter/Order/QueryHandler/GetOrderPreviewHandler.php](src/Adapter/Order/QueryHandler/GetOrderPreviewHandler.php)
- [src/Adapter/Product/QueryHandler/SearchProductsForFreeGiftHandler.php](src/Adapter/Product/QueryHandler/SearchProductsForFreeGiftHandler.php)
- [src/Adapter/Shipment/DeliveryOptionsInterface.php](src/Adapter/Shipment/DeliveryOptionsInterface.php)
- [src/Adapter/Shipment/DeliveryOptionsProvider.php](src/Adapter/Shipment/DeliveryOptionsProvider.php)
- [src/Core/Cart/AmountImmutable.php](src/Core/Cart/AmountImmutable.php)
- [src/Core/Cart/Calculator.php](src/Core/Cart/Calculator.php)
- [src/Core/Cart/CartRow.php](src/Core/Cart/CartRow.php)
- [src/Core/Cart/CartRowCollection.php](src/Core/Cart/CartRowCollection.php)
- [src/Core/Cart/CartRuleCalculator.php](src/Core/Cart/CartRuleCalculator.php)
- [src/Core/Cart/CartRuleData.php](src/Core/Cart/CartRuleData.php)
- [src/Core/Cart/Fees.php](src/Core/Cart/Fees.php)
- [src/Core/ConstraintValidator/Constraints/NotCustomizableProduct.php](src/Core/ConstraintValidator/Constraints/NotCustomizableProduct.php)
- [src/Core/ConstraintValidator/Constraints/UniqueDiscountCode.php](src/Core/ConstraintValidator/Constraints/UniqueDiscountCode.php)
- [src/Core/ConstraintValidator/DiscountProductSegmentValidator.php](src/Core/ConstraintValidator/DiscountProductSegmentValidator.php)
- [src/Core/ConstraintValidator/NotCustomizableProductValidator.php](src/Core/ConstraintValidator/NotCustomizableProductValidator.php)
- [src/Core/ConstraintValidator/UniqueDiscountCodeValidator.php](src/Core/ConstraintValidator/UniqueDiscountCodeValidator.php)
- [src/Core/Domain/Discount/Command/AddDiscountCommand.php](src/Core/Domain/Discount/Command/AddDiscountCommand.php)
- [src/Core/Domain/Discount/Command/BulkUpdateDiscountsStatusCommand.php](src/Core/Domain/Discount/Command/BulkUpdateDiscountsStatusCommand.php)
- [src/Core/Domain/Discount/Command/UpdateDiscountCommand.php](src/Core/Domain/Discount/Command/UpdateDiscountCommand.php)
- [src/Core/Domain/Discount/CommandHandler/BulkUpdateDiscountsStatusHandlerInterface.php](src/Core/Domain/Discount/CommandHandler/BulkUpdateDiscountsStatusHandlerInterface.php)
- [src/Core/Domain/Discount/Exception/BulkDiscountException.php](src/Core/Domain/Discount/Exception/BulkDiscountException.php)
- [src/Core/Domain/Discount/Exception/DiscountConstraintException.php](src/Core/Domain/Discount/Exception/DiscountConstraintException.php)
- [src/Core/Domain/Discount/ProductRule.php](src/Core/Domain/Discount/ProductRule.php)
- [src/Core/Domain/Discount/ProductRuleGroup.php](src/Core/Domain/Discount/ProductRuleGroup.php)
- [src/Core/Domain/Discount/ProductRuleType.php](src/Core/Domain/Discount/ProductRuleType.php)
- [src/Core/Domain/Discount/Query/GetDiscountForEditing.php](src/Core/Domain/Discount/Query/GetDiscountForEditing.php)
- [src/Core/Domain/Discount/QueryResult/DiscountForEditing.php](src/Core/Domain/Discount/QueryResult/DiscountForEditing.php)
- [src/Core/Domain/Order/QueryResult/OrderPreview.php](src/Core/Domain/Order/QueryResult/OrderPreview.php)
- [src/Core/Domain/Order/QueryResult/OrderPreviewInvoiceDetails.php](src/Core/Domain/Order/QueryResult/OrderPreviewInvoiceDetails.php)
- [src/Core/Domain/Order/QueryResult/OrderPreviewProductDetail.php](src/Core/Domain/Order/QueryResult/OrderPreviewProductDetail.php)
- [src/Core/Domain/Order/QueryResult/OrderPreviewShippingDetails.php](src/Core/Domain/Order/QueryResult/OrderPreviewShippingDetails.php)
- [src/Core/Domain/Product/Query/SearchProductsForFreeGift.php](src/Core/Domain/Product/Query/SearchProductsForFreeGift.php)
- [src/Core/Domain/Product/QueryHandler/SearchProductsForFreeGiftHandlerInterface.php](src/Core/Domain/Product/QueryHandler/SearchProductsForFreeGiftHandlerInterface.php)
- [src/Core/Domain/Product/QueryResult/ProductForFreeGift.php](src/Core/Domain/Product/QueryResult/ProductForFreeGift.php)
- [src/Core/Form/IdentifiableObject/DataHandler/DiscountFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/DiscountFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/DiscountFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/DiscountFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/CartConditionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/CartConditionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DeliveryConditionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DeliveryConditionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountConditionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountConditionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountCustomerEligibilityChoiceType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountCustomerEligibilityChoiceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountCustomerEligibilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountCustomerEligibilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountFreeGiftType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountFreeGiftType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountProductSegmentType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountProductSegmentType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountUsabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountUsabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/MinimumAmountType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/MinimumAmountType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/ProductConditionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/ProductConditionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/SpecificProductType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/SpecificProductType.php)
- [src/PrestaShopBundle/Form/Admin/Type/CarrierChoiceType.php](src/PrestaShopBundle/Form/Admin/Type/CarrierChoiceType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/discount.yml](src/PrestaShopBundle/Resources/config/services/adapter/discount.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/FormTheme/specific_product.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/FormTheme/specific_product.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/preview.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/preview.html.twig)
- [tests/Integration/Behaviour/Features/Context/CarrierFeatureContext.php](tests/Integration/Behaviour/Features/Context/CarrierFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/CartFeatureContext.php](tests/Integration/Behaviour/Features/Context/CartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/CartRuleFeatureContext.php](tests/Integration/Behaviour/Features/Context/CartRuleFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/PriceDisplayMethodConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/PriceDisplayMethodConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/CustomerFeatureContext.php](tests/Integration/Behaviour/Features/Context/CustomerFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierRangesFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierRangesFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Discount/DiscountFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Discount/DiscountFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/ZoneFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ZoneFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/OrderFeatureContext.php](tests/Integration/Behaviour/Features/Context/OrderFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/TaxFeatureContext.php](tests/Integration/Behaviour/Features/Context/TaxFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/gift_cartrule.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/gift_cartrule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/usage_limit_per_user.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/usage_limit_per_user.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_mono.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_mono.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_mono_virtual.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_mono_virtual.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_multiple.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_multiple.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_specific.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Amount/amount_specific.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_mono.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_mono.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_multiple.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_multiple.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_specific.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Percent/percent_specific.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Restrictions/cart_rule_carrier_restriction.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Restrictions/cart_rule_carrier_restriction.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Restrictions/cart_rule_country_restriction.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/Restrictions/cart_rule_country_restriction.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/carrier.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/carrier.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/cart_rule_validation.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/cart_rule_validation.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/ecotax.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/ecotax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/gift.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/FrontOffice/gift.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_item.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_item.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_line.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_line.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_total.feature](tests/Integration/Behaviour/Features/Scenario/Cart/Rounding/RoundingType/round_total.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/cart_to_order.feature](tests/Integration/Behaviour/Features/Scenario/Cart/cart_to_order.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/delivery_options.feature](tests/Integration/Behaviour/Features/Scenario/Cart/delivery_options.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_and_update_discount_quantities.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_and_update_discount_quantities.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_cart_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_cart_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_discount_with_single_customer_eligibility.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_discount_with_single_customer_eligibility.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_free_gift_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_free_gift_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_order_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_order_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_product_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/add_product_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/free_gift_discount_eligibility.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/free_gift_discount_eligibility.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_cart_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_cart_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_free_gift_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_free_gift_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_order_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_order_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_product_level_discount.feature](tests/Integration/Behaviour/Features/Scenario/Discount/BO/update_product_level_discount.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_priority_by_type.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_priority_by_type.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_with_single_customer_eligibility.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_with_single_customer_eligibility.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_with_usage_limits.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/discount_with_usage_limits.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_cart_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_cart_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_gift.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_gift.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_free_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_order_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_order_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_product_level.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_discount_product_level.feature)
- [tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_two_discounts.feature](tests/Integration/Behaviour/Features/Scenario/Discount/FO/full_user_experience_test_with_two_discounts.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_address.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_address.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_cart_rules.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_cart_rules.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_rounding_type.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_rounding_type.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_shipping_recalculate.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_shipping_recalculate.feature)
- [tests/Integration/Behaviour/Features/Scenario/Zone/zone_management.feature](tests/Integration/Behaviour/Features/Scenario/Zone/zone_management.feature)
- [tests/Unit/Classes/form/AbstractFormTest.php](tests/Unit/Classes/form/AbstractFormTest.php)
- [tests/Unit/Classes/form/FormFieldTest.php](tests/Unit/Classes/form/FormFieldTest.php)
- [tests/Unit/Core/ConstraintValidator/UniqueDiscountCodeValidatorTest.php](tests/Unit/Core/ConstraintValidator/UniqueDiscountCodeValidatorTest.php)
- [tests/Unit/Core/Domain/Order/Payment/Command/AddPaymentCommandTest.php](tests/Unit/Core/Domain/Order/Payment/Command/AddPaymentCommandTest.php)
- [tests/Unit/Core/Domain/Order/QueryResult/OrderInvoiceAddressForViewingTest.php](tests/Unit/Core/Domain/Order/QueryResult/OrderInvoiceAddressForViewingTest.php)
- [tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewInvoiceDetailsTest.php](tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewInvoiceDetailsTest.php)
- [tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewShippingDetailsTest.php](tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewShippingDetailsTest.php)
- [tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewTest.php](tests/Unit/Core/Domain/Order/QueryResult/OrderPreviewTest.php)
- [tests/Unit/Core/Domain/Order/QueryResult/OrderShippingAddressForViewingTest.php](tests/Unit/Core/Domain/Order/QueryResult/OrderShippingAddressForViewingTest.php)

</details>



## Purpose and Scope

Cart management in PrestaShop encompasses all functionalities related to the shopping cart — from product additions, quantity updates to applying cart rules (discounts, promotions) and progressing through the checkout flow. This system is responsible for managing the customer's selection of products temporarily, applying various discounts and rules, and orchestrating the transition to order creation.

This page details the key classes, logic, data flows, and computations involved in managing the cart, including cart rules and the checkout process.

---

## Core Cart Entity

### `Cart` Class Overview

The `Cart` class represents the shopping cart entity. It extends `ObjectModel` and encapsulates all data related to a customer's cart session such as selected products, quantities, delivery and invoice addresses, shipping carrier, currency, language, applied cart rules, and gift info.

**Key properties:**

- `id_customer`: owner of the cart
- `id_address_delivery`: selected shipping address
- `id_address_invoice`: billing address
- `id_currency`, `id_lang`: currency and language contexts
- `id_carrier`: selected shipping carrier
- `gift`, `gift_message`: gift options
- `delivery_option`: serialized carrier options for multi-shipping

#### Data Relations Diagram

```mermaid
classDiagram
    class CartCore {
        +int id
        +int id_customer
        +int id_address_delivery
        +int id_address_invoice
        +int id_currency
        +int id_lang
        +int id_carrier
        +string secure_key
        +bool gift
        +string gift_message
        +string delivery_option
        +getProducts()
        +updateQty()
        +getOrderTotal()
    }
    
    class CartRuleCore {
        +int id
        +string name
        +string code
        +float reduction_percent
        +float reduction_amount
        +bool free_shipping
        +int gift_product
        +checkValidity()
        +getContextualValue()
    }
    
    class CustomerCore {
        +int id
        +string email
        +int id_default_group
    }
    
    class Address {
        +int id_address
        +int id_customer
        +int id_country
        +string firstname
        +string lastname
    }
    
    CartCore "1" -- "0..*" CartRuleCore : applies
    CartCore "1" -- "1" CustomerCore : belongs to
    CartCore "1" -- "1" Address : delivery address
    CartCore "1" -- "1" Address : invoice address
```

This core entity encapsulates the necessary information to present, calculate, update, and finalize the cart.

**Sources:**  
[classes/Cart.php:26-140](), [classes/CartRule.php:18-157](), [classes/Customer.php:15-189]()

---

## Cart Product Management

### Product Lines and Quantity Management

The `Cart` class internally manages products using a dedicated `cart_product` table that stores product IDs, attribute combinations, quantities, and customization information relevant to the cart.

- **Adding/Removing Products:** The method `updateQty()` adjusts the quantity of specific products in the cart, ensuring minimum quantities, availability, and other constraints are sustained.
- **Getting Products:** `getProducts()` retrieves the full list of products currently in the cart with detailed data, joining with tables `product`, `product_shop`, and `product_lang` to collect price, stock, and attribute data.
- **Customizations:** Customer product customizations are retrieved and combined with product data for an accurate order view.

The cart product management supports stock checks and respects product minimal quantities and attribute variants.

#### Product Retrieval and Quantity Update Flow

```mermaid
graph TB
    Cart["CartCore"] --> getProducts["getProducts()"]
    Cart --> updateQty["updateQty()"]
    Cart --> getOrderTotal["getOrderTotal()"]
    
    getProducts --> ProductQuery["SELECT FROM PREFIX_cart_product"]
    ProductQuery --> ProductDetails["Join ProductCore & ProductAttribute"]
    ProductDetails --> CustomizationData["Add Customization Data"]
    CustomizationData --> FinalProducts["Final Product Array"]
    
    updateQty --> QuantityValidation["Validate minimal_quantity"]
    QuantityValidation --> StockCheck["Check StockAvailable"]
    StockCheck --> DatabaseUpdate["Update PREFIX_cart_product Table"]
    
    getOrderTotal --> Calculator["Core\Cart\Calculator"]
    Calculator --> ProductCalculation["Calculate Product Totals"]
    ProductCalculation --> ShippingCalculation["Calculate Shipping"]
    ShippingCalculation --> DiscountCalculation["Apply Cart Rules"]
    DiscountCalculation --> FinalTotal["Final Order Total"]
```

**Sources:**  
[classes/Cart.php:93-108](), [classes/Product.php:74-76](), [src/Core/Cart/Calculator.php:16-228]()

---

## Cart Rules and Discounts

### Discount Mechanism: `CartRule` Class

The `CartRule` class manages discount rules, vouchers, and promotions, entities that can apply specific conditions and restrictions to the cart to provide percentage or fixed discounts, free shipping, or gift products.

### Architecture

Cart rules consist of:

- **Conditions:** e.g. customer eligibility, minimum cart amount, date validity.
- **Actions:** reductions such as percentage (%) off, fixed amount off, free shipping, or gifts.
- **Restrictions:** filtering by country, carrier, customer group, product, or shop.

```mermaid
graph TD
    CartRule["CartRuleCore Entity"] --> Conditions["Rule Conditions"]
    CartRule --> Actions["Rule Actions"]
    CartRule --> Restrictions["Rule Restrictions"]
    
    Conditions --> CustomerCondition["id_customer"]
    Conditions --> DateCondition["date_from / date_to"]
    Conditions --> MinimumAmount["minimum_amount"]
    Conditions --> ProductQuantity["minimum_product_quantity"]
    
    Actions --> PercentDiscount["reduction_percent"]
    Actions --> AmountDiscount["reduction_amount"]
    Actions --> FreeShipping["free_shipping"]
    Actions --> GiftProduct["gift_product"]
    
    Restrictions --> CountryRestriction["country_restriction"]
    Restrictions --> CarrierRestriction["carrier_restriction"]
    Restrictions --> GroupRestriction["group_restriction"]
    Restrictions --> ProductRestriction["product_restriction"]
    Restrictions --> ShopRestriction["shop_restriction"]
```

### Validation and Application

The critical method `checkValidity()` validates if a cart rule is applicable under current cart context (date, customer, quantity, usage limits). If valid, `getContextualValue()` calculates the monetary or benefit value of the rule to apply on the cart.

#### Cart Rule Validation Flow

```mermaid
sequenceDiagram
    participant Cart as CartCore
    participant CR as CartRuleCore
    participant DB as Database
    
    Cart->>CR: getCartRules()
    CR->>DB: Query PREFIX_cart_rule
    DB-->>CR: Rule data
    
    loop For each rule
        CR->>CR: checkValidity(Context)
        Note right of CR: Validates dates, quantity,<br/>and customer restrictions
        
        alt Rule is valid
            CR->>CR: getContextualValue()
            CR-->>Cart: Rule with calculated value
        else Rule invalid
            CR-->>Cart: Skip rule
        end
    end
```

Cart rules support complex combinability settings allowing or disallowing stacking multiple discounts.

**Sources:**  
[classes/CartRule.php:40-99](), [classes/CartRule.php:108-157](), [tests/Integration/Behaviour/Features/Context/CartRuleFeatureContext.php]()

---

## Cart Operations and Calculations

### Price and Total Calculation

PrestaShop modernized cart price calculation using the service class `PrestaShop\PrestaShop\Core\Cart\Calculator`. This class processes cart rows (`CartRow`), fees (shipping and wrapping), and applies cart rule discounts (`CartRuleCalculator`) to compute the final cart total.

Key operations:

- Rows (`CartRow`): Each product line and quantity forms a row with associated totals.
- Fees: Shipping and packaging fees handled by `Fees` object.
- Cart Rules: Applied by `CartRuleCalculator` which adjusts totals for discounts.

#### Calculator Components Table

| Component        | Class/Property            | Purpose                                           |
|------------------|---------------------------|-------------------------------------------------|
| Products         | `CartRow`                 | Represents product line with qty and price info |
| Calculator       | `Calculator`              | Main orchestrator of totals and rules           |
| Cart Rules       | `CartRuleData`            | Data container for discounts inside calculator  |
| Base Price       | `ProductCore::$price`     | Base product price before discounts              |

#### Calculation Flow

```mermaid
graph TD
    Calculator["Calculator"] --> CartRows["CartRowCollection"]
    Calculator --> CartRules["CartRuleCollection"]
    Calculator --> Fees["Fees"]
    
    CartRows --> ProductPriceCalculation["Calculate row totals"]
    CartRules --> DiscountCalculation["Calculate discounts"]
    Fees --> FeeCalculation["Calculate shipping and wrapping fees"]
    
    DiscountCalculation --> TotalCalculation["Apply discounts to row totals"]
    FeeCalculation --> TotalCalculation
    ProductPriceCalculation --> TotalCalculation
    
    TotalCalculation --> FinalTotal["Final Cart Total"]
```

The method `processCalculation()` runs the full calculation lifecycle, and `getTotal()` returns the computed total amount.

**Sources:**  
[src/Core/Cart/Calculator.php:19-228](), [classes/Cart.php:16-18](), [classes/Product.php:89-91]()

---

## Cart-to-Order Conversion and Checkout Flow

### Overview

The final stage in the shopping flow is converting the cart into an order upon checkout confirmation, primarily handled by the `PaymentModule::validateOrder()` method. This method validates the cart state, creates the order entity, applies the cart rules as order discounts, and persists related data.

### Conversion Flow

```mermaid
sequenceDiagram
    participant PM as PaymentModuleCore
    participant Cart as CartCore
    participant Order as OrderCore
    participant DB as Database
    
    PM->>Cart: Load cart (id_cart)
    PM->>Cart: getOrderTotal()
    
    alt Validation passes
        PM->>Order: new OrderCore()
        Order->>Order: copyFromCart()
        Order->>DB: INSERT INTO PREFIX_orders
        
        Note over PM, DB: OrderDetail records created for each product
        
        PM->>DB: INSERT INTO PREFIX_order_cart_rule
        PM->>Cart: delete() or mark as ordered
    else Validation fails
        PM-->>Cart: Return error
    end
```

During this process:

- Cart products become locked in the `order_detail` table.
- Cart rules are recorded in `order_cart_rule` to keep discount history.
- Cart is either deleted or flagged as ordered, terminating the session cart lifecycle.

### Checkout Step Integration

Checkout steps (e.g. `CheckoutAddressesStepCore`) handle address forms, delivery options, and progression logic of the checkout process, working closely with cart data throughout.

**Sources:**  
[classes/PaymentModule.php:192-205](), [classes/order/Order.php:10-158](), [classes/order/Order.php:172-205](), [classes/checkout/CheckoutAddressesStep.php]()

---

## Integration Points and System Map

Cart management interacts with these key subsystems:

- **Product catalog:** To retrieve product details and stock.
- **Customer system:** To obtain customer groups and discounts.
- **Shipping carriers:** To calculate delivery options and fees.
- **Discount rules:** To apply cart rules and promotions.
- **Order system:** To convert carts into finalized orders.

### Integration Diagram

```mermaid
graph TB
    CartSystem["CartCore"] --> ProductCatalog["ProductCore"]
    CartSystem --> CustomerSystem["CustomerCore"]
    CartSystem --> ShippingSystem["Carrier"]
    CartSystem --> OrderSystem["OrderCore"]
    
    ProductCatalog --> Stock["StockAvailable"]
    CustomerSystem --> Groups["Group"]
    ShippingSystem --> Zones["CarrierZone"]
    OrderSystem --> History["OrderHistory"]
```

This interconnected system enables flexible and comprehensive cart and checkout management.

**Sources:**  
[classes/Cart.php:75-77](), [classes/Product.php:67-72](), [classes/Carrier.php:1-10](), [classes/order/OrderHistory.php:1-10]()

---

# Summary

This page covered:

- The `Cart` entity's data and relationship to products, customers, addresses, and discounts.
- Product management within the cart, including additions and quantity updates.
- The `CartRule` system for managing complex discount rules including validations.
- The calculation workflow abstracted into the Calculator service class.
- The checkout and cart-to-order conversion process that concludes the shopping flow.

For detailed order processing post-conversion see [Order Creation and Payment Validation (4.2)].

---

# References and Sources

- `classes/Cart.php` lines 26-140, 93-108, 16-18  
- `classes/CartRule.php` lines 18-157, 40-99, 108-157  
- `tests/Integration/Behaviour/Features/Context/CartRuleFeatureContext.php`  
- `src/Core/Cart/Calculator.php` lines 19-228  
- `classes/Product.php` lines 74-76, 89-91  
- `classes/PaymentModule.php` lines 192-205  
- `classes/order/Order.php` lines 10-158, 172-205  
- `classes/checkout/CheckoutAddressesStep.php`  
- `classes/Customer.php:15-189`  
- `classes/Carrier.php`  
- `classes/order/OrderHistory.php`

---

# Page: Order Creation and Payment Validation

# Order Creation and Payment Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/carrier_wizard/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/carrier_wizard/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/carrier_wizard/helpers/form/form_ranges.tpl](admin-dev/themes/default/template/controllers/carrier_wizard/helpers/form/form_ranges.tpl)
- [admin-dev/themes/default/template/controllers/carrier_wizard/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/carrier_wizard/helpers/view/view.tpl)
- [admin-dev/themes/default/template/controllers/carrier_wizard/logo.tpl](admin-dev/themes/default/template/controllers/carrier_wizard/logo.tpl)
- [admin-dev/themes/default/template/controllers/carrier_wizard/summary.tpl](admin-dev/themes/default/template/controllers/carrier_wizard/summary.tpl)
- [classes/AddressFormat.php](classes/AddressFormat.php)
- [classes/Carrier.php](classes/Carrier.php)
- [classes/Country.php](classes/Country.php)
- [classes/tax/TaxCalculator.php](classes/tax/TaxCalculator.php)
- [classes/tax/TaxManagerFactory.php](classes/tax/TaxManagerFactory.php)
- [classes/tax/TaxManagerInterface.php](classes/tax/TaxManagerInterface.php)
- [classes/tax/TaxRulesTaxManager.php](classes/tax/TaxRulesTaxManager.php)
- [controllers/admin/AdminCarrierWizardController.php](controllers/admin/AdminCarrierWizardController.php)
- [controllers/admin/AdminCarriersController.php](controllers/admin/AdminCarriersController.php)
- [controllers/admin/AdminCountriesController.php](controllers/admin/AdminCountriesController.php)
- [src/Adapter/Cart/Comparator/CartProductUpdate.php](src/Adapter/Cart/Comparator/CartProductUpdate.php)
- [src/Adapter/Cart/Comparator/CartProductsComparator.php](src/Adapter/Cart/Comparator/CartProductsComparator.php)
- [src/Adapter/Order/AbstractOrderHandler.php](src/Adapter/Order/AbstractOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AbstractOrderCommandHandler.php](src/Adapter/Order/CommandHandler/AbstractOrderCommandHandler.php)
- [src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php](src/Adapter/Order/CommandHandler/AddCartRuleToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php](src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php)
- [src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php](src/Adapter/Order/CommandHandler/BulkChangeOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/CancelOrderProductHandler.php](src/Adapter/Order/CommandHandler/CancelOrderProductHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderDeliveryAddressHandler.php)
- [src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php](src/Adapter/Order/CommandHandler/ChangeOrderInvoiceAddressHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteCartRuleFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php](src/Adapter/Order/CommandHandler/DeleteProductFromOrderHandler.php)
- [src/Adapter/Order/CommandHandler/IssuePartialRefundHandler.php](src/Adapter/Order/CommandHandler/IssuePartialRefundHandler.php)
- [src/Adapter/Order/CommandHandler/IssueReturnProductHandler.php](src/Adapter/Order/CommandHandler/IssueReturnProductHandler.php)
- [src/Adapter/Order/CommandHandler/IssueStandardRefundHandler.php](src/Adapter/Order/CommandHandler/IssueStandardRefundHandler.php)
- [src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php](src/Adapter/Order/CommandHandler/ResendOrderEmailHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderShippingDetailsHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php](src/Adapter/Order/CommandHandler/UpdateOrderStatusHandler.php)
- [src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php](src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php)
- [src/Adapter/Order/OrderAmountUpdater.php](src/Adapter/Order/OrderAmountUpdater.php)
- [src/Adapter/Order/OrderDetailUpdater.php](src/Adapter/Order/OrderDetailUpdater.php)
- [src/Adapter/Order/OrderProductQuantityUpdater.php](src/Adapter/Order/OrderProductQuantityUpdater.php)
- [src/Adapter/Order/Refund/OrderProductRemover.php](src/Adapter/Order/Refund/OrderProductRemover.php)
- [src/Adapter/Order/Refund/OrderRefundCalculator.php](src/Adapter/Order/Refund/OrderRefundCalculator.php)
- [src/Adapter/Order/Refund/OrderRefundUpdater.php](src/Adapter/Order/Refund/OrderRefundUpdater.php)
- [src/Adapter/Order/Refund/OrderSlipCreator.php](src/Adapter/Order/Refund/OrderSlipCreator.php)
- [src/Adapter/Order/Refund/VoucherGenerator.php](src/Adapter/Order/Refund/VoucherGenerator.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleDiscountValueException.php)
- [src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php](src/Core/Domain/CartRule/Exception/InvalidCartRuleValueException.php)
- [src/Core/Domain/Order/Command/AbstractRefundCommand.php](src/Core/Domain/Order/Command/AbstractRefundCommand.php)
- [src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php](src/Core/Domain/Order/Command/AddCartRuleToOrderCommand.php)
- [src/Core/Domain/Order/Command/CancelOrderProductCommand.php](src/Core/Domain/Order/Command/CancelOrderProductCommand.php)
- [src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php](src/Core/Domain/Order/Command/DeleteCartRuleFromOrderCommand.php)
- [src/Core/Domain/Order/Command/IssuePartialRefundCommand.php](src/Core/Domain/Order/Command/IssuePartialRefundCommand.php)
- [src/Core/Domain/Order/Command/IssueReturnProductCommand.php](src/Core/Domain/Order/Command/IssueReturnProductCommand.php)
- [src/Core/Domain/Order/Command/IssueStandardRefundCommand.php](src/Core/Domain/Order/Command/IssueStandardRefundCommand.php)
- [src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/AddCartRuleToOrderHandlerInterface.php)
- [src/Core/Domain/Order/CommandHandler/CancelOrderProductHandlerInterface.php](src/Core/Domain/Order/CommandHandler/CancelOrderProductHandlerInterface.php)
- [src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php](src/Core/Domain/Order/CommandHandler/DeleteCartRuleFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php](src/Core/Domain/Order/Exception/DuplicateProductInOrderInvoiceException.php)
- [src/Core/Domain/Order/Exception/InvalidCancelProductException.php](src/Core/Domain/Order/Exception/InvalidCancelProductException.php)
- [src/Core/Domain/Order/Exception/InvalidOrderStateException.php](src/Core/Domain/Order/Exception/InvalidOrderStateException.php)
- [src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php](src/Core/Domain/Order/Product/Command/AddProductToOrderCommand.php)
- [src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php](src/Core/Domain/Order/Product/Command/DeleteProductFromOrderCommand.php)
- [src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/AddProductToOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/DeleteProductFromOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php](src/Core/Domain/Order/Product/CommandHandler/UpdateProductInOrderHandlerInterface.php)
- [src/Core/Domain/Order/Product/Exception/ProductException.php](src/Core/Domain/Order/Product/Exception/ProductException.php)
- [src/Core/Domain/Order/ValueObject/OrderDetailRefund.php](src/Core/Domain/Order/ValueObject/OrderDetailRefund.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CancellationFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CancellationFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/PartialRefundFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/PartialRefundFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/StandardRefundFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/StandardRefundFormDataHandler.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/CancelProductType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/CancelProductType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/order.yml](src/PrestaShopBundle/Resources/config/services/adapter/order.yml)
- [tests/Integration/Adapter/Tax/TaxComputerTest.php](tests/Integration/Adapter/Tax/TaxComputerTest.php)
- [tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderCartFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderPaymentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderRefundFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderRefundFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/OrderShippingFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/TaxFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/TaxFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_cart_rule_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature](tests/Integration/Behaviour/Features/Scenario/Cart/CartRule/BackOffice/delete_product_from_cart.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature](tests/Integration/Behaviour/Features/Scenario/Order/add_cart_rule_to_order.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature](tests/Integration/Behaviour/Features/Scenario/Order/duplicate_products.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_cancel_product.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_cancel_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_cartrule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_combination.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_ecotax_with_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_french_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_gift_cart_rule.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_invoices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_multi_shop.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_odd_tax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_shipping.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_specific_prices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/partial_refund.feature](tests/Integration/Behaviour/Features/Scenario/Order/partial_refund.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/return_product.feature](tests/Integration/Behaviour/Features/Scenario/Order/return_product.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/standard_refund.feature](tests/Integration/Behaviour/Features/Scenario/Order/standard_refund.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_prices.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_prices.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_prices_ecotax.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_prices_ecotax.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_prices_without_states.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_prices_without_states.feature)
- [tests/Integration/Behaviour/Features/Scenario/Tax/tax_management.feature](tests/Integration/Behaviour/Features/Scenario/Tax/tax_management.feature)
- [tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php](tests/Unit/Adapter/Cart/Comparator/CartProductsComparatorTest.php)

</details>



This page explains how orders are created in PrestaShop through the payment validation process, focusing on the `PaymentModule::validateOrder()` method, order state management, and the hooks executed during order creation. For cart management details, see page 4.1. For order administration and document generation, see page 4.3.

---

## PaymentModule::validateOrder() Overview

The `PaymentModule::validateOrder()` method is the central entry point for order creation in PrestaShop. Payment modules call this method after receiving payment confirmation from the payment gateway. The method handles the entire transformation from a `Cart` to one or more `Order` entities, ensuring validation, entity creation, hook execution, and user notification.

```php
public function validateOrder(
    $id_cart,
    $id_order_state,
    $amount_paid,
    $payment_method = 'Unknown',
    $message = null,
    $extra_vars = [],
    $currency_special = null,
    $dont_touch_amount = false,
    $secure_key = false,
    Shop $shop = null,
    string $order_reference = null
)
```

### Order Creation Flow

The following diagram illustrates the high-level flow during order creation triggered by `validateOrder()` showing the key phases and hooks.

```mermaid
flowchart TD
    PaymentModule["PaymentModule::validateOrder()"] --> HookBefore["Hook::exec('actionValidateOrderBefore')"]
    HookBefore --> Validation["Cart and Payment Validation"]
    Validation --> CartRuleCheck["Validate CartRules"]
    CartRuleCheck --> RefGen["Order::generateReference()"]
    RefGen --> CreateOrder["createOrderFromCart()"]
    CreateOrder --> Order["Order Object Created"]
    CreateOrder --> OrderDetail["OrderDetail Records Created"]
    CreateOrder --> OrderCarrier["OrderCarrier Created"]
    CreateOrder --> OrderPayment["OrderPayment Linked"]
    Order --> OrderHistory["OrderHistory::changeIdOrderState()"]
    OrderHistory --> HookValidate["Hook::exec('actionValidateOrder')"]
    HookValidate --> Email["Send confirmation email"]
    Email --> HookAfter["Hook::exec('actionValidateOrderAfter')"]
```

**Key Points:**
- The method validates cart, customer, amounts, and payment module state.
- It supports multi-shipment orders by splitting products by package.
- Hooks allow extensions before and after the order creation.
- Order reference generation ensures unique tracking across related orders.

Sources: [classes/PaymentModule.php:192-211](), [classes/PaymentModule.php:227-233](), [classes/PaymentModule.php:355-411](), [classes/PaymentModule.php:819-824]()

---

## Payment Validation and Cart Verification

Before creating an order, `validateOrder()` performs crucial validation steps to ensure data integrity and payment correctness.

### Validation Algorithm

```mermaid
sequenceDiagram
    participant PM as PaymentModuleCore
    participant Cart as CartCore
    participant CartRule as CartRuleCore
    participant Context as Context
    participant OrderState as OrderState
    
    PM->>Context: Load cart, customer, currency, shop
    PM->>Cart: Validate cart is loaded
    PM->>Cart: cart->OrderExists() check
    alt Cart invalid or already ordered
        PM->>PM: throw PrestaShopException
    end
    
    PM->>PM: Verify secure_key matches
    alt Secure key mismatch
        PM->>PM: throw PrestaShopException
    end
    
    PM->>OrderState: Load and validate order state
    
    PM->>CartRule: Validate all CartRules in cart
    loop For each CartRule in cart
        PM->>CartRule: checkValidity()
        alt CartRule invalid
            PM->>Cart: removeCartRule()
        end
    end
    
    PM->>PM: Check $amount_paid matches cart total
    alt Amount mismatch and status is logable
        PM->>PM: Set id_order_state to PS_OS_ERROR constant
    end
```

### Validation Details

| Validation Step             | Code Reference                         | Effect on Failure                |
|----------------------------|--------------------------------------|---------------------------------|
| PaymentModule active        | [classes/PaymentModule.php:213-215]()| Returns false                   |
| Cart is loaded and valid    | [classes/PaymentModule.php:256-263]()| Throws PrestaShopException      |
| Secure key matches          | [classes/PaymentModule.php:266-268]()| Throws PrestaShopException      |
| Valid OrderState ID         | [classes/PaymentModule.php:271-273]()| Throws PrestaShopException      |
| Valid Cart Rules            | [classes/PaymentModule.php:316-340]()| Removes invalid CartRule        |
| Paid amount matches Cart    | [classes/PaymentModule.php:343-350]()| Changes order state to error    |

The removal of invalid cart rules ensures that corrupt or expired discounts do not invalidate the order creation. The status `PS_OS_ERROR` indicates a problem in payment amount or cart validation.

Sources: [classes/PaymentModule.php:256-350](), [classes/CartRule.php:108-157]()

---

## Cart to Order Conversion

Once validations pass, the cart is converted into one or more orders depending on delivery packages (multi-shipment support).

### Package Handling and Order Creation

- The cart’s delivery options define packages, each with a distinct shipping address and carrier.
- For each package:
  - Extract involved products.
  - Create a new `Order` object populated with the cart and package data.
  - Insert detailed records (`OrderDetail`) for each product.
  - Update stock quantities if the order state is “logable” (indicating stock movement).
  - Create `OrderCarrier` information linking shipments to carriers.
  - Create `OrderPayment` records if payment amount is greater than zero and state is paid.

```mermaid
flowchart TD
    createOrder["createOrderFromCart()"] --> NewOrder["new Order()"]
    NewOrder --> PopulateFields["Populate Order fields (customer, addresses, currency, totals)"]
    PopulateFields --> OrderAdd["Insert order into DB (order->add())"]
    OrderAdd --> CreateDetails["Create OrderDetail records"]
    CreateDetails --> LoopProducts["Loop over products in package"]
    LoopProducts --> OrderDetail["new OrderDetail()"]
    OrderDetail --> SetPrices["Set product pricing, quantities, and discounts"]
    SetPrices --> DetailAdd["orderDetail->add()"]
    DetailAdd --> UpdateStock["Update StockAvailable if needed"]
    UpdateStock --> CreateCarrier["Create OrderCarrier record"]
    CreateCarrier --> ReturnData["Return order and details for further processing"]
```

This process encapsulates the transformation of cart data to persistent order data. The method ensures integrity and consistency vis-à-vis customer, addresses, and payment information.

Sources: [classes/PaymentModule.php:444-734](), [classes/order/Order.php:172-242](), [classes/order/OrderDetail.php:1-50]()

---

## Order Entity Structure

Understanding the data model of the order and related entities is crucial for grasping the order lifecycle.

### Order Class Overview

The `Order` class represents a customer order and is stored primarily in `ps_orders`. It includes:

| Field              | Type   | Description                      |
|--------------------|--------|--------------------------------|
| `id_order`         | int    | Primary order identifier        |
| `reference`        | string | Shared order reference          |
| `id_customer`      | int    | Customer ID                    |
| `id_cart`          | int    | Originating cart ID             |
| `current_state`    | int    | Current `OrderState` ID         |
| `total_paid`       | float  | Total amount paid               |
| `module`           | string | Payment module name             |

### Related Entities

- `OrderDetail`: Line items representing individual products with quantity and prices.
- `OrderCarrier`: Shipping method details per order.
- `OrderHistory`: Tracks order state changes.
- `OrderPayment`: Payment records linked to orders.

```mermaid
classDiagram
    class OrderCore {
        +int id_cart
        +int id_customer
        +int current_state
        +string reference
        +float total_paid
        +add()
    }
    class OrderDetailCore {
        +int id_order
        +int product_id
        +string product_name
        +int product_quantity
    }
    class OrderHistoryCore {
        +int id_order
        +int id_order_state
        +changeIdOrderState()
    }
    class OrderPaymentCore {
        +string order_reference
        +float amount
        +string transaction_id
    }
    class CartCore {
        +int id_cart
        +OrderExists()
    }

    OrderCore "1" -- "*" OrderDetailCore : contains
    OrderCore "1" -- "*" OrderHistoryCore : tracks
    OrderCore "1" -- "1" CartCore : originates_from
    OrderCore "*" -- "1" OrderPaymentCore : paid_by
```

Sources: [classes/order/Order.php:10-168](), [install-dev/data/db_structure.sql:1262-1311](), [install-dev/data/db_structure.sql:131-163]()

---

## Order State Management

`OrderState` entities define lifecycle stages (e.g., "Payment accepted", "Shipped", "Delivered"). Order state management is crucial for stock handling, notifications, and invoicing.

### State Transition Handling

When order state changes (via `OrderHistory::changeIdOrderState()`), several actions occur:

- Determine old and new order states.
- If new state is "logable" and old was not, stock quantities are decreased.
- If moving from "logable" to non-logable, stock is replenished.
- If the new state triggers invoice creation, generate invoice and link payments.
- Send notification emails if configured.
- Execute hooks to allow module actions on state change.

```mermaid
flowchart TD
    Start["OrderHistory::changeIdOrderState()"] --> LoadStates["Load old and new OrderState"]
    LoadStates --> HookUpdate["Hook::exec('actionOrderStatusUpdate')"]
    HookUpdate --> CheckLogable{"Is logable status changing?"}

    CheckLogable -->|Becoming logable| DecreaseStock["Decrease StockAvailable for products"]
    CheckLogable -->|Becoming non-logable| IncreaseStock["Increase StockAvailable for products"]

    DecreaseStock --> CheckInvoice{"Does new state trigger invoice?"}
    CheckInvoice -->|Yes| SetInvoice["order->setInvoice()"]

    SetInvoice --> CheckPaid{"Does new state mark order as paid?"}
    CheckPaid -->|Yes| AddPayment["Add OrderPayment record"]

    AddPayment --> SendEmail{"Does new state send email?"}
    SendEmail -->|Yes| Email["Send status email to customer"]
```

This process ensures synchronization between order states, stock levels, invoicing, and communications.

Sources: [classes/order/OrderHistory.php:83-115](), [classes/order/OrderHistory.php:143-274](), [classes/PaymentModule.php:759-770]()

---

## Back Office Order Management

Orders can be modified post-creation via the Back Office (BO). This is implemented with Symfony-based command handlers following CQRS principles.

### Command Handlers

- **AddProductToOrderHandler**: Adds a new product to an existing order. The handler:
  - Loads order and cart.
  - Adds product to cart.
  - Creates associated `OrderDetail` line(s).
  - Updates totals and invoices.
  - Validates stock and duplicate product constraints.

- **UpdateProductInOrderHandler**: Updates quantity and pricing of existing products in order details, also managing shipment quantities if the improved shipment feature flag is enabled.

- **OrderAmountUpdater**: Service class invoked to synchronize order totals after modifications, including recalculating discounts, cart rules, and shipping costs.

```mermaid
sequenceDiagram
    participant Admin as AdminInterface
    participant Handler as AddProductToOrderHandler
    participant Cart as CartCore
    participant Comparator as CartProductsComparator
    participant Updater as OrderAmountUpdater

    Admin->>Handler: handle(AddProductToOrderCommand)
    Handler->>Cart: add product to cart
    Handler->>Comparator: compare products before/after
    Handler->>Handler: identify created/updated products
    Handler->>OrderDetail: create OrderDetail entries
    Handler->>Updater: update order amounts and invoices
    Updater->>Admin: return success/failure result
```

Sources: [src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php:73-131](), [src/Adapter/Order/OrderAmountUpdater.php:59-84](), [src/PrestaShopBundle/Resources/config/services/adapter/order.yml:5-52]()

---

## Testing Order Behavior

PrestaShop uses Behat for integration testing of the order lifecycle. These context classes simulate both customer and administrative actions to verify business logic correctness.

### Key Test Contexts

- `OrderFeatureContext`: Implements test steps for order scenarios, including order creation from back office, status updates, and payments.

- `CartFeatureContext`: Manages cart state enabling creation, updating, and manipulation before order is generated.

These are used to ensure the `validateOrder()` process and subsequent order operations work as expected.

Sources:  
[tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php:92-177]()  
[tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature:1-72]()  
[tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php:1-168]()

---

# Summary Diagram: Order Creation and Payment Validation Overview (Mapping System Concepts to Code Entities)

```mermaid
graph TD
    subgraph System_Participants
        CartSystem["Cart (CartCore)"]
        PaymentSystem["Payment Gateway / Module"]
        OrderSystem["Order (OrderCore) & Details"]
        BackOffice["Back Office Management"]
    end

    subgraph Code_Entities
        PaymentModule["PaymentModule::validateOrder()"]
        CartClass["Cart Class (classes/Cart.php)"]
        CartRuleClass["CartRule Class (classes/CartRule.php)"]
        OrderClass["Order Class (classes/Order.php)"]
        OrderDetail["OrderDetail (classes/OrderDetail.php)"]
        OrderHistory["OrderHistory (classes/OrderHistory.php)"]
        OrderPayment["OrderPayment (classes/OrderPayment.php)"]
        AddProductHandler["AddProductToOrderHandler"]
        UpdateProductHandler["UpdateProductInOrderHandler"]
        AmountUpdater["OrderAmountUpdater"]
    end

    PaymentSystem -->|Confirm payment| PaymentModule
    PaymentModule -->|Load Cart| CartClass
    PaymentModule -->|Check CartRules| CartRuleClass
    PaymentModule -->|Generate reference & Create order(s)| OrderClass
    OrderClass --> OrderDetail
    OrderClass --> OrderHistory
    OrderClass --> OrderPayment

    BackOffice --> AddProductHandler
    BackOffice --> UpdateProductHandler
    AddProductHandler --> CartClass
    AddProductHandler --> AmountUpdater
    UpdateProductHandler --> AmountUpdater

    AmountUpdater --> OrderClass
```

This diagram presents the interplay between domain system participants (customer cart, payment modules, orders) and their corresponding core code entities and handlers that implement order creation, validation, and management.

---

# Additional Notes

- **Hooks:** Critical hooks during order creation are `actionValidateOrderBefore`, `actionValidateOrder`, and `actionValidateOrderAfter`. They allow modules to inject logic or modify order data in the process.

- **Multi-shipment Support:** Orders can be split into multiple shipments/packages, each triggering its own `Order` entity but sharing the same `reference` for grouping.

- **Stock Management:** Stock is only updated when the order state is marked as "logable". The state transition engine handles adding/removing stock and sending notifications.

- **Back Office Order Modification:** Supports adding, updating, or removing products in orders and recalculates totals and taxes accordingly.

- **Feature Flags:** New features like improved shipment handling are guarded by feature flags checked in handlers.

---

Sources:  
- [classes/PaymentModule.php:192-350]()  
- [classes/PaymentModule.php:355-824]()  
- [classes/order/Order.php:10-242]()  
- [classes/order/OrderDetail.php:1-50]()  
- [classes/order/OrderHistory.php:83-274]()  
- [src/Adapter/Order/CommandHandler/AddProductToOrderHandler.php:1-183]()  
- [src/Adapter/Order/OrderAmountUpdater.php:39-190]()  
- [src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php:1-120]()  
- [tests/Integration/Behaviour/Features/Context/Domain/OrderFeatureContext.php]()  
- [tests/Integration/Behaviour/Features/Context/Domain/CartFeatureContext.php]()  
- [tests/Integration/Behaviour/Features/Scenario/Order/order_from_bo.feature]()  
- [src/PrestaShopBundle/Resources/config/services/adapter/order.yml]()

---

# Page: Order Management and Document Generation

# Order Management and Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/.stylelintrc](admin-dev/themes/new-theme/.stylelintrc)
- [admin-dev/themes/new-theme/js/fos_js_routes.json](admin-dev/themes/new-theme/js/fos_js_routes.json)
- [admin-dev/themes/new-theme/scss/components/_button.scss](admin-dev/themes/new-theme/scss/components/_button.scss)
- [admin-dev/themes/new-theme/scss/components/_button_groups.scss](admin-dev/themes/new-theme/scss/components/_button_groups.scss)
- [admin-dev/themes/new-theme/scss/components/_tinymce.scss](admin-dev/themes/new-theme/scss/components/_tinymce.scss)
- [admin-dev/themes/new-theme/scss/pages/product/_product_light_list.scss](admin-dev/themes/new-theme/scss/pages/product/_product_light_list.scss)
- [classes/order/OrderSlip.php](classes/order/OrderSlip.php)
- [classes/pdf/HTMLTemplate.php](classes/pdf/HTMLTemplate.php)
- [classes/pdf/HTMLTemplateDeliverySlip.php](classes/pdf/HTMLTemplateDeliverySlip.php)
- [classes/pdf/HTMLTemplateInvoice.php](classes/pdf/HTMLTemplateInvoice.php)
- [classes/pdf/HTMLTemplateOrderReturn.php](classes/pdf/HTMLTemplateOrderReturn.php)
- [classes/pdf/HTMLTemplateOrderSlip.php](classes/pdf/HTMLTemplateOrderSlip.php)
- [classes/pdf/HTMLTemplateSupplyOrderForm.php](classes/pdf/HTMLTemplateSupplyOrderForm.php)
- [classes/pdf/PDF.php](classes/pdf/PDF.php)
- [classes/pdf/PDFGenerator.php](classes/pdf/PDFGenerator.php)
- [js/tiny_mce/plugins/anchor/plugin.min.js](js/tiny_mce/plugins/anchor/plugin.min.js)
- [js/tiny_mce/skins/prestashop/content.min.css](js/tiny_mce/skins/prestashop/content.min.css)
- [pdf/delivery-slip.tpl](pdf/delivery-slip.tpl)
- [pdf/footer.tpl](pdf/footer.tpl)
- [pdf/header.tpl](pdf/header.tpl)
- [pdf/invoice-b2b.tpl](pdf/invoice-b2b.tpl)
- [pdf/invoice.note-tab.tpl](pdf/invoice.note-tab.tpl)
- [pdf/invoice.payment-tab.tpl](pdf/invoice.payment-tab.tpl)
- [pdf/invoice.product-tab.tpl](pdf/invoice.product-tab.tpl)
- [pdf/invoice.shipping-tab.tpl](pdf/invoice.shipping-tab.tpl)
- [pdf/invoice.style-tab.tpl](pdf/invoice.style-tab.tpl)
- [pdf/invoice.summary-tab.tpl](pdf/invoice.summary-tab.tpl)
- [pdf/invoice.tax-tab.tpl](pdf/invoice.tax-tab.tpl)
- [pdf/invoice.total-tab.tpl](pdf/invoice.total-tab.tpl)
- [pdf/invoice.tpl](pdf/invoice.tpl)
- [pdf/order-return.tpl](pdf/order-return.tpl)
- [pdf/order-slip.tpl](pdf/order-slip.tpl)
- [pdf/pagination.tpl](pdf/pagination.tpl)
- [pdf/supply-order-footer.tpl](pdf/supply-order-footer.tpl)
- [pdf/supply-order-header.tpl](pdf/supply-order-header.tpl)
- [pdf/supply-order.tpl](pdf/supply-order.tpl)
- [src/Adapter/Address/AddressFormatter.php](src/Adapter/Address/AddressFormatter.php)
- [src/Adapter/Attribute/AbstractAttributeHandler.php](src/Adapter/Attribute/AbstractAttributeHandler.php)
- [src/Adapter/Attribute/CommandHandler/BulkDeleteAttributeHandler.php](src/Adapter/Attribute/CommandHandler/BulkDeleteAttributeHandler.php)
- [src/Adapter/Attribute/CommandHandler/DeleteAttributeHandler.php](src/Adapter/Attribute/CommandHandler/DeleteAttributeHandler.php)
- [src/Adapter/Cart/QueryHandler/GetCartForViewingHandler.php](src/Adapter/Cart/QueryHandler/GetCartForViewingHandler.php)
- [src/Adapter/Customer/CustomerDataProvider.php](src/Adapter/Customer/CustomerDataProvider.php)
- [src/Adapter/Module/ModuleHtmlAuthorizationChecker.php](src/Adapter/Module/ModuleHtmlAuthorizationChecker.php)
- [src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php](src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php)
- [src/Adapter/Order/QueryHandler/GetOrderProductsForViewingHandler.php](src/Adapter/Order/QueryHandler/GetOrderProductsForViewingHandler.php)
- [src/Adapter/Product/Grid/Data/Factory/ProductLightGridDataFactoryDecorator.php](src/Adapter/Product/Grid/Data/Factory/ProductLightGridDataFactoryDecorator.php)
- [src/Core/Address/AddressFormatterInterface.php](src/Core/Address/AddressFormatterInterface.php)
- [src/Core/Domain/Cart/Query/GetCartForViewing.php](src/Core/Domain/Cart/Query/GetCartForViewing.php)
- [src/Core/Domain/Cart/QueryHandler/GetCartForViewingHandlerInterface.php](src/Core/Domain/Cart/QueryHandler/GetCartForViewingHandlerInterface.php)
- [src/Core/Domain/Cart/QueryResult/CartView.php](src/Core/Domain/Cart/QueryResult/CartView.php)
- [src/Core/Domain/Exception/InvalidSortingException.php](src/Core/Domain/Exception/InvalidSortingException.php)
- [src/Core/Domain/Order/Query/GetOrderForViewing.php](src/Core/Domain/Order/Query/GetOrderForViewing.php)
- [src/Core/Domain/Order/Query/GetOrderProductsForViewing.php](src/Core/Domain/Order/Query/GetOrderProductsForViewing.php)
- [src/Core/Domain/Order/QueryHandler/GetOrderForViewingHandlerInterface.php](src/Core/Domain/Order/QueryHandler/GetOrderForViewingHandlerInterface.php)
- [src/Core/Domain/Order/QueryResult/OrderCustomerForViewing.php](src/Core/Domain/Order/QueryResult/OrderCustomerForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderForViewing.php](src/Core/Domain/Order/QueryResult/OrderForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderInvoiceAddressForViewing.php](src/Core/Domain/Order/QueryResult/OrderInvoiceAddressForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderProductCustomizationForViewing.php](src/Core/Domain/Order/QueryResult/OrderProductCustomizationForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderProductForViewing.php](src/Core/Domain/Order/QueryResult/OrderProductForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderReturnForViewing.php](src/Core/Domain/Order/QueryResult/OrderReturnForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderReturnsForViewing.php](src/Core/Domain/Order/QueryResult/OrderReturnsForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderShippingAddressForViewing.php](src/Core/Domain/Order/QueryResult/OrderShippingAddressForViewing.php)
- [src/Core/Domain/ValueObject/QuerySorting.php](src/Core/Domain/ValueObject/QuerySorting.php)
- [src/Core/Grid/Action/AbstractGridAction.php](src/Core/Grid/Action/AbstractGridAction.php)
- [src/Core/Grid/Action/Row/AbstractRowAction.php](src/Core/Grid/Action/Row/AbstractRowAction.php)
- [src/Core/Grid/Action/Row/AccessibilityChecker/PrintDeliverySlipAccessibilityChecker.php](src/Core/Grid/Action/Row/AccessibilityChecker/PrintDeliverySlipAccessibilityChecker.php)
- [src/Core/Grid/Action/Row/AccessibilityChecker/PrintInvoiceAccessibilityChecker.php](src/Core/Grid/Action/Row/AccessibilityChecker/PrintInvoiceAccessibilityChecker.php)
- [src/Core/Grid/Action/Row/RowActionCollection.php](src/Core/Grid/Action/Row/RowActionCollection.php)
- [src/Core/Grid/Action/Row/RowActionCollectionInterface.php](src/Core/Grid/Action/Row/RowActionCollectionInterface.php)
- [src/Core/Grid/Action/Row/RowActionInterface.php](src/Core/Grid/Action/Row/RowActionInterface.php)
- [src/Core/Grid/Action/Row/Type/Category/DeleteCategoryRowAction.php](src/Core/Grid/Action/Row/Type/Category/DeleteCategoryRowAction.php)
- [src/Core/Grid/Action/Row/Type/Customer/DeleteCustomerRowAction.php](src/Core/Grid/Action/Row/Type/Customer/DeleteCustomerRowAction.php)
- [src/Core/Grid/Action/Row/Type/LinkRowAction.php](src/Core/Grid/Action/Row/Type/LinkRowAction.php)
- [src/Core/Grid/Action/Row/Type/SubmitRowAction.php](src/Core/Grid/Action/Row/Type/SubmitRowAction.php)
- [src/Core/Grid/Column/Type/Category/CategoryPositionColumn.php](src/Core/Grid/Column/Type/Category/CategoryPositionColumn.php)
- [src/Core/Grid/Column/Type/Common/ChoiceColumn.php](src/Core/Grid/Column/Type/Common/ChoiceColumn.php)
- [src/Core/Grid/Column/Type/Common/LinkColumn.php](src/Core/Grid/Column/Type/Common/LinkColumn.php)
- [src/Core/Grid/Data/Factory/OrderGridDataFactory.php](src/Core/Grid/Data/Factory/OrderGridDataFactory.php)
- [src/Core/Grid/Definition/Factory/DeleteActionTrait.php](src/Core/Grid/Definition/Factory/DeleteActionTrait.php)
- [src/Core/Grid/Definition/Factory/Monitoring/AbstractProductGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/Monitoring/AbstractProductGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/OrderGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/OrderGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/ProductLightGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ProductLightGridDefinitionFactory.php)
- [src/Core/Grid/Query/OrderQueryBuilder.php](src/Core/Grid/Query/OrderQueryBuilder.php)
- [src/Core/Grid/Query/ProductLightQueryBuilder.php](src/Core/Grid/Query/ProductLightQueryBuilder.php)
- [src/PrestaShopBundle/Command/APIClientCommand.php](src/PrestaShopBundle/Command/APIClientCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Order/CartController.php](src/PrestaShopBundle/Controller/Admin/Sell/Order/CartController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php](src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/carts.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/carts.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/orders.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/orders.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/cart.yml](src/PrestaShopBundle/Resources/config/services/adapter/cart.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/link.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/link.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/submit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/submit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/action.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/action.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/choice.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/choice.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link_group.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link_group.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/light_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/light_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/cart_summary.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/cart_summary.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/customer_information.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/customer_information.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/order_information.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/Blocks/View/order_information.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/view.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Cart/view.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/update_customer_address_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/update_customer_address_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/update_shipping_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/update_shipping_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/view_all_messages_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/view_all_messages_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/customer.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/customer.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/header.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/header.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/merchandise_returns.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/merchandise_returns.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/order_actions.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/order_actions.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/payments_alert.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/payments_alert.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/products.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/products.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/shipping.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/shipping.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/view.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/view.html.twig)
- [tests/Integration/Behaviour/Features/Context/Configuration/CommonConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/CommonConfigurationFeatureContext.php)
- [tests/Integration/Core/Grid/Query/OrderQueryBuilderTest.php](tests/Integration/Core/Grid/Query/OrderQueryBuilderTest.php)
- [tests/Unit/Core/Search/Builder/RequestFiltersBuilderTest.php](tests/Unit/Core/Search/Builder/RequestFiltersBuilderTest.php)
- [tests/Unit/Core/Search/Builder/TypedBuilder/ProductCombinationFiltersBuilderTest.php](tests/Unit/Core/Search/Builder/TypedBuilder/ProductCombinationFiltersBuilderTest.php)

</details>



This document describes the order management system in the PrestaShop back office, focusing on order history, status changes, invoice/delivery slip generation, and the handling of order documents and refunds. It covers the administrative interfaces, domain logic, PDF document templates, and includes details about order product management and refund handling.

For the initial order creation and payment validation flow, see [Order Creation and Payment Validation](4.2).

---

## Overview of Order Management and Document Generation

Order management is orchestrated primarily by the `OrderController` in the Symfony-based admin backend. It handles HTTP requests related to order viewing, status updates, product modifications, discount management, payment recording, and document generation (invoice, delivery slip).

The system applies a CQRS pattern where commands and queries are separated into objects dispatched via handlers that implement business logic, often relying on legacy ObjectModel classes for data persistence.

### High-Level Data Flow

```mermaid
flowchart TD
    subgraph "Admin Request Handling"
        AR[Admin HTTP Request] --> OC["OrderController"]
        OC --> |"viewAction()"| GVOQ["GetOrderForViewing (Query)"]
        OC --> |"updateStatusAction()"| USOC["UpdateOrderStatus (Command)"]
        OC --> |"generateInvoicePdfAction()"| PDFG["PDF Generation"]
        OC --> |"generateDeliverySlipPdfAction()"| PDFG
        OC --> |"addPaymentAction()"| AddPayC["AddPaymentCommand"]
        OC --> |"addCartRuleAction()"| AddCartRuleC["AddCartRuleToOrderCommand"]
    end

    subgraph "Domain Layer (CQRS Handlers)"
        GVOQ --> GVOH["GetOrderForViewingHandler"]
        USOC --> USOH["UpdateOrderStatusHandler"]
        AddPayC --> APH["AddPaymentHandler"]
        AddCartRuleC --> ACRH["AddCartRuleToOrderHandler"]
        GVOH --> OrderVM["OrderForViewing (view model)"]
    end

    subgraph "Legacy Persistence Layer"
        GVOH --> OrderOM["Order (ObjectModel)"]
        USOH --> OrderHistoryOM["OrderHistory (ObjectModel)"]
        OrderHistoryOM --> DB[(Database)]
        OrderOM --> DB
    end

    subgraph "PDF Document Generation"
        PDFG --> HTD["HTMLTemplate (Invoice, DeliverySlip, OrderSlip)"]
        HTD --> SmartyTpl["Smarty Templates (pdf/*.tpl)"]
        HTD --> PDFGen["PDFGenerator (TCPDF Wrapper)"]
        PDFGen --> FileOutput["PDF Binary Output"]
    end

    OrderVM --> OC

    OrderHistoryOM --> |"Change triggers invoice flag"| OrderInvoiceOM["OrderInvoice record"]
```

The controller separates read queries (e.g. fetching order details for view) and commands (status changes, adding payments) to dedicated handlers, following domain-driven design principles.

Sources:
- [src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php:60-120]()
- [src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php:80-170]()
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/orders.yml:20-80]()

---

## Order View Page Architecture

The order view page in the admin panel is composed of several Twig templates, each responsible for rendering a specific section of the interface. The data is provided through the `OrderForViewing` query result object, which aggregates rich information about the order, including products, customer, payments, discounts, addresses, shipments, and documents.

### Key UI Components and Corresponding Templates

| UI Component               | Twig Template Path                                         | Data Source Object(s)                   |
|----------------------------|-----------------------------------------------------------|----------------------------------------|
| Header & Basic Info        | `Admin/Sell/Order/Order/Blocks/View/header.html.twig`      | `OrderForViewing`                      |
| Products List              | `Admin/Sell/Order/Order/Blocks/View/products.html.twig`    | List of `OrderProductForViewing`       |
| Product Row Detail         | `Admin/Sell/Order/Order/Blocks/View/product.html.twig`     | `OrderProductForViewing`                |
| Customer Info              | `Admin/Sell/Order/Order/Blocks/View/customer.html.twig`    | `OrderCustomerForViewing`               |
| Payment History            | `Admin/Sell/Order/Order/Blocks/View/payments.html.twig`   | `OrderPayment`                         |
| Order Documents & History  | `Admin/Sell/Order/Order/Blocks/View/details.html.twig`     | `OrderInvoice`, `OrderSlip`            |
| Order Messages             | `Admin/Sell/Order/Order/Blocks/View/messages.html.twig`    | Customer messages linked to the order |

The product list supports pagination and dynamic actions such as adding, editing, or deleting products when the order is not yet delivered.

The templates handle conditional display for tax inclusion, available quantity, shipment details, and invoice association.

Sources:
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/view.html.twig:12-56]()
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/products.html.twig:6-95]()
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product.html.twig:1-130]()

---

## Document Generation System

PrestaShop produces several kinds of order-related PDF documents: invoices, delivery slips, and credit slips. These PDFs are generated via a layered template system:

- **Core classes** inherit from an abstract `HTMLTemplate` base, using Smarty templates for layout.
- **PDF generation** is done through the `PDFGenerator` wrapper around the TCPDF library.
- Triggering PDF generation normally occurs upon order status changes with appropriate flags or explicit admin action.

### Document Types, Core Classes, and Smarty Templates

| Document Type     | Core Class                   | Trigger/Use Case                       | Smarty Template           |
|-------------------|------------------------------|-------------------------------------|---------------------------|
| Invoice           | `HTMLTemplateInvoice`        | Order status with invoice flag      | `pdf/invoice.tpl`         |
| Delivery Slip     | `HTMLTemplateDeliverySlip`   | Order status with delivery flag     | `pdf/delivery-slip.tpl`   |
| Credit Slip       | `HTMLTemplateOrderSlip`      | Refunds or cancellations            | `pdf/order-slip.tpl`      |

### PDF Generation Flow

1. The admin controller calls the PDF service requesting a document for an order or shipment.
2. The `PDF` class instantiates the appropriate `HTMLTemplate` subclass with order data and Smarty engine.
3. The template class builds the HTML content, formatting addresses, products, taxes, and other information.
4. TCPDF converts the HTML into a PDF binary stream.
5. The PDF is sent to the browser or stored.

```mermaid
sequenceDiagram
    participant AdminCtr as Admin OrderController
    participant PDF as PDF (Core Service)
    participant HTI as HTMLTemplateInvoice (Extends HTMLTemplate)
    participant Smarty as Smarty Engine
    participant TCPDF as TCPDF Library

    AdminCtr->>PDF: requestInvoicePDF(OrderInvoice)
    PDF->>HTI: new HTMLTemplateInvoice(OrderInvoice, Smarty)
    HTI->>HTI: getContent() // Compose HTML using Smarty templates and order data
    HTI->>Smarty: render() // Renders HTML parts from templates
    Smarty-->>HTI: HTML string
    HTI-->>PDF: HTML string
    PDF->>TCPDF: generate PDF from HTML
    TCPDF-->>AdminCtr: PDF binary output
```

### Invoice Template Details

The `HTMLTemplateInvoice` class computes dynamic column widths in the product table based on discounts and tax settings. It loads order data, customer info, and carrier information during construction for rendering.

The class ensures graceful fallback for the shop logo and address and supports override with theme-specific Smarty templates.

Sources:
- [classes/pdf/PDF.php:25-70]()
- [classes/pdf/HTMLTemplateInvoice.php:10-68]()
- [pdf/invoice.tpl:1-121]()
- [classes/pdf/HTMLTemplate.php:1-233]()

---

## Order History and Status Management

Order historic states are tracked in `OrderHistory` ObjectModel instances. The admin interface allows changing order statuses, which triggers events that may affect invoice or delivery slips creation.

- Status changes dispatch commands such as `UpdateOrderStatus`.
- When a new state has an invoice or delivery flag, corresponding order documents entries are generated.
- Administrators can resend order confirmation emails or add internal notes via commands handled in the controller.

### Order History Data Flow

```mermaid
flowchart TD
    OV["Order (ObjectModel)"] --> OH["OrderHistory (ObjectModel)"]
    OH --> DB[(Database)]
    OH --> |"Trigger invoice/delivery flag"| OI["OrderInvoice (ObjectModel)"] & ODS["OrderDeliverySlip"]
    OH --> Event["Dispatch Order State Changed Event"]
```

Sources:
- [src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php:120-230]()
- [src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php:70-170]()

---

## Refunds, Credit Slips, and Product Cancellations

PrestaShop supports various refund mechanisms:

- **Full and Partial Refunds:** Return funds and optionally restock items.
- **Product Cancellation:** Cancel specific products in an order if not shipped.
- **Credit Slips** (Order Slips) are issued as evidence of refunds and are implemented as a specialized document based on invoices.

The credit slip PDF is generated by `HTMLTemplateOrderSlip`, which extends `HTMLTemplateInvoice` but overrides content to reflect refund totals, credit slip numbering, and uses the `order-slip.tpl` Smarty template.

### Refund Document Template Example (`HTMLTemplateOrderSlip`)

- Loads refunded products for the slip.
- Calculates updated totals, shipping costs, and applied cart rules.
- Renders addresses and customer information.
- The template can display partial refunds with line-item detail.

Sources:
- [classes/order/OrderSlip.php:35-75]()
- [classes/pdf/HTMLTemplateOrderSlip.php:9-160]()
- [pdf/order-slip.tpl:1-92]()

---

## Technical Implementation Highlights

### GetOrderForViewingHandler

This handler composes the `OrderForViewing` data by loading and formatting:

- Order details and associated products.
- Customer and addresses, formatted with configured address formats.
- Carrier and shipment details.
- Discounts applied and payment history.
- Constructs price formatting with locale information and taxation method.

It uses dependency injection for localization, translation, shipment repository, and data providers.

Example fragment for tax method formatting:

```php
$isTaxIncluded = ($taxCalculationMethod == PS_TAX_INC);
$taxMethod = $isTaxIncluded
    ? $this->translator->trans('Tax included', [], 'Admin.Global')
    : $this->translator->trans('Tax excluded', [], 'Admin.Global');
```

Sources:
- [src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php:160-170]()

### Twig Templates

The product block templates use conditional columns for stock location, refunded quantities, and shipment info (improved shipment feature flag).

Pagination is implemented for the product list on large orders, with AJAX updates on page change.

Sources:
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/products.html.twig:40-95]()
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product.html.twig:1-130]()

---

## Admin Routing and API Endpoints

Order management routes utilize Symfony routing definitions with legacy controller compatibility, exposing actions for viewing orders, generating PDFs, changing statuses, exporting data, and more.

### Selected Routes for Order Management

| Route Name                            | HTTP Method | Path                                 | Controller Method                    | Purpose                         |
|-------------------------------------|-------------|-------------------------------------|------------------------------------|--------------------------------|
| `admin_orders_index`                 | GET         | `/`                                 | `OrderController::indexAction`     | List orders                    |
| `admin_orders_view`                  | GET, POST   | `/{orderId}/view`                   | `OrderController::viewAction`      | View detailed order page       |
| `admin_orders_generate_invoice_pdf` | GET         | `/{orderId}/generate-invoice-pdf`  | `OrderController::generateInvoicePdfAction` | Generate order invoice PDF    |
| `admin_orders_generate_delivery_slip_pdf` | GET   | `/{orderId}/generate-delivery-slip-pdf` | `OrderController::generateDeliverySlipPdfAction` | Generate delivery slip PDF|
| `admin_orders_update_status`        | POST        | `/{orderId}/status`                 | `OrderController::updateStatusAction` | Change order status           |
| `admin_orders_add_payment`           | POST       | `/{orderId}/payment`                | `OrderController::addPaymentAction` | Add payment to order          |
| `admin_orders_add_cart_rule`        | POST        | `/{orderId}/cart-rules`             | `OrderController::addCartRuleAction` | Add discount cart rule to order|

The routes are also exposed as API endpoints for possible programmatic management.

Sources:
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/orders.yml:1-218]()
- [admin-dev/themes/new-theme/js/fos_js_routes.json]()

---

# Summary

Order management and document generation are core back office features in PrestaShop. The system relies on CQRS for orderly data flow, separates commands and queries with clear handler classes, and uses legacy ObjectModel persistence for orders and related entities.

The generation of invoices, delivery slips, and credit slips is performed by specialized Smarty-based HTML template classes that generate PDF documents through TCPDF wrappers.

Admin users can view detailed order data, modify product lines, manage discounts, add payments, and trigger document generation seamlessly via the Symfony admin controllers and UI templates. The architecture cleanly separates concerns and leverages PrestaShop's extensibility features to allow customization of order-related documents and flows.

---

### Sources
- `src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php:1-104, 60-230`()
- `src/Adapter/Order/QueryHandler/GetOrderForViewingHandler.php:1-174`()
- `classes/pdf/HTMLTemplateInvoice.php:10-140`()
- `classes/pdf/HTMLTemplateOrderSlip.php:9-160`()
- `pdf/invoice.tpl:1-122`()
- `pdf/order-slip.tpl:1-100`()
- `src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/view.html.twig:12-56`()
- `src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/products.html.twig:6-95`()
- `src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/product.html.twig:1-130`()
- `src/PrestaShopBundle/Resources/config/routing/admin/sell/orders/orders.yml:1-218`()
- `admin-dev/themes/new-theme/js/fos_js_routes.json`()

---

# Page: Shipment Management

# Shipment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/pages/order/OrderViewPageMap.ts](admin-dev/themes/new-theme/js/pages/order/OrderViewPageMap.ts)
- [admin-dev/themes/new-theme/js/pages/order/split-shipment-manager.ts](admin-dev/themes/new-theme/js/pages/order/split-shipment-manager.ts)
- [admin-dev/themes/new-theme/js/pages/order/view.ts](admin-dev/themes/new-theme/js/pages/order/view.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-prices-refresher.ts](admin-dev/themes/new-theme/js/pages/order/view/order-prices-refresher.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-product-add-autocomplete.ts](admin-dev/themes/new-theme/js/pages/order/view/order-product-add-autocomplete.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-product-add.ts](admin-dev/themes/new-theme/js/pages/order/view/order-product-add.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-product-edit.ts](admin-dev/themes/new-theme/js/pages/order/view/order-product-edit.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-product-renderer.ts](admin-dev/themes/new-theme/js/pages/order/view/order-product-renderer.ts)
- [admin-dev/themes/new-theme/js/pages/order/view/order-view-page.ts](admin-dev/themes/new-theme/js/pages/order/view/order-view-page.ts)
- [admin-dev/themes/new-theme/scss/components/_skeleton.scss](admin-dev/themes/new-theme/scss/components/_skeleton.scss)
- [admin-dev/themes/new-theme/scss/pages/orders/_orders_shipment.scss](admin-dev/themes/new-theme/scss/pages/orders/_orders_shipment.scss)
- [admin-dev/themes/new-theme/scss/pages/orders/orders.scss](admin-dev/themes/new-theme/scss/pages/orders/orders.scss)
- [src/Adapter/Carrier/QueryHandler/GetAvailableCarriersHandler.php](src/Adapter/Carrier/QueryHandler/GetAvailableCarriersHandler.php)
- [src/Adapter/Form/ChoiceProvider/AvailableCarriersForShipmentChoiceProvider.php](src/Adapter/Form/ChoiceProvider/AvailableCarriersForShipmentChoiceProvider.php)
- [src/Adapter/Order/Repository/OrderDetailRepository.php](src/Adapter/Order/Repository/OrderDetailRepository.php)
- [src/Adapter/Product/QueryHandler/SearchProductsHandler.php](src/Adapter/Product/QueryHandler/SearchProductsHandler.php)
- [src/Adapter/Shipment/CommandHandler/AddProductToShipmentHandler.php](src/Adapter/Shipment/CommandHandler/AddProductToShipmentHandler.php)
- [src/Adapter/Shipment/CommandHandler/EditShipmentHandler.php](src/Adapter/Shipment/CommandHandler/EditShipmentHandler.php)
- [src/Adapter/Shipment/CommandHandler/SwitchShipmentCarrierHandler.php](src/Adapter/Shipment/CommandHandler/SwitchShipmentCarrierHandler.php)
- [src/Adapter/Shipment/OrderShipmentService.php](src/Adapter/Shipment/OrderShipmentService.php)
- [src/Adapter/Shipment/QueryHandler/GetShipmentsForOrderDetailHandler.php](src/Adapter/Shipment/QueryHandler/GetShipmentsForOrderDetailHandler.php)
- [src/Adapter/Shipment/QueryHandler/ListAvailableShipmentsForProductHandler.php](src/Adapter/Shipment/QueryHandler/ListAvailableShipmentsForProductHandler.php)
- [src/Adapter/Zone/Repository/ZoneRepository.php](src/Adapter/Zone/Repository/ZoneRepository.php)
- [src/Core/Domain/Carrier/Exception/CarrierConstraintException.php](src/Core/Domain/Carrier/Exception/CarrierConstraintException.php)
- [src/Core/Domain/Carrier/Query/GetAvailableCarriers.php](src/Core/Domain/Carrier/Query/GetAvailableCarriers.php)
- [src/Core/Domain/Carrier/QueryResult/CarrierSummary.php](src/Core/Domain/Carrier/QueryResult/CarrierSummary.php)
- [src/Core/Domain/Carrier/QueryResult/GetCarriersResult.php](src/Core/Domain/Carrier/QueryResult/GetCarriersResult.php)
- [src/Core/Domain/Carrier/ValueObject/CarrierConstraints.php](src/Core/Domain/Carrier/ValueObject/CarrierConstraints.php)
- [src/Core/Domain/Carrier/ValueObject/CarrierReferenceId.php](src/Core/Domain/Carrier/ValueObject/CarrierReferenceId.php)
- [src/Core/Domain/Order/Exception/OrderDetailNotFoundException.php](src/Core/Domain/Order/Exception/OrderDetailNotFoundException.php)
- [src/Core/Domain/Product/Combination/Exception/CannotGenerateCombinationException.php](src/Core/Domain/Product/Combination/Exception/CannotGenerateCombinationException.php)
- [src/Core/Domain/Product/Query/SearchProducts.php](src/Core/Domain/Product/Query/SearchProducts.php)
- [src/Core/Domain/Product/QueryResult/FoundProduct.php](src/Core/Domain/Product/QueryResult/FoundProduct.php)
- [src/Core/Domain/Product/ValueObject/ProductQuantity.php](src/Core/Domain/Product/ValueObject/ProductQuantity.php)
- [src/Core/Domain/Shipment/Command/AddProductToShipment.php](src/Core/Domain/Shipment/Command/AddProductToShipment.php)
- [src/Core/Domain/Shipment/Command/DeleteProductFromShipment.php](src/Core/Domain/Shipment/Command/DeleteProductFromShipment.php)
- [src/Core/Domain/Shipment/Command/EditShipment.php](src/Core/Domain/Shipment/Command/EditShipment.php)
- [src/Core/Domain/Shipment/Command/SwitchShipmentCarrierCommand.php](src/Core/Domain/Shipment/Command/SwitchShipmentCarrierCommand.php)
- [src/Core/Domain/Shipment/CommandHandler/AddProductToShipmentHandlerInterface.php](src/Core/Domain/Shipment/CommandHandler/AddProductToShipmentHandlerInterface.php)
- [src/Core/Domain/Shipment/CommandHandler/DeleteProductFromShipmentHandlerInterface.php](src/Core/Domain/Shipment/CommandHandler/DeleteProductFromShipmentHandlerInterface.php)
- [src/Core/Domain/Shipment/CommandHandler/EditShipmentHandlerInterface.php](src/Core/Domain/Shipment/CommandHandler/EditShipmentHandlerInterface.php)
- [src/Core/Domain/Shipment/CommandHandler/SwitchShipmentCarrierHandlerInterface.php](src/Core/Domain/Shipment/CommandHandler/SwitchShipmentCarrierHandlerInterface.php)
- [src/Core/Domain/Shipment/Exception/CannotSaveShipmentException.php](src/Core/Domain/Shipment/Exception/CannotSaveShipmentException.php)
- [src/Core/Domain/Shipment/Query/GetShipmentsForOrderDetail.php](src/Core/Domain/Shipment/Query/GetShipmentsForOrderDetail.php)
- [src/Core/Domain/Shipment/Query/ListAvailableShipmentsForProduct.php](src/Core/Domain/Shipment/Query/ListAvailableShipmentsForProduct.php)
- [src/Core/Domain/Shipment/QueryHandler/GetShipmentsForOrderDetailHandlerInterface.php](src/Core/Domain/Shipment/QueryHandler/GetShipmentsForOrderDetailHandlerInterface.php)
- [src/Core/Domain/Shipment/QueryHandler/ListAvailableShipmentsForProductHandlerInterface.php](src/Core/Domain/Shipment/QueryHandler/ListAvailableShipmentsForProductHandlerInterface.php)
- [src/Core/Domain/Shipment/QueryResult/ShipmentForOrderDetail.php](src/Core/Domain/Shipment/QueryResult/ShipmentForOrderDetail.php)
- [src/Core/Domain/Shipment/QueryResult/ShipmentsForProduct.php](src/Core/Domain/Shipment/QueryResult/ShipmentsForProduct.php)
- [src/Core/Domain/Shipment/ValueObject/OrderDetailId.php](src/Core/Domain/Shipment/ValueObject/OrderDetailId.php)
- [src/Core/Form/ChoiceProvider/AttributeGroupChoiceProvider.php](src/Core/Form/ChoiceProvider/AttributeGroupChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ShipmentFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ShipmentFormDataProvider.php)
- [src/Core/Grid/Definition/Factory/SearchEngineGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/SearchEngineGridDefinitionFactory.php)
- [src/PrestaShopBundle/Entity/Repository/AttributeGroupRepository.php](src/PrestaShopBundle/Entity/Repository/AttributeGroupRepository.php)
- [src/PrestaShopBundle/Entity/Repository/AttributeRepository.php](src/PrestaShopBundle/Entity/Repository/AttributeRepository.php)
- [src/PrestaShopBundle/Entity/Repository/ShipmentRepository.php](src/PrestaShopBundle/Entity/Repository/ShipmentRepository.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/AddProductRowType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/AddProductRowType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/EditShipmentType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/EditShipmentType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/MergeShipmentType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/MergeShipmentType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/ProductSplitType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/ProductSplitType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/SplitShipmentType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/Shipment/SplitShipmentType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/shipment.yml](src/PrestaShopBundle/Resources/config/services/adapter/shipment.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/zone.yml](src/PrestaShopBundle/Resources/config/services/adapter/zone.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/common.yml](src/PrestaShopBundle/Resources/config/services/bundle/common.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/repository.yml](src/PrestaShopBundle/Resources/config/services/bundle/repository.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/Blocks/change_countries_zone_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Country/Blocks/change_countries_zone_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/add_product_skeleton.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/add_product_skeleton.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/edit_shipment_skeleton.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/edit_shipment_skeleton.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/split_shipment_skeleton.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/Skeletons/split_shipment_skeleton.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/add_product_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/add_product_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/edit_product_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/edit_product_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/edit_shipping_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/edit_shipping_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/merge_shipment_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/merge_shipment_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/split_shipment_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/Modal/split_shipment_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/add_product_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/add_product_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/add_product_row.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/add_product_row.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/edit_product_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/edit_product_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/edit_shipment_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/edit_shipment_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/merge_shipment_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/merge_shipment_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/split_shipment_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/split_shipment_form.html.twig)
- [tests/Integration/Behaviour/Features/Context/Domain/ShipmentFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/ShipmentFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_available.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_available.feature)
- [tests/Integration/Behaviour/Features/Scenario/Shipment/products_with_different_carriers.feature](tests/Integration/Behaviour/Features/Scenario/Shipment/products_with_different_carriers.feature)
- [tests/Integration/Behaviour/Features/Scenario/Shipment/shipment.feature](tests/Integration/Behaviour/Features/Scenario/Shipment/shipment.feature)
- [tests/Unit/Core/Domain/Carrier/ValueObject/CarrierReferenceIdTest.php](tests/Unit/Core/Domain/Carrier/ValueObject/CarrierReferenceIdTest.php)

</details>



The shipment management system in PrestaShop has been evolved to support advanced fulfillment scenarios, including splitting orders into multiple shipments, merging products across shipments, and handling multi-carrier orders. This system is designed to enhance flexibility and granularity in order fulfillment logistics, decoupling shipments from the legacy single-shipment-per-order constraint.

---

## Overview and Purpose

PrestaShop’s improved shipment system allows merchants to:

- Create multiple shipments for a single order.
- Split products in existing shipments into new shipments.
- Merge products from one shipment into another.
- Change carriers at the shipment level.
- Handle multi-carrier orders seamlessly.

This document explains the system’s architecture, data flow, key classes and commands, and how these features integrate with frontend components for comprehensive order shipment management.

---

## Core Architecture

The shipment management subsystem is implemented using the **CQRS (Command Query Responsibility Segregation)** pattern and forms part of the **Order** domain. Commands mutate state, and queries retrieve shipment data, providing clear separation of concerns.

### Key Entities and Repositories

- **Shipment Entity**
  - Represents an individual shipment attached to an order.
  - Contains data such as carrier, shipment products, tracking numbers, and states.
  
- **ShipmentRepository**
  - Central persistence layer component for shipment-related data.
  - Supports CRUD operations, shipment lookup by order, order detail, or carrier, and quantity updates for shipment products.
  - Handles logical deletion of shipments and shipment products.
  
- **OrderCarrier (Legacy)**
  - Legacy entity for linking a full order to a single carrier remains for backward compatibility but is superseded by shipment-level carrier association in improved shipment mode.

### Feature Flag

All advanced shipment features (splitting, merging, multiple shipments for one order) are controlled by **`FEATURE_FLAG_IMPROVED_SHIPMENT`**. When enabled:

- Orders utilize a one-to-many relationship with shipments.
- The UI exposes shipment-specific actions.
- Command handlers process shipments individually rather than treating all order products as a single shipment package.

### Service Registration and Dependency Injection

The shipment-related command/query handlers and services are registered in the service container (`src/PrestaShopBundle/Resources/config/services/adapter/shipment.yml`). This allows automatic wiring and utilization by the command bus and controller actions.

---

## Shipment Lifecycle and Data Flow

Shipments evolve from an order through creation and modification commands. The system tracks product quantities per shipment and synchronizes changes with order shipping data.

### Order to Shipments Relationship

- An Order may have zero, one, or multiple Shipments.
- Each Shipment:
  - Is associated with one Carrier entity.
  - Holds a list of products (order details) and their quantities specific to the shipment.
  - Has shipping costs, tracking, and state info.
  
### Command Queries and Handlers Overview

| Feature                         | Command/Query                                   | Handler                                                |
| -------------------------------|-----------------------------------------------|-------------------------------------------------------|
| Create shipment                | `CreateShipment`                               | `CreateShipmentHandler`                                |
| Edit shipment details          | `EditShipment`                                 | `EditShipmentHandler`                                  |
| Split shipment                | `SplitShipment`                                | `SplitShipmentHandler`                                 |
| Merge products into shipment  | `MergeProductsToShipment`                       | `MergeProductsToShipmentHandler`                       |
| Switch shipment carrier       | `SwitchShipmentCarrierCommand`                  | `SwitchShipmentCarrierHandler`                         |
| Delete product from shipment  | `DeleteProductFromShipment`                     | `DeleteProductFromShipmentHandler`                     |
| Get shipments of order        | `GetOrderShipments`                            | `GetOrderShipmentsHandler`                             |
| List shipments for order detail | `GetShipmentsForOrderDetail`                    | `GetShipmentsForOrderDetailHandler`                    |
| Get shipment products         | `GetShipmentProducts`                          | `GetShipmentProductsHandler`                           |
| List available shipments for a product | `ListAvailableShipmentsForProduct`                | `ListAvailableShipmentsForProductHandler`             |

### Sample Command Usage Example: Create Shipment

When a shipment is created, the `CreateShipment` command is dispatched via the Command Bus, where it handles finding the order, carrier, and product, then persists a new shipment accordingly.

Behavior test example:

```php
// tests/Integration/Behaviour/Features/Context/Domain/ShipmentFeatureContext.php:44-66
public function createShipment(string $orderReference, string $carrierReference, string $productName, int $quantity): void
{
    $orderId = $this->referenceToId($orderReference);
    $carrierId = $this->referenceToId($carrierReference);
    $productId = 0;
    $order = new Order($orderId);
    foreach ($order->getOrderDetailList() as $orderDetail) {
        if ($orderDetail['product_name'] === $productName) {
            $productId = (int) $orderDetail['product_id'];
            break;
        }
    }
    $shipmentId = $this->getCommandBus()->handle(
        new CreateShipment($orderId, $carrierId, $productId, $quantity)
    );
    SharedStorage::getStorage()->set('new_shipment', $shipmentId);
}
```

---

## Data Flow Diagram: Order to Shipments and Quantity Sync

```mermaid
sequenceDiagram
    participant OrderCtrl as OrderController
    participant CmdBus as CommandBus
    participant UpdateHandler as UpdateProductInOrderHandler
    participant ShipmentUpdater as ShipmentProductQuantityUpdater
    participant ShipRepo as ShipmentRepository

    OrderCtrl->>CmdBus: Dispatch(UpdateProductInOrderCommand)
    CmdBus->>UpdateHandler: handle(command)
    UpdateHandler-->>ShipmentUpdater: updateShipmentQuantity(orderDetailId, quantities)
    ShipmentUpdater->>ShipRepo: Persist updated shipment product quantities
    UpdateHandler->>CmdBus: Dispatch(UpdateOrderShippingDetailsCommand)
    CmdBus->>ShipRepo: Update shipment tracking, carrier info
```

---

## ShipmentRepository Details

The `ShipmentRepository` plays a fundamental role in persistence and querying shipments, implemented with Doctrine ORM:

- Finds shipments by order ID, carrier ID, or shipment ID.
- Retrieves shipments with computed package weight and carrier metadata.
- Updates quantities of products per shipment.
- Handles logical deletion of shipments/products.
- Supports bulk operations like deleting empty shipments for an order.

Some key methods:

```php
// src/PrestaShopBundle/Entity/Repository/ShipmentRepository.php:20-117
public function findByOrderId(int $orderId);
public function findByOrderIdAndOrderDetailId(int $orderId, int $orderDetailId): array;
public function save(Shipment $shipment): int;
public function updateShipmentProductQuantity(int $shipmentId, int $orderDetailId, int $quantity): void;
public function deleteEmptyShipmentByOrder(int $orderId): void;
```

---

## Handling Multi-Carrier Orders

Orders containing products requiring shipment via different carriers are supported by:

- Assigning carriers at the shipment level rather than the order level.
- UI and command handlers that allow switching shipment carriers (`SwitchShipmentCarrierCommand`).
- Query handlers determine available carriers for a product and allow correct assignment [src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php:17]().
- Shipping costs and taxes are recalculated per shipment.

---

## Shipment Quantity Management

The `ShipmentProductQuantityUpdater` ensures the quantities assigned to each shipment align with the total ordered quantity. On quantity change commands, it updates shipment product quantities while maintaining consistency.

Class diagram snippet:

```mermaid
classDiagram
    class UpdateProductInOrderCommand {
        +int orderId
        +int orderDetailId
        +map shipmentsQuantities
        +getQuantity()
    }
    class ShipmentProductQuantityUpdater {
        +updateShipmentQuantity(orderDetailId, quantities)
    }
    class OrderProductQuantityUpdater {
        +update(order, orderDetail, totalQuantity, invoice)
    }

    UpdateProductInOrderCommand --> ShipmentProductQuantityUpdater : shipment quantities
    UpdateProductInOrderCommand --> OrderProductQuantityUpdater : total quantity
```

---

## Frontend Integration

### Templates

- The order product list view (`products.html.twig`) dynamically adapts based on the feature flag:
  - If improved shipment is enabled, multi-shipment product controls are shown.
  - Otherwise, legacy single shipment logic applies.

- The shipment management forms use Twig blocks with dedicated modals for splitting and merging shipments.

### JavaScript Components

- **OrderProductAutocomplete (`order-product-add-autocomplete.ts`)** provides product search with shipment and carrier selection, respecting enabled shipments.

- **SplitShipmentManager (`split-shipment-manager.ts`)**
  - Listens for split shipment modal triggers.
  - Requests split form content via AJAX with product quantities and carriers.
  - Manages form submission and validation for splitting shipment products.

- **OrderProductEdit (`order-product-edit.ts`)**
  - Manages product details editing within orders.
  - Handles quantity distribution changes across shipments when multiple shipments are enabled.

These scripts communicate with backend AJAX endpoints to fetch and modify shipment data dynamically, resulting in a responsive admin user experience.

---

## Shipment Split and Merge Workflow

### Splitting a Shipment

1. Admin triggers split shipment modal on a shipment.
2. SplitShipmentManager fetches the current shipment details and available quantities.
3. The admin selects quantities and optionally changes carriers for the new shipment.
4. The form submits `SplitShipment` command to backend.
5. Backend validates quantities, creates new shipment, transfers products, and updates repositories.

### Merging Products Between Shipments

1. Admin selects products and a target shipment to merge into.
2. `MergeProductsToShipment` command updates shipment products by merging quantities.
3. The new shipment’s carrier and quantities adjust accordingly.

---

## Summary Diagram: Shipment Domain to Code Entity Mapping

```mermaid
graph TD
  OST[Order Shipping Tracking] -->|Uses| CmdBus[Command Bus]
  
  subgraph Domain Commands
    CreateShipmentCmd["CreateShipment"]
    EditShipmentCmd["EditShipment"]
    SplitShipmentCmd["SplitShipment"]
    MergeProductsCmd["MergeProductsToShipment"]
    SwitchCarrierCmd["SwitchShipmentCarrierCommand"]
  end
  
  subgraph Handlers
    CreateShipmentHandler["CreateShipmentHandler"]
    EditShipmentHandler["EditShipmentHandler"]
    SplitShipmentHandler["SplitShipmentHandler"]
    MergeProductsHandler["MergeProductsToShipmentHandler"]
    SwitchCarrierHandler["SwitchShipmentCarrierHandler"]
  end
  
  subgraph Persistence Layer
    ShipmentRepo["ShipmentRepository"]
  end
  
  OST --> CmdBus
  CmdBus --> CreateShipmentCmd --> CreateShipmentHandler --> ShipmentRepo
  CmdBus --> EditShipmentCmd --> EditShipmentHandler --> ShipmentRepo
  CmdBus --> SplitShipmentCmd --> SplitShipmentHandler --> ShipmentRepo
  CmdBus --> MergeProductsCmd --> MergeProductsHandler --> ShipmentRepo
  CmdBus --> SwitchCarrierCmd --> SwitchCarrierHandler --> ShipmentRepo
```

---

## Summary Diagram: Frontend to Shipment Backend Interaction

```mermaid
sequenceDiagram
    participant AdminUI as Admin UI (Order View Page)
    participant JS as JavaScript Components
    participant Router as Symfony Controller Router
    participant ShipmentCtrl as OrderController (Shipment Actions)
    participant CmdBus as CommandBus
    participant Repo as ShipmentRepository

    AdminUI->>JS: Triggers create/split/merge shipment modals
    JS->>Router: Calls AJAX endpoints (e.g. admin_orders_create_shipment)
    Router->>ShipmentCtrl: Executes shipment command actions
    ShipmentCtrl->>CmdBus: Dispatch Create/Edit/Split/Merge commands
    CmdBus->>Repo: Persist shipment changes
    Repo-->>ShipmentCtrl: Return success
    ShipmentCtrl-->>Router: Return AJAX response
    Router-->>JS: Return updated shipment data
    JS-->>AdminUI: Update shipment UI dynamically
```

---

## References and Sources

```plaintext
- Shipment domain commands and command handlers: src/PrestaShopBundle/Resources/config/services/adapter/shipment.yml:1-38
- ShipmentRepository methods and implementation: src/PrestaShopBundle/Entity/Repository/ShipmentRepository.php:10-216
- ShipmentFeatureContext usage and shipment command tests: tests/Integration/Behaviour/Features/Context/Domain/ShipmentFeatureContext.php:44-146
- Shipment product autocomplete and handling JS: admin-dev/themes/new-theme/js/pages/order/view/order-product-add-autocomplete.ts:1-201
- SplitShipmentManager JS for shipment splitting UI flow: admin-dev/themes/new-theme/js/pages/order/split-shipment-manager.ts:1-215
- OrderProductEdit JS managing shipment quantity editing: admin-dev/themes/new-theme/js/pages/order/view/order-product-edit.ts:1-197
- Shipment management routing & controller usage: src/PrestaShopBundle/Controller/Admin/Sell/Order/OrderController.php:50-80 (implied)
- Shipment and order synchronization logic: src/Adapter/Order/CommandHandler/UpdateProductInOrderHandler.php:80-100
```

---

# Conclusion

PrestaShop’s shipment management subsystem provides a robust architecture and comprehensive tooling to handle complex shipment needs. By embracing CQRS and feature flags, it permits advanced scenarios like multi-carrier handling, product shipment splitting, and merging. The layered design and seamless frontend-backend integration allow administrators to efficiently manage shipments with fine-grained control.

---

# Page: Customer Accounts and Customer Service

# Customer Accounts and Customer Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/access/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/access/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/list/list_header.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/options/options.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/options/options.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/message.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/message.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/modal.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/modal.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/timeline_item.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/timeline_item.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/view.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/message.tpl](admin-dev/themes/default/template/controllers/customer_threads/message.tpl)
- [admin-dev/themes/default/template/controllers/return/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/return/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/shop/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/shop/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/shop/helpers/list/list_action_delete.tpl](admin-dev/themes/default/template/controllers/shop/helpers/list/list_action_delete.tpl)
- [admin-dev/themes/new-theme/js/app/utils/table-sorting.ts](admin-dev/themes/new-theme/js/app/utils/table-sorting.ts)
- [admin-dev/themes/new-theme/js/pages/customer-preferences/customer-preferences-map.ts](admin-dev/themes/new-theme/js/pages/customer-preferences/customer-preferences-map.ts)
- [admin-dev/themes/new-theme/js/pages/customer-preferences/index.ts](admin-dev/themes/new-theme/js/pages/customer-preferences/index.ts)
- [admin-dev/themes/new-theme/js/pages/customer/CustomerForm.ts](admin-dev/themes/new-theme/js/pages/customer/CustomerForm.ts)
- [admin-dev/themes/new-theme/js/pages/customer/customer-form-map.ts](admin-dev/themes/new-theme/js/pages/customer/customer-form-map.ts)
- [admin-dev/themes/new-theme/js/pages/customer/form.ts](admin-dev/themes/new-theme/js/pages/customer/form.ts)
- [admin-dev/themes/new-theme/js/pages/customer/index.ts](admin-dev/themes/new-theme/js/pages/customer/index.ts)
- [classes/Mail.php](classes/Mail.php)
- [classes/PrestaShopLogger.php](classes/PrestaShopLogger.php)
- [classes/order/OrderMessage.php](classes/order/OrderMessage.php)
- [classes/order/OrderReturn.php](classes/order/OrderReturn.php)
- [classes/order/OrderReturnState.php](classes/order/OrderReturnState.php)
- [classes/order/OrderState.php](classes/order/OrderState.php)
- [controllers/admin/AdminAccessController.php](controllers/admin/AdminAccessController.php)
- [controllers/admin/AdminCustomerThreadsController.php](controllers/admin/AdminCustomerThreadsController.php)
- [controllers/admin/AdminPdfController.php](controllers/admin/AdminPdfController.php)
- [controllers/admin/AdminReturnController.php](controllers/admin/AdminReturnController.php)
- [controllers/front/AddressesController.php](controllers/front/AddressesController.php)
- [controllers/front/AttachmentController.php](controllers/front/AttachmentController.php)
- [controllers/front/ContactController.php](controllers/front/ContactController.php)
- [controllers/front/DiscountController.php](controllers/front/DiscountController.php)
- [controllers/front/GetFileController.php](controllers/front/GetFileController.php)
- [controllers/front/GuestTrackingController.php](controllers/front/GuestTrackingController.php)
- [controllers/front/HistoryController.php](controllers/front/HistoryController.php)
- [controllers/front/IdentityController.php](controllers/front/IdentityController.php)
- [controllers/front/OrderConfirmationController.php](controllers/front/OrderConfirmationController.php)
- [controllers/front/OrderDetailController.php](controllers/front/OrderDetailController.php)
- [controllers/front/OrderFollowController.php](controllers/front/OrderFollowController.php)
- [controllers/front/OrderReturnController.php](controllers/front/OrderReturnController.php)
- [controllers/front/OrderSlipController.php](controllers/front/OrderSlipController.php)
- [controllers/front/PasswordController.php](controllers/front/PasswordController.php)
- [controllers/front/PdfInvoiceController.php](controllers/front/PdfInvoiceController.php)
- [controllers/front/PdfOrderReturnController.php](controllers/front/PdfOrderReturnController.php)
- [controllers/front/PdfOrderSlipController.php](controllers/front/PdfOrderSlipController.php)
- [install-dev/data/xml/configuration.xml](install-dev/data/xml/configuration.xml)
- [src/Adapter/Address/CommandHandler/AddCustomerAddressHandler.php](src/Adapter/Address/CommandHandler/AddCustomerAddressHandler.php)
- [src/Adapter/Address/CommandHandler/AddManufacturerAddressHandler.php](src/Adapter/Address/CommandHandler/AddManufacturerAddressHandler.php)
- [src/Adapter/Address/CommandHandler/EditCustomerAddressHandler.php](src/Adapter/Address/CommandHandler/EditCustomerAddressHandler.php)
- [src/Adapter/Address/CommandHandler/EditManufacturerAddressHandler.php](src/Adapter/Address/CommandHandler/EditManufacturerAddressHandler.php)
- [src/Adapter/Address/QueryHandler/GetManufacturerAddressForEditingHandler.php](src/Adapter/Address/QueryHandler/GetManufacturerAddressForEditingHandler.php)
- [src/Adapter/Customer/CommandHandler/AddCustomerHandler.php](src/Adapter/Customer/CommandHandler/AddCustomerHandler.php)
- [src/Adapter/Customer/CommandHandler/EditCustomerHandler.php](src/Adapter/Customer/CommandHandler/EditCustomerHandler.php)
- [src/Adapter/Customer/QueryHandler/GetCustomerForEditingHandler.php](src/Adapter/Customer/QueryHandler/GetCustomerForEditingHandler.php)
- [src/Adapter/Form/ChoiceProvider/GroupByIdChoiceProvider.php](src/Adapter/Form/ChoiceProvider/GroupByIdChoiceProvider.php)
- [src/Core/Domain/Address/Command/AddManufacturerAddressCommand.php](src/Core/Domain/Address/Command/AddManufacturerAddressCommand.php)
- [src/Core/Domain/Address/Command/EditCustomerAddressCommand.php](src/Core/Domain/Address/Command/EditCustomerAddressCommand.php)
- [src/Core/Domain/Address/Command/EditManufacturerAddressCommand.php](src/Core/Domain/Address/Command/EditManufacturerAddressCommand.php)
- [src/Core/Domain/Address/CommandHandler/EditCustomerAddressHandlerInterface.php](src/Core/Domain/Address/CommandHandler/EditCustomerAddressHandlerInterface.php)
- [src/Core/Domain/Address/QueryResult/EditableManufacturerAddress.php](src/Core/Domain/Address/QueryResult/EditableManufacturerAddress.php)
- [src/Core/Domain/Customer/Command/AddCustomerCommand.php](src/Core/Domain/Customer/Command/AddCustomerCommand.php)
- [src/Core/Domain/Customer/Command/EditCustomerCommand.php](src/Core/Domain/Customer/Command/EditCustomerCommand.php)
- [src/Core/Domain/Customer/CommandHandler/AddCustomerHandlerInterface.php](src/Core/Domain/Customer/CommandHandler/AddCustomerHandlerInterface.php)
- [src/Core/Domain/Customer/Exception/DuplicateCustomerEmailException.php](src/Core/Domain/Customer/Exception/DuplicateCustomerEmailException.php)
- [src/Core/Domain/Customer/QueryResult/EditableCustomer.php](src/Core/Domain/Customer/QueryResult/EditableCustomer.php)
- [src/Core/Domain/Customer/ValueObject/Birthday.php](src/Core/Domain/Customer/ValueObject/Birthday.php)
- [src/Core/Form/IdentifiableObject/DataHandler/AddressFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/AddressFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CustomerFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CustomerFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ManufacturerAddressFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ManufacturerAddressFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/AddressFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/AddressFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CustomerFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CustomerFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ManufacturerAddressFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ManufacturerAddressFormDataProvider.php)
- [src/Core/Grid/Data/Factory/LogDataFactory.php](src/Core/Grid/Data/Factory/LogDataFactory.php)
- [src/Core/Grid/Data/Factory/ProfileGridDataFactoryDecorator.php](src/Core/Grid/Data/Factory/ProfileGridDataFactoryDecorator.php)
- [src/Core/Grid/Definition/Factory/AddressGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/AddressGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/CustomerGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CustomerGridDefinitionFactory.php)
- [src/Core/Grid/Query/LogQueryBuilder.php](src/Core/Grid/Query/LogQueryBuilder.php)
- [src/Core/Search/Filters/AddressFilters.php](src/Core/Search/Filters/AddressFilters.php)
- [src/Core/Util/DateTime/DateTime.php](src/Core/Util/DateTime/DateTime.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Address/AddressController.php](src/PrestaShopBundle/Controller/Admin/Sell/Address/AddressController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Customer/CustomerController.php](src/PrestaShopBundle/Controller/Admin/Sell/Customer/CustomerController.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Address/CustomerAddressType.php](src/PrestaShopBundle/Form/Admin/Sell/Address/CustomerAddressType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Address/ManufacturerAddressType.php](src/PrestaShopBundle/Form/Admin/Sell/Address/ManufacturerAddressType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Customer/CustomerType.php](src/PrestaShopBundle/Form/Admin/Sell/Customer/CustomerType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Customer/GenderType.php](src/PrestaShopBundle/Form/Admin/Sell/Customer/GenderType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Customer/GroupType.php](src/PrestaShopBundle/Form/Admin/Sell/Customer/GroupType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/customer/addresses.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/customer/addresses.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/customer/customers.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/customer/customers.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/customer.yml](src/PrestaShopBundle/Resources/config/services/adapter/customer.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/bulk_action.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/bulk_action.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/date_time.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/date_time.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/employee_name_with_avatar.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/employee_name_with_avatar.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/customer_preferences_general.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/customer_preferences_general.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/customer_preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/customer_preferences.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Address/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Address/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Address/Blocks/required_fields.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Address/Blocks/required_fields.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Address/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Address/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Address/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Address/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/Index/required_fields.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/Index/required_fields.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/index.html.twig)
- [tests/Unit/Classes/MailSmtpTlsTest.php](tests/Unit/Classes/MailSmtpTlsTest.php)
- [tests/Unit/Core/Domain/Customer/ValueObject/BirthdayTest.php](tests/Unit/Core/Domain/Customer/ValueObject/BirthdayTest.php)
- [tests/Unit/Core/Domain/Customer/ValueObject/FirstNameTest.php](tests/Unit/Core/Domain/Customer/ValueObject/FirstNameTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CustomerFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CustomerFormDataProviderTest.php)
- [tests/Unit/Core/Util/DateTime/DateTimeTest.php](tests/Unit/Core/Util/DateTime/DateTimeTest.php)

</details>



This documentation section presents a technical overview of the customer accounts management and customer service features implemented in PrestaShop. It covers the customer and address data models, administrative controllers for managing customer threads (support tickets), merchandise return handling, and the transactional email sending system. The detailed description covers key classes, data flow, and integrations between frontend and backend components to support the customer lifecycle and support workflows.

---

## 1. Customer and Address Models and Administration

### Customer Model and Administration

The customer entity is a core business object representing the shopper. Customer data includes personal information, account status (guest or registered), and associations to addresses and orders. The Admin area provides controllers to create, update, and list customers, with fine-grained permissions and bulk operations.

- The `CustomerController` in the PrestaShop Symfony Admin Bundle (`src/PrestaShopBundle/Controller/Admin/Sell/Customer/CustomerController.php`) manages the "Sell > Customers" page, including listing with filters, creating, editing, and deleting customers. It integrates with the domain layer and CQRS queries/commands to ensure clean separation of concerns.
- Forms for customer create/edit are defined through Symfony Forms, e.g. `CustomerType` (`src/PrestaShopBundle/Form/Admin/Sell/Customer/CustomerType.php`), implementing validation rules and optionally supporting features like B2B fields or partner offers.
- Required fields and private notes on customer accounts are also managed via commands in the domain layer.

The customer model supports guest accounts as well as full registered customers. Guest accounts are a lightweight customer type without a password but linked to orders.

### Address Model and Administration

Addresses are associated with customers and represent shipping and invoice locations.

- Address administration is similarly handled in the Symfony Admin Bundle under `src/PrestaShopBundle/Controller/Admin/Sell/Address/AddressController.php` (not shown here but part of the customer/address domain).
- Address forms include validation for customer-associated addresses.
- Filters and grids are integrated for listing and managing addresses.

---

## 2. Customer Threads - Customer Service Support Tickets

Customer threads are the support ticket system where customers and employees exchange messages related to orders or service inquiries.

### Data Model

- The `CustomerThread` class is the primary model representing a support thread linked to a customer, optionally to an order, product, and contact type.
- Threads have statuses like "open", "closed", "pending1", "pending2" to track progress.
- `CustomerMessage` entities represent individual messages in a thread.

### Admin Controller

- `AdminCustomerThreadsControllerCore` (`controllers/admin/AdminCustomerThreadsController.php`) manages customer threads in the back office. It supports listing threads with filtering, editing thread properties, and bulk actions like deletion.
- The controller integrates contact and status mappings for display, and manages form options around customer service behavior like allowing file uploads or setting default messages.
- It also queries contact and language information for display and filtering.

### Front Office Usage

- When customers submit messages related to orders, the front controller `OrderDetailController` (`controllers/front/OrderDetailController.php`) checks for an existing customer thread by email and order ID and creates a new thread if none exists.
- New messages are saved as `CustomerMessage` entries and the thread status is updated to "open".
- After message submission, an email notification is sent to the shop email or contact configured for customer messages.

---

## 3. Merchandise Returns

Merchandise return handling allows customers to request returns for orders under certain conditions.

### Data Model

- `OrderReturnCore` (`classes/order/OrderReturn.php`) is the main class representing a merchandise return request.
- It stores fields such as customer ID, order ID, return state, question/comment from the customer, and timestamps.
- Return details (specific products and quantities) are managed through linked `order_return_detail` records.
- The model provides methods to add return details, check that returned quantities do not exceed originally ordered quantities (taking into account partial returns), and fetch return data for customers.

### Order Return Lifecycle

- Returns are associated with an order and customer and can store the current state and customer questions.
- The return products quantities are carefully validated against past returns and order details for consistency.
- Return data is used to present return information in the back office and customer account areas.

---

## 4. Transactional Email Sending

PrestaShop uses a sophisticated mail sending system based on Symfony Mailer for transactional emails like order confirmations, customer service messages, and password resets.

### Mail Class Overview

- The `MailCore` class (defined in `classes/Mail.php`) extends `ObjectModel` and manages email sending.
- It defines constants for content types (`TYPE_HTML`, `TYPE_TEXT`, `TYPE_BOTH`, etc.) and sending methods (e.g., `METHOD_SMTP`).
- The main static method `send()` composes and sends emails based on template names and variables, recipient, sender, attachments, and several optional parameters.
- It integrates hook `actionEmailSendBefore` to allow modules to alter or block sending.
- Mail configuration (server, login, encryption) is fetched from global settings.
- Both SMTP and native mail sending options are supported.
- Emails use localized templates and support inline attachments.

### Data Flow for Sending mails

1. `Mail::send()` is called with parameters including language ID, mail template name, subject, variables, recipients, and options.
2. The method fires a hook allowing modules to intervene or block the send.
3. Configuration is loaded from the shop context for mail server and sender information.
4. The mail is composed as a `Symfony\Component\Mime\Email` message, with HTML and text parts rendered from templates.
5. Mail is sent using the configured transport (SMTP or sendmail).
6. The method returns true/false or number of successes.

---

## 5. Integration Flow Example: Customer Message Submitted on Front Office

Below is a high-level flow of sending a customer message from the order detail page, creating or updating a customer thread, and triggering an email notification.

```mermaid
sequenceDiagram
    participant FrontCtrl as OrderDetailController
    participant CT as CustomerThread
    participant CM as CustomerMessage
    participant Mail as Mail::send
    participant DB as Database
    participant Employee as Employee/Admin

    FrontCtrl->>DB: Check existing customer thread by email & order ID
    alt Thread does not exist
        FrontCtrl->>CT: Create new CustomerThread (status="open")
        CT->>DB: Insert new thread record
    else Thread exists
        FrontCtrl->>CT: Load existing thread & update status="open"
        CT->>DB: Update thread status
    end
    FrontCtrl->>CM: Create new CustomerMessage with message text, product, IP
    CM->>DB: Insert message
    FrontCtrl->>Mail: Send notification email to shop contact
    Mail->>Employee: Notify customer service
```

---

## 6. Code Entity Mapping Diagram

This diagram relates key natural language domain terms and UI pages to their corresponding codebase classes and files.

```mermaid
graph TD
    subgraph Admin Bundle - Customer
        CustomerController["CustomerController\n(src/PrestaShopBundle/Controller/Admin/Sell/Customer/CustomerController.php)"]
        CustomerType["CustomerType Form\n(src/PrestaShopBundle/Form/Admin/Sell/Customer/CustomerType.php)"]
    end

    subgraph Back Office - Customer Threads
        AdminCTController["AdminCustomerThreadsController\n(controllers/admin/AdminCustomerThreadsController.php)"]
        CustomerThread["CustomerThread Model"]
        CustomerMessage["CustomerMessage Model"]
    end

    subgraph Front Office - Customer Messages
        OrderDetailController["OrderDetailController\n(controllers/front/OrderDetailController.php)"]
        CustomerThread
        CustomerMessage
        Mail["Mail::send\n(classes/Mail.php)"]
    end

    subgraph Merchandise Returns
        OrderReturn["OrderReturn Model\n(classes/order/OrderReturn.php)"]
    end

    subgraph Email Sending
        Mail
    end

    CustomerAccounts["Customer Accounts"] -->|Create/Update\nShow List| CustomerController
    CustomerController --> CustomerType
    CustomerService["Customer Service"] --> AdminCTController
    AdminCTController --> CustomerThread
    AdminCTController --> CustomerMessage
    OrderDetailController --> CustomerThread
    OrderDetailController --> CustomerMessage
    OrderDetailController --> Mail
    OrderReturn --> CustomerAccounts
    Mail -.->|Transactional Emails| CustomerController
```

---

## 7. Summary

- Customers and addresses are structured via ObjectModel and managed in the Symfony Admin bundle via controllers and forms with rich validation and filtering.
- Customer threads represent service/support tickets that link customers, orders, messages, and statuses; they are managed in admin controllers and connected to front office customer message submissions.
- Merchandising returns are modeled securely, validating quantities and maintaining state for partial returns.
- The email system leverages Symfony Mailer, fully configurable, utilizing templates per language and integrating with hooks for extensibility.

---

## Sources

- `classes/Mail.php:1-208`  
- `controllers/admin/AdminCustomerThreadsController.php:1-159`  
- `src/PrestaShopBundle/Controller/Admin/Sell/Customer/CustomerController.php:1-127`  
- `controllers/front/OrderDetailController.php:1-158`  
- `classes/order/OrderReturn.php:1-181`  
- `src/PrestaShopBundle/Form/Admin/Sell/Customer/CustomerType.php:1-170`

---

# Page: Controllers and Request Handling

# Controllers and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/js/admin-theme.js](admin-dev/themes/default/js/admin-theme.js)
- [admin-dev/themes/default/scss/controllers/_cartrules.scss](admin-dev/themes/default/scss/controllers/_cartrules.scss)
- [admin-dev/themes/default/template/controllers/images/modal_regenerate_thumbnails.tpl](admin-dev/themes/default/template/controllers/images/modal_regenerate_thumbnails.tpl)
- [admin-dev/themes/default/template/footer_toolbar.tpl](admin-dev/themes/default/template/footer_toolbar.tpl)
- [admin-dev/themes/default/template/header.tpl](admin-dev/themes/default/template/header.tpl)
- [admin-dev/themes/default/template/helpers/shops_list/list.tpl](admin-dev/themes/default/template/helpers/shops_list/list.tpl)
- [admin-dev/themes/default/template/layout-ajax.tpl](admin-dev/themes/default/template/layout-ajax.tpl)
- [admin-dev/themes/default/template/layout.tpl](admin-dev/themes/default/template/layout.tpl)
- [admin-dev/themes/default/template/nav.tpl](admin-dev/themes/default/template/nav.tpl)
- [admin-dev/themes/default/template/page_header_toolbar.tpl](admin-dev/themes/default/template/page_header_toolbar.tpl)
- [admin-dev/themes/new-theme/scss/components/_notifications.scss](admin-dev/themes/new-theme/scss/components/_notifications.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_content_div.scss](admin-dev/themes/new-theme/scss/components/layout/_content_div.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_header_toolbar.scss](admin-dev/themes/new-theme/scss/components/layout/_header_toolbar.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_main_header.scss](admin-dev/themes/new-theme/scss/components/layout/_main_header.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_nav_bar.scss](admin-dev/themes/new-theme/scss/components/layout/_nav_bar.scss)
- [admin-dev/themes/new-theme/scss/config/_settings.scss](admin-dev/themes/new-theme/scss/config/_settings.scss)
- [admin-dev/themes/new-theme/scss/mixins/_notification_container.scss](admin-dev/themes/new-theme/scss/mixins/_notification_container.scss)
- [admin-dev/themes/new-theme/scss/mixins/_notification_counter.scss](admin-dev/themes/new-theme/scss/mixins/_notification_counter.scss)
- [admin-dev/themes/new-theme/scss/pages/_translation_page.scss](admin-dev/themes/new-theme/scss/pages/_translation_page.scss)
- [admin-dev/themes/new-theme/scss/theme.scss](admin-dev/themes/new-theme/scss/theme.scss)
- [admin-dev/themes/new-theme/template/components/layout/employee_dropdown.tpl](admin-dev/themes/new-theme/template/components/layout/employee_dropdown.tpl)
- [admin-dev/themes/new-theme/template/components/layout/error_messages.tpl](admin-dev/themes/new-theme/template/components/layout/error_messages.tpl)
- [admin-dev/themes/new-theme/template/components/layout/nav_bar.tpl](admin-dev/themes/new-theme/template/components/layout/nav_bar.tpl)
- [admin-dev/themes/new-theme/template/components/layout/notifications_center.tpl](admin-dev/themes/new-theme/template/components/layout/notifications_center.tpl)
- [admin-dev/themes/new-theme/template/components/layout/quick_access.tpl](admin-dev/themes/new-theme/template/components/layout/quick_access.tpl)
- [admin-dev/themes/new-theme/template/components/layout/search_form.tpl](admin-dev/themes/new-theme/template/components/layout/search_form.tpl)
- [admin-dev/themes/new-theme/template/components/layout/shop_list.tpl](admin-dev/themes/new-theme/template/components/layout/shop_list.tpl)
- [admin-dev/themes/new-theme/template/components/layout/warning_messages.tpl](admin-dev/themes/new-theme/template/components/layout/warning_messages.tpl)
- [admin-dev/themes/new-theme/template/error.tpl](admin-dev/themes/new-theme/template/error.tpl)
- [admin-dev/themes/new-theme/template/helpers/shops_list/list.tpl](admin-dev/themes/new-theme/template/helpers/shops_list/list.tpl)
- [admin-dev/themes/new-theme/template/layout.tpl](admin-dev/themes/new-theme/template/layout.tpl)
- [admin-dev/themes/new-theme/template/modal.tpl](admin-dev/themes/new-theme/template/modal.tpl)
- [admin-dev/themes/new-theme/template/page_header_toolbar.tpl](admin-dev/themes/new-theme/template/page_header_toolbar.tpl)
- [classes/Dispatcher.php](classes/Dispatcher.php)
- [classes/Link.php](classes/Link.php)
- [classes/Media.php](classes/Media.php)
- [classes/controller/AdminController.php](classes/controller/AdminController.php)
- [classes/controller/Controller.php](classes/controller/Controller.php)
- [classes/controller/FrontController.php](classes/controller/FrontController.php)
- [classes/controller/ProductListingFrontController.php](classes/controller/ProductListingFrontController.php)
- [classes/helper/HelperShop.php](classes/helper/HelperShop.php)
- [controllers/front/AddressController.php](controllers/front/AddressController.php)
- [controllers/front/AuthController.php](controllers/front/AuthController.php)
- [controllers/front/CartController.php](controllers/front/CartController.php)
- [controllers/front/OrderController.php](controllers/front/OrderController.php)
- [controllers/front/ProductController.php](controllers/front/ProductController.php)
- [controllers/front/SitemapController.php](controllers/front/SitemapController.php)
- [controllers/front/StoresController.php](controllers/front/StoresController.php)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_order_statistics.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_order_statistics.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_title.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_title.html.twig)
- [themes/_core/js/address.js](themes/_core/js/address.js)
- [themes/_core/js/cart.js](themes/_core/js/cart.js)
- [themes/_core/js/checkout-address.js](themes/_core/js/checkout-address.js)
- [themes/_core/js/checkout-delivery.js](themes/_core/js/checkout-delivery.js)
- [themes/_core/js/checkout-payment.js](themes/_core/js/checkout-payment.js)
- [themes/_core/js/checkout-steps.js](themes/_core/js/checkout-steps.js)
- [themes/_core/js/checkout.js](themes/_core/js/checkout.js)
- [themes/_core/js/common.js](themes/_core/js/common.js)
- [themes/_core/js/facets.js](themes/_core/js/facets.js)
- [themes/_core/js/listing.js](themes/_core/js/listing.js)
- [themes/_core/js/migrate-mute.js](themes/_core/js/migrate-mute.js)
- [themes/_core/js/product.js](themes/_core/js/product.js)
- [themes/_core/js/selectors.js](themes/_core/js/selectors.js)
- [themes/_core/js/theme.js](themes/_core/js/theme.js)

</details>



Controllers in PrestaShop are responsible for processing HTTP requests, executing business logic, and preparing responses. The system distinguishes between front office controllers (customer-facing) and back office controllers (admin interface), each with specialized base classes and routing mechanisms.

## Overview of Request Processing

PrestaShop uses the `Dispatcher` class to route incoming requests to appropriate controllers based on URL patterns. Controllers follow a defined lifecycle, typically consisting of:

- Initialization (`init()`)
- Access checks (`checkAccess()`, `viewAccess()`)
- Post-processing of input data (`postProcess()`)
- Content preparation (`initContent()`)
- Rendering and displaying the response (`display()` or `render()`)

Throughout this lifecycle, the `Context` object provides shared state such as cart, customer, language, and shop information.

### High-Level Request Flow

```mermaid
flowchart TB
    Request["HTTP Request"] --> index["index.php"]
    index --> Dispatcher["Dispatcher::getInstance()"]
    Dispatcher --> parse["Parse URL & Route Matching"]
    parse --> controller_type{"Controller Type?"}
    
    controller_type -->|"Front Office"| FrontController["FrontController"]
    controller_type -->|"Back Office"| AdminController["AdminController"]
    controller_type -->|"Module"| ModuleFrontController["ModuleFrontController"]
    
    FrontController --> run["run() lifecycle"]
    AdminController --> run
    ModuleFrontController --> run
    
    run --> init["init()"]
    init --> checkAccess["checkAccess()"]
    checkAccess --> postProcess["postProcess()"]
    postProcess --> initContent["initContent()"]
    initContent --> display["display()"]
    display --> Response["HTTP Response"]
```

Sources:  
- [classes/Dispatcher.php:185-230]()  
- [classes/Dispatcher.php:32-123]()  
- [classes/controller/FrontController.php:200-260]()  
- [classes/controller/AdminController.php:24-100]()

## Controller Hierarchy

PrestaShop’s controller architecture is based on an abstract `Controller` base class. From this root, the hierarchy branches into specialized base classes:

- `FrontController` — Handles all front office (customer-facing) requests.
- `AdminController` — Provides the framework for back office (admin interface) controllers.
- `ModuleFrontController` — Supports front office controllers provided by modules (not covered here).

The architecture allows flexibility to extend or override behaviors tailored to the context of use.

### Controller Class Hierarchy

```mermaid
classDiagram
    class Controller {
        <<abstract>>
        +Context context
        +bool ajax
        +void init()
        +void postProcess()
        +void display()
    }
    
    class FrontController {
        +string php_self
        +bool auth
        +ObjectPresenter objectPresenter
        +void init()
        +void postProcess()
    }
    
    class AdminController {
        +string table
        +string className
        +string token
        +string renderList()
        +string renderForm()
        +void init()
        +void postProcess()
    }
    
    class ProductController {
        +int id_product
        +Product product
        +void init()
        +void postProcess()
    }
    
    class AdminTranslationsController {
        +void initForm()
        +void initMain()
    }
    
    Controller <|-- FrontController
    Controller <|-- AdminController
    FrontController <|-- ProductController
    AdminController <|-- AdminTranslationsController
```

Sources:  
- [classes/controller/Controller.php:1-270]()  
- [classes/controller/FrontController.php:19-165]()  
- [classes/controller/AdminController.php:24-234]()  
- [controllers/front/ProductController.php:20-109]()  
- [controllers/admin/AdminTranslationsController.php:11-68]()

## FrontController: Customer-Facing Pages

`FrontController` is the base class for all pages in the front office viewed by customers. It manages session state, cart recovery, localization, and SEO-friendly URL redirection. The controller ensures proper authentication flows and prepares data for template rendering.

### Key Responsibilities of FrontController

- Cart and Customer initialization and recovery
- SSL and access enforcement
- Asset management (CSS/JS handling with managers like `JavascriptManager`)
- Handling different page modes (e.g., preview, quickview)
- Executing hooks at key lifecycle moments

#### Initialization Snapshot

| Feature           | Implementation                                                | Purpose                        |
|-------------------|---------------------------------------------------------------|--------------------------------|
| Cart Management   | `$this->context->cart` recovers or initializes the cart        | Maintains user shopping cart    |
| Asset Management  | `JavascriptManager`, `StylesheetManager` initialized           | Handles inclusion of CSS/JS     |
| Presenters       | `CartPresenter`, `ObjectPresenter`                            | Prepare data for visual templates |
| SSL Handling     | Checks and enforces SSL usage                                  | Security                       |

Sources:  
- [classes/controller/FrontController.php:129-165]()  
- [classes/controller/FrontController.php:200-244]()

For detailed front office controller lifecycle and request handling, please see [Frontend Controllers and Request Lifecycle](#5.1).

## AdminController: Backend Interface

The `AdminController` class forms the backbone of the back office administration interface. It supports CRUD operations, list rendering, form handling, and includes security features such as token validation.

### Core Features

- Association with database tables (`$table`) and ObjectModel classes (`$className`)
- Definition of list columns (`$fields_list`) for data table views
- Form input definitions (`$fields_form`) for add/edit pages
- Token protection and employee access rights enforcement
- Toolbars, notifications, and multi-shop handling

### Notable Properties

| Property           | Description                                         |
|--------------------|-----------------------------------------------------|
| `$table`           | Database table name linked with controller          |
| `$className`       | ObjectModel class handled                           |
| `$fields_list`     | Columns definition for list views                    |
| `$fields_form`     | Form input configuration for editing or adding data |
| `$token`           | Security token for request validation                |

Sources:  
- [classes/controller/AdminController.php:67-152]()  
- [controllers/admin/AdminTranslationsController.php:11-68]()

For an in-depth explanation of admin controllers and the back office UI, see [Admin Controllers and Backend Interface](#5.2).

## URL Generation and Routing System

PrestaShop manages URL routing and generation with two principal classes:

- `Dispatcher` — Parses incoming URLs, matches them to routes, and instantiates the appropriate controller.
- `Link` — Generates URLs for products, categories, CMS pages, and handles legacy URL conversions and SEO-friendly rewriting.

### Dispatcher

- Singleton class managing URL parsing and controller routing.
- Defines default routes with regex patterns for common entities like products, categories, CMS pages, suppliers, and manufacturers.
- Supports multiple front controller types: front office, back office, and module controllers.

### Link

- Generates URLs corresponding to internal PrestaShop entities.
- Integrates with the `Dispatcher` to produce SEO-friendly URLs.
- Supports parameter mapping and passes extra query parameters as needed.

### Interaction Diagram Between Dispatcher and Link

```mermaid
flowchart LR
    BrowserRequest["Browser HTTP Request"] --> Dispatcher["Dispatcher::dispatch()"]
    Dispatcher --> RouteMatch["Route Matching (by pattern)"]
    RouteMatch --> InstantiateController["Instantiate controller (e.g. FrontController)"]

    InstantiateController --> HandleRequest["Run controller lifecycle"]

    Controller --> LinkUsage["Link::getProductLink() or getCategoryLink()"]
    LinkUsage --> DispatcherURL["Dispatcher::createUrl()"]
    DispatcherURL --> SEOFriendlyURL["SEO-friendly URL output"]
```

### Core Routing Entities Table

| Entity      | Responsibility                                            |
|-------------|------------------------------------------------------------|
| `Dispatcher` | Singleton that matches URLs to configured routes          |
| `Link`       | Generates URLs for shop entities, respecting SEO settings |
| `default_routes` | Contains route patterns and keywords for matching URLs |

Sources:  
- [classes/Dispatcher.php:32-123]()  
- [classes/Link.php:123-182]()  

For detailed URL rewriting, routing mechanisms, and SEO-friendly URL generation, see [URL Generation and Routing System](#5.3).

## Related Child Pages

- [Frontend Controllers and Request Lifecycle](#5.1) — Detailed flow of FrontController initialization, routing, and request processing.  
- [Admin Controllers and Backend Interface](#5.2) — Comprehensive coverage of AdminController base class, CRUD operations, and admin panel structure.  
- [URL Generation and Routing System](#5.3) — Full explanation of Dispatcher, Link, URL rewriting, and legacy URL conversion.  
- [Web Service API (legacy REST/XML)](#5.4) — Documentation of the legacy webservice dispatcher and webservice request handling.

---

This page provides a high-level overview of how PrestaShop handles HTTP requests via its controller architecture, bridging the front office and back office delivery layers with its routing and URL generation subsystems.

Sources:  
- [classes/controller/Controller.php:1-270]()  
- [classes/controller/FrontController.php:19-234]()  
- [classes/controller/AdminController.php:1-224]()  
- [classes/Dispatcher.php:1-194]()  
- [classes/Link.php:15-189]()  
- [controllers/front/ProductController.php:1-187]()

---

# Page: Frontend Controllers and Request Lifecycle

# Frontend Controllers and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classes/Dispatcher.php](classes/Dispatcher.php)
- [classes/Link.php](classes/Link.php)
- [classes/Media.php](classes/Media.php)
- [classes/Smarty/TemplateFinder.php](classes/Smarty/TemplateFinder.php)
- [classes/controller/Controller.php](classes/controller/Controller.php)
- [classes/controller/FrontController.php](classes/controller/FrontController.php)
- [classes/controller/ProductListingFrontController.php](classes/controller/ProductListingFrontController.php)
- [controllers/front/AddressController.php](controllers/front/AddressController.php)
- [controllers/front/AddressesController.php](controllers/front/AddressesController.php)
- [controllers/front/AttachmentController.php](controllers/front/AttachmentController.php)
- [controllers/front/AuthController.php](controllers/front/AuthController.php)
- [controllers/front/CartController.php](controllers/front/CartController.php)
- [controllers/front/CmsController.php](controllers/front/CmsController.php)
- [controllers/front/DiscountController.php](controllers/front/DiscountController.php)
- [controllers/front/GetFileController.php](controllers/front/GetFileController.php)
- [controllers/front/GuestTrackingController.php](controllers/front/GuestTrackingController.php)
- [controllers/front/HistoryController.php](controllers/front/HistoryController.php)
- [controllers/front/IdentityController.php](controllers/front/IdentityController.php)
- [controllers/front/OrderConfirmationController.php](controllers/front/OrderConfirmationController.php)
- [controllers/front/OrderController.php](controllers/front/OrderController.php)
- [controllers/front/OrderDetailController.php](controllers/front/OrderDetailController.php)
- [controllers/front/OrderFollowController.php](controllers/front/OrderFollowController.php)
- [controllers/front/OrderReturnController.php](controllers/front/OrderReturnController.php)
- [controllers/front/OrderSlipController.php](controllers/front/OrderSlipController.php)
- [controllers/front/PageNotFoundController.php](controllers/front/PageNotFoundController.php)
- [controllers/front/PasswordController.php](controllers/front/PasswordController.php)
- [controllers/front/PdfInvoiceController.php](controllers/front/PdfInvoiceController.php)
- [controllers/front/PdfOrderReturnController.php](controllers/front/PdfOrderReturnController.php)
- [controllers/front/PdfOrderSlipController.php](controllers/front/PdfOrderSlipController.php)
- [controllers/front/ProductController.php](controllers/front/ProductController.php)
- [controllers/front/SitemapController.php](controllers/front/SitemapController.php)
- [controllers/front/StoresController.php](controllers/front/StoresController.php)
- [controllers/front/listing/BestSalesController.php](controllers/front/listing/BestSalesController.php)
- [controllers/front/listing/CategoryController.php](controllers/front/listing/CategoryController.php)
- [controllers/front/listing/ManufacturerController.php](controllers/front/listing/ManufacturerController.php)
- [controllers/front/listing/NewProductsController.php](controllers/front/listing/NewProductsController.php)
- [controllers/front/listing/PricesDropController.php](controllers/front/listing/PricesDropController.php)
- [controllers/front/listing/SearchController.php](controllers/front/listing/SearchController.php)
- [controllers/front/listing/SupplierController.php](controllers/front/listing/SupplierController.php)
- [install-dev/data/xml/category.xml](install-dev/data/xml/category.xml)
- [install-dev/fixtures/fashion/data/category.xml](install-dev/fixtures/fashion/data/category.xml)
- [src/Adapter/Category/CommandHandler/AbstractEditCategoryHandler.php](src/Adapter/Category/CommandHandler/AbstractEditCategoryHandler.php)
- [src/Core/Domain/Category/ValueObject/RedirectType.php](src/Core/Domain/Category/ValueObject/RedirectType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Category/EventListener/RedirectOptionListener.php](src/PrestaShopBundle/Form/Admin/Sell/Category/EventListener/RedirectOptionListener.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Category/SEO/RedirectOptionType.php](src/PrestaShopBundle/Form/Admin/Sell/Category/SEO/RedirectOptionType.php)
- [tests/Integration/Classes/Controller/EmptyBreadcrumbPagesTest.php](tests/Integration/Classes/Controller/EmptyBreadcrumbPagesTest.php)
- [themes/_core/js/address.js](themes/_core/js/address.js)
- [themes/_core/js/cart.js](themes/_core/js/cart.js)
- [themes/_core/js/checkout-address.js](themes/_core/js/checkout-address.js)
- [themes/_core/js/checkout-delivery.js](themes/_core/js/checkout-delivery.js)
- [themes/_core/js/checkout-payment.js](themes/_core/js/checkout-payment.js)
- [themes/_core/js/checkout-steps.js](themes/_core/js/checkout-steps.js)
- [themes/_core/js/checkout.js](themes/_core/js/checkout.js)
- [themes/_core/js/common.js](themes/_core/js/common.js)
- [themes/_core/js/facets.js](themes/_core/js/facets.js)
- [themes/_core/js/listing.js](themes/_core/js/listing.js)
- [themes/_core/js/migrate-mute.js](themes/_core/js/migrate-mute.js)
- [themes/_core/js/product.js](themes/_core/js/product.js)
- [themes/_core/js/selectors.js](themes/_core/js/selectors.js)
- [themes/_core/js/theme.js](themes/_core/js/theme.js)

</details>



This page details the implementation, data flow, and key functions of PrestaShop's frontend controllers, focusing on how the system initializes controllers, routes incoming requests, and processes them to generate the customer-facing pages. It covers the lifecycle from the HTTP request arrival to the final content rendering, including routing decisions, controller initializations, access checks, media asset loading, and AJAX handling.

## 1. FrontController Initialization and Role

All front office controllers extend from the base class `FrontControllerCore`, which itself inherits from the abstract `ControllerCore` class. This base class centralizes logic common to all front controllers such as access control, SSL handling, context preparation, template management, and media asset registration.

### FrontControllerCore Responsibilities

- Manage customer session context: cart, customer, language, currency.
- Handle SSL redirection based on configuration.
- Enforce login if required (`$auth` property).
- Support maintenance mode and geolocation restrictions.
- Manage notifications and warnings.
- Provide helpers for product/cart presentation.
- Register CSS/JS assets required by themes and modules.
- Execute hooks before and after core lifecycle events.

### Constructor Overview

The constructor prepares several presenters (`ObjectPresenter`, `CartPresenter`) and managers for stylesheets, JavaScript, and combined asset reduction (`cccReducer`). These components are used throughout request processing and template rendering.

```mermaid
classDiagram
    FrontControllerCore : +__construct()
    FrontControllerCore : +objectPresenter : ObjectPresenter
    FrontControllerCore : +cart_presenter : CartPresenter
    FrontControllerCore : +stylesheetManager : StylesheetManager
    FrontControllerCore : +javascriptManager : JavascriptManager
    FrontControllerCore : +cccReducer : CccReducer
```

### Initialization (`init()` method)

The `init()` method is idempotent and orchestrates:

- Execution of `actionFrontControllerInitBefore` and specific `action{ControllerName}InitBefore` hooks.
- Prevents redundant initialization by tracking with static `$initialized`.
- Calls `parent::init()` (ControllerCore::init) to setup the basic context and services.
- Sets the SSL mode based on Request and configuration.
- Instantiates the `Link` class for URL generation.
- Verifies user authentication if `$auth` is true, redirecting to login if needed.
- Loads or initializes the shopping cart object from customer's cookie.
- Calls canonical URL redirection to enforce clean URLs.
- Displays maintenance or restricted access pages if active.
- Executes `actionFrontControllerInitAfter` hook.

```mermaid
flowchart TD
    A[FrontController::init()] --> B[Hook::exec('actionFrontControllerInitBefore')]
    B --> C{self::$initialized?}
    C -- No --> D[self::$initialized = true]
    D --> E[parent::init()]
    E --> F[Set SSL flag if request uses HTTPS]
    F --> G[sslRedirection()]
    G --> H[Instantiates $this->context->link]
    H --> I{if $auth and !customer->isLogged()}
    I -- true --> J[Redirect to login]
    I -- false --> K[Load or create $this->context->cart]
    K --> L[canonicalRedirection()]
    L --> M{if maintenance and not allowed IP}
    M -- true --> N[Display maintenance page]
    M -- false --> O[Hook::exec('actionFrontControllerInitAfter')]
```

Sources:  
- [classes/controller/FrontController.php:200-482]()  
- [classes/controller/FrontController.php:19-170]()  
- [classes/controller/Controller.php:171-207]()  

---

## 2. Routing and Dispatcher Integration

The entry point for the HTTP request is `index.php`, which relies on the `Dispatcher` singleton to parse the request URL and instantiate the appropriate controller.

### Dispatcher Role

- Maintains a list of `default_routes` with patterns, keywords, and mapped controller names.
- Matches incoming URIs against these routes using regex to extract parameters.
- Determines which FrontController to instantiate.
- Supports multilang and module front controllers as well.

### Example Default Routes

- **Product route:**  
  Pattern: `{id}{-:id_product_attribute}-{rewrite}.html`  
  Controller: `product`  
  Parameters: `id_product`, `id_product_attribute`, `rewrite`, etc.

- **Category route:**  
  Pattern: `{id}-{rewrite}`  
  Controller: `category`  
  Parameters: `id_category`, `rewrite`

- **Module route:**  
  Pattern: `module/{module}{/:controller}`  
  Controller: `module`

```mermaid
classDiagram
    class DispatcherCore {
        +default_routes: array
        +getInstance()
        +dispatch()
    }
    class FrontControllerCore {
        +init()
        +postProcess()
        +initContent()
        +display()
    }
    DispatcherCore --> FrontControllerCore : instantiate
```

### Request routing sequence

```mermaid
sequenceDiagram
    Browser->>index.php: Request URL
    index.php->>Dispatcher: getInstance()
    Dispatcher->>Dispatcher: Match route pattern
    Dispatcher->>FrontController: Instantiate specific FrontController
    FrontController->>FrontController: init()
    FrontController->>FrontController: postProcess()
    FrontController->>FrontController: initContent()
    FrontController->>FrontController: display()
    FrontController->>Browser: Rendered HTML
```

Sources:  
- [classes/Dispatcher.php:8-194]()  
- [classes/Link.php:123-189]()  

---

## 3. Request Processing in FrontController

Once instantiated, a FrontController handles the request lifecycle phases:

### 3.1 Access Control

The FrontController uses `checkAccess()` and `viewAccess()` methods to verify whether the current user/visitor is authorized to access the page. By default, these methods allow access but specific controllers may override to enforce authentication or access rules.

### 3.2 Maintenance & Geolocation

The system checks if the shop is in maintenance mode and restricts access to allowed IPs. It also performs country restriction checks, redirecting users to dedicated pages when access is restricted.

### 3.3 URL Redirection

- **Canonical Redirection:** ensure SEO-friendly URLs by redirecting non-canonical URLs to the canonical one.
- **SSL Redirection:** force HTTPS if configured and requested.

### 3.4 Media Registration and Asset Management

The `setMedia()` method registers JavaScript and CSS files required for the page. It relies on the `stylesheetManager`, `javascriptManager`, and `cccReducer` components to collect and optimize assets.

This process also fires the `actionFrontControllerSetMedia` hook to allow modules/themes to append additional assets.

```mermaid
flowchart TD
    setMedia["FrontController::setMedia()"] --> mediaJS["Media::addJsDef(core variables)"]
    mediaJS --> stylesheets["stylesheetManager registers CSS & LESS"]
    stylesheets --> scripts["javascriptManager registers JS"]
    scripts --> cccReduction["cccReducer minimize & combine assets"]
    cccReduction --> hook["Hook::exec('actionFrontControllerSetMedia')"]
```

Sources:  
- [classes/controller/FrontController.php:931-956]()  
- [classes/controller/FrontController.php:148-165]()  

---

## 4. Content Generation and Rendering

### 4.1 `initContent()` Method

This method prepares all the necessary template variables to render the page. It calls `assignGeneralPurposeVariables()` which populates Smarty with data such as:

- Context details: cart, currency, customer.
- URLs for assets, pages, and resources.
- Localized text and configurations.

### 4.2 Template Assignment and Display

After assigning variables, the controller sets the template file (e.g., `catalog/product.tpl`) and calls `display()` to perform the final rendering via Smarty.

```mermaid
flowchart TD
    initContent["FrontController::initContent()"] --> assignVars["assignGeneralPurposeVariables()"]
    assignVars --> presentCart["cart_presenter->present()"]
    presentCart --> setTemplate["$this->setTemplate(template)"]
    setTemplate --> display["FrontController::display()"]
    display --> smartyFetch["Smarty::fetch()"]
    smartyFetch --> outputPage["Final HTML output"]
```

Sources:  
- [classes/controller/FrontController.php:502-556]()  
- [classes/controller/FrontController.php:694-705]()  

---

## 5. AJAX Request Handling

Frontend controllers detect AJAX requests by checking the `ajax` parameter in the request. When this flag is set (`$this->ajax = true`), execution flow may route to specific AJAX handler methods, conventionally named starting with `displayAjax*()`.

Example:  
The `ProductControllerCore` implements `displayAjaxRefresh()` to respond to AJAX product updates, sending JSON data with refreshed prices, thumbnails, and customizations.

The base `ControllerCore` provides `ajaxRender()` and `jsonRender()` methods to output JSON responses.

```mermaid
sequenceDiagram
    Browser->>FrontController: AJAX request (ajax=1)
    FrontController->>ControllerCore: isAjax() = true
    FrontController->>FrontController: call displayAjaxMethod()
    FrontController->>Browser: JSON response
```

Sources:  
- [classes/controller/FrontController.php:235-238]()  
- [classes/controller/Controller.php:339-348]()  
- [controllers/front/ProductController.php:435-508]()  

---

## 6. Example Frontend Controllers and Specializations

### 6.1 ProductController

- Handles product detail pages.
- Loads product and related category objects.
- Executes canonical redirection for SEO.
- Supports preview and quickview modes.
- Checks product availability and permissions.
- Sets product-specific templates.

Properties include `$id_product`, `$product`, `$category`, `$combinations`.

### 6.2 CartController

- Manages cart display and AJAX updates.
- Checks stock availability and product conditions.
- Overrides canonical redirection to disable it for cart.
- Sends no-index headers to prevent search engines indexing cart pages.

### 6.3 OrderController

- Controls the checkout process.
- Implements persistent checkout session storage.
- Supports feature-flag-based checkout improvements.
- Handles reorder requests and checkout page breadcrumbs.

### 6.4 AuthController

- Enforces SSL for login.
- Redirects logged in users away from login page.
- Provides login form processing.
- Controls login page breadcrumb and canonical URL.

Sources:  
- [controllers/front/ProductController.php:20-187]()  
- [controllers/front/CartController.php:8-185]()  
- [controllers/front/OrderController.php:16-198]()  
- [controllers/front/AuthController.php:6-102]()  

---

## 7. Link Generation and URL Management

The `LinkCore` class centralizes URL construction with SEO-friendly routing:

- Uses `Dispatcher` to resolve route keywords.
- Methods like `getProductLink()` generate product URLs with rewrite parameters and attributes.
- Preserves preview mode query parameters in URLs.
- Supports relative and absolute URL protocols.

This enables consistent URL generation for all frontend pages, supporting routing and legacy URL structures.

```mermaid
classDiagram
    class LinkCore {
        -allow: bool
        -url: string
        +getProductLink(product, alias, category, ...)
        +getCategoryLink(category, ... )
        +getModuleLink(module, controller, params)
    }
    class DispatcherCore
    LinkCore --> DispatcherCore : uses routes for URL generation
```

Sources:  
- [classes/Link.php:15-189]()  
- [classes/Dispatcher.php:8-194]()  

---

# Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    Request["Client HTTP Request"]
    Dispatcher["DispatcherCore\n(classes/Dispatcher.php)"]
    FrontController["FrontControllerCore\n(classes/controller/FrontController.php)"]
    ProductController["ProductControllerCore\n(controllers/front/ProductController.php)"]
    CartController["CartControllerCore\n(controllers/front/CartController.php)"]
    OrderController["OrderControllerCore\n(controllers/front/OrderController.php)"]
    AuthController["AuthControllerCore\n(controllers/front/AuthController.php)"]
    Link["LinkCore\n(classes/Link.php)"]
    Smarty["Smarty Template Engine"]

    Request --> Dispatcher
    Dispatcher --> FrontController
    FrontController --> |Delegates| ProductController
    FrontController --> |Delegates| CartController
    FrontController --> |Delegates| OrderController
    FrontController --> |Delegates| AuthController
    FrontController --> Link
    FrontController --> Smarty
    ProductController --> Smarty
    CartController --> Smarty
    OrderController --> Smarty
    AuthController --> Smarty
```

---

# Summary

The PrestaShop FrontController system is a robust mechanism for handling frontend page requests. It tightly integrates with the Dispatcher for SEO-friendly routing, manages user sessions and access, controls rendering pipelines, and supports AJAX-driven user experiences.

A deep understanding of the `FrontControllerCore` base class and its interactions with routing (`DispatcherCore`), URL construction (`LinkCore`), and controller specializations (like `ProductControllerCore`) is essential for working effectively with PrestaShop's frontend request lifecycle.

---

# References

- `classes/controller/FrontController.php` lines 19-482  
- `classes/controller/Controller.php` lines 14-270  
- `classes/Dispatcher.php` lines 8-194  
- `classes/Link.php` lines 15-189  
- `controllers/front/ProductController.php` lines 20-187  
- `controllers/front/CartController.php` lines 8-185  
- `controllers/front/OrderController.php` lines 16-198  
- `controllers/front/AuthController.php` lines 6-102  

Sources:  
- [classes/controller/FrontController.php:19-482]()  
- [classes/controller/Controller.php:14-270]()  
- [classes/Dispatcher.php:8-194]()  
- [classes/Link.php:15-189]()  
- [controllers/front/ProductController.php:20-187]()  
- [controllers/front/CartController.php:8-185]()  
- [controllers/front/OrderController.php:16-198]()  
- [controllers/front/AuthController.php:6-102]()

---

# Page: Admin Controllers and Backend Interface

# Admin Controllers and Backend Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/Component/ExtraProperty/CONTEXT.md](.ai/Component/ExtraProperty/CONTEXT.md)
- [admin-dev/themes/default/js/admin-theme.js](admin-dev/themes/default/js/admin-theme.js)
- [admin-dev/themes/default/js/calendar.js](admin-dev/themes/default/js/calendar.js)
- [admin-dev/themes/default/js/date-range-picker.js](admin-dev/themes/default/js/date-range-picker.js)
- [admin-dev/themes/default/scss/controllers/_cartrules.scss](admin-dev/themes/default/scss/controllers/_cartrules.scss)
- [admin-dev/themes/default/template/controllers/dashboard/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/dashboard/helpers/view/view.tpl)
- [admin-dev/themes/default/template/controllers/images/modal_regenerate_thumbnails.tpl](admin-dev/themes/default/template/controllers/images/modal_regenerate_thumbnails.tpl)
- [admin-dev/themes/default/template/controllers/search/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/search/helpers/view/view.tpl)
- [admin-dev/themes/default/template/error.tpl](admin-dev/themes/default/template/error.tpl)
- [admin-dev/themes/default/template/footer.tpl](admin-dev/themes/default/template/footer.tpl)
- [admin-dev/themes/default/template/footer_toolbar.tpl](admin-dev/themes/default/template/footer_toolbar.tpl)
- [admin-dev/themes/default/template/form_date_range_picker.tpl](admin-dev/themes/default/template/form_date_range_picker.tpl)
- [admin-dev/themes/default/template/header.tpl](admin-dev/themes/default/template/header.tpl)
- [admin-dev/themes/default/template/helpers/calendar/calendar.tpl](admin-dev/themes/default/template/helpers/calendar/calendar.tpl)
- [admin-dev/themes/default/template/helpers/kpi/kpi.tpl](admin-dev/themes/default/template/helpers/kpi/kpi.tpl)
- [admin-dev/themes/default/template/helpers/kpi/row.tpl](admin-dev/themes/default/template/helpers/kpi/row.tpl)
- [admin-dev/themes/default/template/helpers/shops_list/list.tpl](admin-dev/themes/default/template/helpers/shops_list/list.tpl)
- [admin-dev/themes/default/template/invalid_token.tpl](admin-dev/themes/default/template/invalid_token.tpl)
- [admin-dev/themes/default/template/layout-ajax.tpl](admin-dev/themes/default/template/layout-ajax.tpl)
- [admin-dev/themes/default/template/layout.tpl](admin-dev/themes/default/template/layout.tpl)
- [admin-dev/themes/default/template/nav.tpl](admin-dev/themes/default/template/nav.tpl)
- [admin-dev/themes/default/template/page_header_toolbar.tpl](admin-dev/themes/default/template/page_header_toolbar.tpl)
- [admin-dev/themes/new-theme/scss/components/_notifications.scss](admin-dev/themes/new-theme/scss/components/_notifications.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_content_div.scss](admin-dev/themes/new-theme/scss/components/layout/_content_div.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_header_toolbar.scss](admin-dev/themes/new-theme/scss/components/layout/_header_toolbar.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_main_header.scss](admin-dev/themes/new-theme/scss/components/layout/_main_header.scss)
- [admin-dev/themes/new-theme/scss/components/layout/_nav_bar.scss](admin-dev/themes/new-theme/scss/components/layout/_nav_bar.scss)
- [admin-dev/themes/new-theme/scss/config/_settings.scss](admin-dev/themes/new-theme/scss/config/_settings.scss)
- [admin-dev/themes/new-theme/scss/mixins/_notification_container.scss](admin-dev/themes/new-theme/scss/mixins/_notification_container.scss)
- [admin-dev/themes/new-theme/scss/mixins/_notification_counter.scss](admin-dev/themes/new-theme/scss/mixins/_notification_counter.scss)
- [admin-dev/themes/new-theme/scss/pages/_translation_page.scss](admin-dev/themes/new-theme/scss/pages/_translation_page.scss)
- [admin-dev/themes/new-theme/scss/theme.scss](admin-dev/themes/new-theme/scss/theme.scss)
- [admin-dev/themes/new-theme/template/components/layout/employee_dropdown.tpl](admin-dev/themes/new-theme/template/components/layout/employee_dropdown.tpl)
- [admin-dev/themes/new-theme/template/components/layout/error_messages.tpl](admin-dev/themes/new-theme/template/components/layout/error_messages.tpl)
- [admin-dev/themes/new-theme/template/components/layout/nav_bar.tpl](admin-dev/themes/new-theme/template/components/layout/nav_bar.tpl)
- [admin-dev/themes/new-theme/template/components/layout/notifications_center.tpl](admin-dev/themes/new-theme/template/components/layout/notifications_center.tpl)
- [admin-dev/themes/new-theme/template/components/layout/quick_access.tpl](admin-dev/themes/new-theme/template/components/layout/quick_access.tpl)
- [admin-dev/themes/new-theme/template/components/layout/search_form.tpl](admin-dev/themes/new-theme/template/components/layout/search_form.tpl)
- [admin-dev/themes/new-theme/template/components/layout/shop_list.tpl](admin-dev/themes/new-theme/template/components/layout/shop_list.tpl)
- [admin-dev/themes/new-theme/template/components/layout/warning_messages.tpl](admin-dev/themes/new-theme/template/components/layout/warning_messages.tpl)
- [admin-dev/themes/new-theme/template/error.tpl](admin-dev/themes/new-theme/template/error.tpl)
- [admin-dev/themes/new-theme/template/helpers/shops_list/list.tpl](admin-dev/themes/new-theme/template/helpers/shops_list/list.tpl)
- [admin-dev/themes/new-theme/template/layout.tpl](admin-dev/themes/new-theme/template/layout.tpl)
- [admin-dev/themes/new-theme/template/modal.tpl](admin-dev/themes/new-theme/template/modal.tpl)
- [admin-dev/themes/new-theme/template/page_header_toolbar.tpl](admin-dev/themes/new-theme/template/page_header_toolbar.tpl)
- [app/config/admin-api/services.yml](app/config/admin-api/services.yml)
- [classes/controller/AdminController.php](classes/controller/AdminController.php)
- [classes/helper/HelperCalendar.php](classes/helper/HelperCalendar.php)
- [classes/helper/HelperKpi.php](classes/helper/HelperKpi.php)
- [classes/helper/HelperKpiRow.php](classes/helper/HelperKpiRow.php)
- [classes/helper/HelperShop.php](classes/helper/HelperShop.php)
- [controllers/admin/AdminDashboardController.php](controllers/admin/AdminDashboardController.php)
- [controllers/admin/AdminSearchController.php](controllers/admin/AdminSearchController.php)
- [controllers/admin/AdminStatsController.php](controllers/admin/AdminStatsController.php)
- [js/admin/dashboard.js](js/admin/dashboard.js)
- [src/Adapter/Kpi/ShoppingCartTotalKpi.php](src/Adapter/Kpi/ShoppingCartTotalKpi.php)
- [src/Adapter/Manufacturer/QueryHandler/GetManufacturerForViewingHandler.php](src/Adapter/Manufacturer/QueryHandler/GetManufacturerForViewingHandler.php)
- [src/Core/Domain/Manufacturer/Command/DeleteManufacturerCommand.php](src/Core/Domain/Manufacturer/Command/DeleteManufacturerCommand.php)
- [src/Core/Domain/Manufacturer/Exception/ManufacturerConstraintException.php](src/Core/Domain/Manufacturer/Exception/ManufacturerConstraintException.php)
- [src/Core/Domain/Manufacturer/Exception/ManufacturerException.php](src/Core/Domain/Manufacturer/Exception/ManufacturerException.php)
- [src/Core/Domain/Manufacturer/Exception/ManufacturerNotFoundException.php](src/Core/Domain/Manufacturer/Exception/ManufacturerNotFoundException.php)
- [src/Core/Domain/Manufacturer/Query/GetManufacturerForViewing.php](src/Core/Domain/Manufacturer/Query/GetManufacturerForViewing.php)
- [src/Core/Domain/Manufacturer/QueryHandler/GetManufacturerForViewingHandlerInterface.php](src/Core/Domain/Manufacturer/QueryHandler/GetManufacturerForViewingHandlerInterface.php)
- [src/Core/Domain/Manufacturer/QueryResult/ViewableManufacturer.php](src/Core/Domain/Manufacturer/QueryResult/ViewableManufacturer.php)
- [src/Core/ExtraProperty/Api/ExtraPropertyApiListRecordCollector.php](src/Core/ExtraProperty/Api/ExtraPropertyApiListRecordCollector.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyDefinition.php](src/Core/ExtraProperty/Definition/ExtraPropertyDefinition.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyDefinitionRepository.php](src/Core/ExtraProperty/Definition/ExtraPropertyDefinitionRepository.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyRegistry.php](src/Core/ExtraProperty/Definition/ExtraPropertyRegistry.php)
- [src/Core/ExtraProperty/Form/ExtraPropertiesFormBuilderModifier.php](src/Core/ExtraProperty/Form/ExtraPropertiesFormBuilderModifier.php)
- [src/Core/ExtraProperty/Form/ExtraPropertiesFormDataPersister.php](src/Core/ExtraProperty/Form/ExtraPropertiesFormDataPersister.php)
- [src/Core/ExtraProperty/Grid/ExtraPropertiesGridDefinitionModifier.php](src/Core/ExtraProperty/Grid/ExtraPropertiesGridDefinitionModifier.php)
- [src/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifier.php](src/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifier.php)
- [src/Core/ExtraProperty/Schema/ExtraPropertySchemaManager.php](src/Core/ExtraProperty/Schema/ExtraPropertySchemaManager.php)
- [src/Core/ExtraProperty/Value/ExtraPropertiesBag.php](src/Core/ExtraProperty/Value/ExtraPropertiesBag.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyReader.php](src/Core/ExtraProperty/Value/ExtraPropertyReader.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyReaderInterface.php](src/Core/ExtraProperty/Value/ExtraPropertyReaderInterface.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyWriter.php](src/Core/ExtraProperty/Value/ExtraPropertyWriter.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyWriterInterface.php](src/Core/ExtraProperty/Value/ExtraPropertyWriterInterface.php)
- [src/Core/MailTemplate/MailThemeConfiguration.php](src/Core/MailTemplate/MailThemeConfiguration.php)
- [src/Core/Search/SearchPanel.php](src/Core/Search/SearchPanel.php)
- [src/Core/Search/SearchPanelInterface.php](src/Core/Search/SearchPanelInterface.php)
- [src/PrestaShopBundle/ApiPlatform/Validator/ExtraPropertyCQRSApiValidator.php](src/PrestaShopBundle/ApiPlatform/Validator/ExtraPropertyCQRSApiValidator.php)
- [src/PrestaShopBundle/Controller/Admin/CommonController.php](src/PrestaShopBundle/Controller/Admin/CommonController.php)
- [src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php](src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Design/MailThemeController.php](src/PrestaShopBundle/Controller/Admin/Improve/Design/MailThemeController.php)
- [src/PrestaShopBundle/EventListener/API/ExtraPropertyApiSubscriber.php](src/PrestaShopBundle/EventListener/API/ExtraPropertyApiSubscriber.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/MailThemeConfigurationType.php](src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/MailThemeConfigurationType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/_common.yml](src/PrestaShopBundle/Resources/config/routing/admin/_common.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/mail_theme.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/mail_theme.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/controller.yml](src/PrestaShopBundle/Resources/config/services/bundle/controller.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_extra_properties.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_extra_properties.yml)
- [src/PrestaShopBundle/Resources/config/services/extra_property/backend.yml](src/PrestaShopBundle/Resources/config/services/extra_property/backend.yml)
- [src/PrestaShopBundle/Resources/config/services/extra_property/common.yml](src/PrestaShopBundle/Resources/config/services/extra_property/common.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/configuration_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/configuration_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/generate_mails_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/generate_mails_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/list_mail_theme_layouts.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/list_mail_theme_layouts.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/list_mail_themes.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/list_mail_themes.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/preview.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/preview.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Blocks/View/addresses.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Blocks/View/addresses.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Blocks/View/products.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/Blocks/View/products.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/view.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Manufacturer/view.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Suppliers/Blocks/View/products.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Suppliers/Blocks/View/products.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/details_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_order_statistics.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_order_statistics.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_title.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/print_title.html.twig)
- [tests/Integration/Adapter/Cart/CartVoucherSummaryTest.php](tests/Integration/Adapter/Cart/CartVoucherSummaryTest.php)
- [tests/Integration/Adapter/Hook/HookDispatcherTest.php](tests/Integration/Adapter/Hook/HookDispatcherTest.php)
- [tests/Integration/ApiPlatform/EndPoint/ExtraPropertyEndpointTest.php](tests/Integration/ApiPlatform/EndPoint/ExtraPropertyEndpointTest.php)
- [tests/Integration/Controllers/AdminSearchControllerCoreTest.php](tests/Integration/Controllers/AdminSearchControllerCoreTest.php)
- [tests/Integration/Core/ExtraProperty/Definition/NonConventionalEntityNamingTest.php](tests/Integration/Core/ExtraProperty/Definition/NonConventionalEntityNamingTest.php)
- [tests/Integration/Core/ExtraProperty/ExtraPropertiesFormBuilderModifierTest.php](tests/Integration/Core/ExtraProperty/ExtraPropertiesFormBuilderModifierTest.php)
- [tests/Integration/Core/ExtraProperty/Value/ExtraPropertyReaderTest.php](tests/Integration/Core/ExtraProperty/Value/ExtraPropertyReaderTest.php)
- [tests/Integration/Core/Product/ProductPresenterTest.php](tests/Integration/Core/Product/ProductPresenterTest.php)
- [tests/Integration/Core/Stock/StockManagerTest.php](tests/Integration/Core/Stock/StockManagerTest.php)
- [tests/Resources/modules_tests/extrapropertytest2/config.xml](tests/Resources/modules_tests/extrapropertytest2/config.xml)
- [tests/Resources/modules_tests/extrapropertytest2/extrapropertytest2.php](tests/Resources/modules_tests/extrapropertytest2/extrapropertytest2.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertiesBagTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertiesBagTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertiesGridCastTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertiesGridCastTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionConstructorTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionConstructorTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionFromRowTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionFromRowTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionNamingTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionNamingTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyRegistryTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyRegistryTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyWriterTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyWriterTest.php)
- [tests/Unit/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifierTest.php](tests/Unit/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifierTest.php)

</details>



This leaf page documents the administration panel's controller architecture and user interface system in PrestaShop. It details the legacy `AdminController` base class (`AdminControllerCore`), modern Symfony-based controllers including `FrameworkBundleAdminController` and `PrestaShopAdminController`, CRUD operations, helper mechanisms, backend UI layouts, and security/access control enforcement.

For frontend request handling, see [Frontend Controllers and Request Lifecycle](5.1). For URL generation and routing, see [URL Generation and Routing System](5.3). For form systems using Symfony components, see [Form System and Data Providers](6.1).

---

## Legacy AdminController Base Class

The `AdminControllerCore` class serves as the classical foundation for legacy administration panel controllers. It extends the generic `Controller` class (`classes/controller/AdminController.php:24`) and provides built-in functionality for managing backend tables, automated CRUD workflows, permissions, UI generation via helpers, and data manipulation.

### Class Structure and Properties

The base controller defines numerous protected and public properties that drive its runtime behavior:

**Table 1: Core AdminController Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `$table` | string | Database table name associated with the controller (defaults to `configuration`) |
| `$className` | string | ObjectModel class name managed by the controller |
| `$identifier` | string/false | Primary key field name (defaults to `false`, usually resolved as `id_{table}`) |
| `$lang` | bool | Whether the managed entity supports multi-language fields |
| `$fields_list` | array | Configuration array defining list display columns |
| `$fields_form` | array | Configuration array defining add/edit form fields |
| `$fields_options` | array | Configuration array defining option settings pages |
| `$actions` | array | Available row actions (`view`, `edit`, `duplicate`, `delete`) |
| `$toolbar_btn` | array | Action toolbar buttons configuration |
| `$bootstrap` | bool | Whether to render using Bootstrap markup (defaults to `false`) |

Sources: [classes/controller/AdminController.php:68-233]()

### Controller Initialization Flow

```mermaid
graph TD
    title "AdminController Initialization Flow"
    Construct["AdminController::__construct()"]
    InitContext["Initialize Context<br/>set $controller_type = 'admin'"]
    SetToken["Generate Security Token<br/>$this->token = Tools::getAdminToken(...)"]
    SetID["Resolve Tab ID<br/>Tab::getIdFromClassName()"]
    InitShop["initShopContext()<br/>Multi-shop hierarchy setup"]
    
    Construct --> InitContext
    InitContext --> SetToken
    SetToken --> SetID
    SetID --> InitShop
```

The constructor performs core initialization steps to prepare the runtime environment:
1. Sets the controller type to `'admin'` [classes/controller/AdminController.php:457]().
2. Resolves database requirements and object identifiers.
3. Sets up multi-shop context via `$multishop_context` [classes/controller/AdminController.php:483]().
4. Generates a CSRF security token using `Tools::getAdminToken()` [classes/controller/AdminController.php:518]().

Sources: [classes/controller/AdminController.php:454-596]()

---

## Modern Symfony Controllers and FrameworkBundleAdminController

In addition to legacy `AdminController` implementations, PrestaShop features modern Symfony-based controllers extending either `FrameworkBundleAdminController` or `PrestaShopAdminController`.

### FrameworkBundleAdminController Architecture

`FrameworkBundleAdminController` extends Symfony's `AbstractController` (`src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php:35`) and provides backward compatibility layers for module and core controllers migrating toward Dependency Injection.

```mermaid
graph TD
    title "FrameworkBundleAdminController Container Delegation"
    Request["HTTP Request"] --> Resolver["ControllerResolver"]
    Resolver --> SetContainer["setContainer(ContainerInterface)"]
    
    sub5["Container Resolution"]
    SetContainer --> CheckType1{"instanceof ServiceProviderInterface?"}
    CheckType1 -->|Yes| StoreController["Store in $controllerContainer"]
    SetContainer --> CheckType2{"instanceof Container?"}
    CheckType2 -->|Yes| StoreGlobal["Store in $globalContainer"]
    
    ClientCode["Controller Method get($id)"] --> doGet["doGet($id)"]
    doGet --> CheckCustom["Check $controllerContainer"]
    CheckCustom -->|Found| Return1["Return Service"]
    CheckCustom -->|Not Found| CheckGlobal["Check $globalContainer"]
    CheckGlobal -->|Found| Return2["Return Service"]
    CheckGlobal -->|Not Found| ReturnParent["Check parent Container"]
```

Because legacy plugins and modular controllers frequently request services from both the global application container and minified controller service locators, `FrameworkBundleAdminController` maintains dual references:
- **`$controllerContainer`**: Holds the controller's dedicated service provider [src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php:42]().
- **`$globalContainer`**: Holds the main PrestaShop Symfony service container [src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php:44]().

> **Note:** `FrameworkBundleAdminController` is deprecated since version 9.0 and scheduled for removal in future versions. Developers should instead use constructor or method dependency injection via `PrestaShopAdminController` [src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php:30-34]().

### Modern Admin Controllers (`PrestaShopAdminController`)

Modern back-office controllers (such as `CommonController`) extend `PrestaShopAdminController` and leverage attribute-based security and CQRS handlers [src/PrestaShopBundle/Controller/Admin/CommonController.php:37](). For example, permissions are declared declaratively via PHP attributes:

```php
#[AdminSecurity("is_granted('read', 'AdminOrders') || is_granted('read', 'AdminCustomers')", message: 'You do not have permission to view this.')]
public function notificationsAction(): JsonResponse
{
    // ...
}
```
Sources: [src/PrestaShopBundle/Controller/Admin/FrameworkBundleAdminController.php:30-143](), [src/PrestaShopBundle/Controller/Admin/CommonController.php:37-58]()

---

## Request Processing Lifecycle

Legacy admin controllers follow a strict execution lifecycle during request handling, verifying authentication, token validity, and employee permissions before dispatching data processing and rendering.

```mermaid
sequenceDiagram
    participant Browser
    participant AdminController
    participant Permission
    participant Process as postProcess()
    participant Render as renderList() / renderForm()
    
    Browser->>AdminController: HTTP Request
    AdminController->>AdminController: init()
    AdminController->>AdminController: checkToken()
    AdminController->>Permission: checkAccess()
    
    alt Access Denied
        AdminController-->>Browser: Redirect to AdminDashboard
    else Access Granted
        AdminController->>AdminController: initToolbar()
        AdminController->>AdminController: processFilter()
        AdminController->>Process: postProcess()
        AdminController->>AdminController: initContent()
        AdminController->>Render: Generate UI HTML via Helpers
        Render-->>Browser: Rendered Response
    end
```

### Key Lifecycle Methods

1. **`init()`**: Sets up basic environment parameters and context [classes/controller/AdminController.php:604]().
2. **`checkAccess()`**: Verifies whether the authenticated employee profile possesses privileges for the controller tab [classes/controller/AdminController.php:2807]().
3. **`checkToken()`**: Validates the CSRF token (`$this->token`) against the request parameters [classes/controller/AdminController.php:2836]().
4. **`postProcess()`**: Intercepts and executes form submissions, database inserts, updates, and deletes [classes/controller/AdminController.php:1016]().
5. **`initContent()`**: Prepares layout variables, warnings, informations, and assigns Smarty view variables [classes/controller/AdminController.php:2715]().
6. **`renderList()` / `renderForm()`**: Builds and returns UI components using helper classes [classes/controller/AdminController.php:2045]().

Sources: [classes/controller/AdminController.php:604-2836]()

---

## CRUD Operations and Helper Systems

The backend interface relies heavily on the Helper pattern to render lists, forms, and option panels dynamically from controller declarations.

```mermaid
graph TD
    title "Helper Architecture"
    Controller["AdminController"] -->|"fields_list"| HelperList["HelperList"]
    Controller -->|"fields_form"| HelperForm["HelperForm"]
    Controller -->|"fields_options"| HelperOptions["HelperOptions"]
    
    HelperList --> ListTpl["list.tpl"]
    HelperForm --> FormTpl["form.tpl"]
    HelperOptions --> OptionsTpl["options.tpl"]
```

### Data Processing Flow

When form submissions occur, `postProcess()` routes actions based on request parameters:

```mermaid
graph TD
    title "Form Post-Processing Flow"
    Post["postProcess()"] --> Check{"action / submitAction"}
    Check -->|submitAdd| Add["processAdd()"]
    Check -->|submitUpdate| Update["processUpdate()"]
    Check -->|delete| Delete["processDelete()"]
    
    Add --> Save["Validate & Persist ObjectModel"]
    Update --> Save
    Delete --> Remove["Delete ObjectModel Record"]
```

Sources: [classes/controller/AdminController.php:1016-1193](), [classes/controller/AdminController.php:2045-2597]()

---

## Backend UI Structure and Template Hierarchy

The administration panel user interface is built using Twig and Smarty templates structured around modular components, navigation bars, and top headers.

### Layout and Header Templates

- **`layout.tpl`**: The primary skeleton wrapping the back-office interface [admin-dev/themes/new-theme/template/layout.tpl:1]().
- **`header.tpl`**: Contains meta tags, JavaScript global definitions, quick-access menus, search widgets, and notification counters [admin-dev/themes/default/template/header.tpl:1]().
- **`nav.tpl`**: Implements the collapsible sidebar navigation [admin-dev/themes/default/template/nav.tpl:1]().

Sources: [admin-dev/themes/default/template/header.tpl:1-429](), [admin-dev/themes/new-theme/template/layout.tpl:1-168]()

---

## Security, Access Control, and Multi-Shop Context

### Access Control and Permissions
PrestaShop enforces role-based access control (RBAC) across admin controllers. Permissions are segregated into four capability levels: **VIEW**, **ADD**, **EDIT**, and **DELETE**, verified against the employee profile via `Permission` checks [classes/controller/AdminController.php:16](). Modern controllers enforce security via annotations or security attributes (`#[AdminSecurity]`) [src/PrestaShopBundle/Controller/Admin/CommonController.php:57]().

### Multi-Shop Context Management
Admin controllers integrate natively with PrestaShop's multi-store architecture. The active shop context dictates whether operations affect:
1. **`Shop::CONTEXT_ALL`**: All shops globally.
2. **`Shop::CONTEXT_GROUP`**: A specific shop group.
3. **`Shop::CONTEXT_SHOP`**: An individual shop instance.

This context is resolved during initialization and injected into database queries and ObjectModel persistence layers [classes/controller/AdminController.php:572-596]().

Sources: [classes/controller/AdminController.php:572-596](), [src/PrestaShopBundle/Controller/Admin/CommonController.php:102-141]()

---

# Page: URL Generation and Routing System

# URL Generation and Routing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1_bug_report.yml](.github/ISSUE_TEMPLATE/1_bug_report.yml)
- [INSTALL.txt](INSTALL.txt)
- [classes/Dispatcher.php](classes/Dispatcher.php)
- [classes/Link.php](classes/Link.php)
- [classes/Media.php](classes/Media.php)
- [classes/controller/Controller.php](classes/controller/Controller.php)
- [classes/controller/FrontController.php](classes/controller/FrontController.php)
- [classes/controller/ProductListingFrontController.php](classes/controller/ProductListingFrontController.php)
- [controllers/front/AddressController.php](controllers/front/AddressController.php)
- [controllers/front/AuthController.php](controllers/front/AuthController.php)
- [controllers/front/CartController.php](controllers/front/CartController.php)
- [controllers/front/OrderController.php](controllers/front/OrderController.php)
- [controllers/front/ProductController.php](controllers/front/ProductController.php)
- [controllers/front/SitemapController.php](controllers/front/SitemapController.php)
- [controllers/front/StoresController.php](controllers/front/StoresController.php)
- [src/Adapter/Address/Repository/AddressRepository.php](src/Adapter/Address/Repository/AddressRepository.php)
- [src/Adapter/Shop/Url/HelpProvider.php](src/Adapter/Shop/Url/HelpProvider.php)
- [src/Adapter/Tools.php](src/Adapter/Tools.php)
- [src/Core/Grid/Column/Type/Common/ToggleColumn.php](src/Core/Grid/Column/Type/Common/ToggleColumn.php)
- [src/Core/Grid/Definition/Factory/ContactGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ContactGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/MetaGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/MetaGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/ProfileGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ProfileGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/RequestSqlGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/RequestSqlGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/WebserviceKeyDefinitionFactory.php](src/Core/Grid/Definition/Factory/WebserviceKeyDefinitionFactory.php)
- [src/Core/Search/Filters/ContactFilters.php](src/Core/Search/Filters/ContactFilters.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/WebserviceController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/WebserviceController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/sql_request.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/sql_request.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/webservice.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/webservice.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/contacts.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/contacts.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/meta.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/meta.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/routing.yml](src/PrestaShopBundle/Resources/config/services/bundle/routing.yml)
- [src/PrestaShopBundle/Resources/config/services/core/localization.yml](src/PrestaShopBundle/Resources/config/services/core/localization.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/toggle.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/toggle.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/Blocks/showcase_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/Blocks/showcase_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/Blocks/meta_showcase_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/Blocks/meta_showcase_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Cms/Blocks/showcase_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Cms/Blocks/showcase_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/layouts_configuration.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/layouts_configuration.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/Blocks/exchange_rates.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Currency/Blocks/exchange_rates.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/Blocks/showcase_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Categories/Blocks/showcase_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/showcase_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Customer/Blocks/showcase_card.html.twig)
- [src/PrestaShopBundle/Routing/Converter/AbstractLegacyRouteProvider.php](src/PrestaShopBundle/Routing/Converter/AbstractLegacyRouteProvider.php)
- [src/PrestaShopBundle/Routing/Converter/CacheKeyGeneratorInterface.php](src/PrestaShopBundle/Routing/Converter/CacheKeyGeneratorInterface.php)
- [src/PrestaShopBundle/Routing/Converter/CacheProvider.php](src/PrestaShopBundle/Routing/Converter/CacheProvider.php)
- [src/PrestaShopBundle/Routing/Converter/Exception/ArgumentException.php](src/PrestaShopBundle/Routing/Converter/Exception/ArgumentException.php)
- [src/PrestaShopBundle/Routing/Converter/Exception/RouteNotFoundException.php](src/PrestaShopBundle/Routing/Converter/Exception/RouteNotFoundException.php)
- [src/PrestaShopBundle/Routing/Converter/Exception/RoutingException.php](src/PrestaShopBundle/Routing/Converter/Exception/RoutingException.php)
- [src/PrestaShopBundle/Routing/Converter/LegacyRoute.php](src/PrestaShopBundle/Routing/Converter/LegacyRoute.php)
- [src/PrestaShopBundle/Routing/Converter/LegacyRouteFactory.php](src/PrestaShopBundle/Routing/Converter/LegacyRouteFactory.php)
- [src/PrestaShopBundle/Routing/Converter/LegacyRouteProviderInterface.php](src/PrestaShopBundle/Routing/Converter/LegacyRouteProviderInterface.php)
- [src/PrestaShopBundle/Routing/Converter/LegacyUrlConverter.php](src/PrestaShopBundle/Routing/Converter/LegacyUrlConverter.php)
- [src/PrestaShopBundle/Routing/Converter/RouterProvider.php](src/PrestaShopBundle/Routing/Converter/RouterProvider.php)
- [src/PrestaShopBundle/Routing/Converter/RoutingCacheKeyGenerator.php](src/PrestaShopBundle/Routing/Converter/RoutingCacheKeyGenerator.php)
- [tests/Integration/PrestaShopBundle/Routing/Converter/LegacyUrlConverterTest.php](tests/Integration/PrestaShopBundle/Routing/Converter/LegacyUrlConverterTest.php)
- [tests/README.md](tests/README.md)
- [tests/Resources/TestCase/ExtendedTestCaseMethodsTrait.php](tests/Resources/TestCase/ExtendedTestCaseMethodsTrait.php)
- [tests/Unit/Adapter/Shop/Url/HelpProviderTest.php](tests/Unit/Adapter/Shop/Url/HelpProviderTest.php)
- [tests/Unit/Classes/Tax/TaxCalculatorCoreTest.php](tests/Unit/Classes/Tax/TaxCalculatorCoreTest.php)
- [tests/Unit/Classes/ToolsTest.php](tests/Unit/Classes/ToolsTest.php)
- [tests/Unit/Core/Cart/AmountImmutableTest.php](tests/Unit/Core/Cart/AmountImmutableTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/CacheProviderTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/CacheProviderTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/LegacyRouteFactoryTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/LegacyRouteFactoryTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/LegacyRouteTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/LegacyRouteTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/LegacyUrlConverterTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/LegacyUrlConverterTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/RouterProviderTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/RouterProviderTest.php)
- [tests/Unit/PrestaShopBundle/Routing/Converter/RoutingCacheKeyGeneratorTest.php](tests/Unit/PrestaShopBundle/Routing/Converter/RoutingCacheKeyGeneratorTest.php)
- [tests/Unit/PrestaShopBundle/Translation/Exporter/ThemeExporterTest.php](tests/Unit/PrestaShopBundle/Translation/Exporter/ThemeExporterTest.php)
- [tests/Unit/PrestaShopBundle/Translation/Factory/TranslationsFactoryTest.php](tests/Unit/PrestaShopBundle/Translation/Factory/TranslationsFactoryTest.php)
- [themes/_core/js/address.js](themes/_core/js/address.js)
- [themes/_core/js/cart.js](themes/_core/js/cart.js)
- [themes/_core/js/checkout-address.js](themes/_core/js/checkout-address.js)
- [themes/_core/js/checkout-delivery.js](themes/_core/js/checkout-delivery.js)
- [themes/_core/js/checkout-payment.js](themes/_core/js/checkout-payment.js)
- [themes/_core/js/checkout-steps.js](themes/_core/js/checkout-steps.js)
- [themes/_core/js/checkout.js](themes/_core/js/checkout.js)
- [themes/_core/js/common.js](themes/_core/js/common.js)
- [themes/_core/js/facets.js](themes/_core/js/facets.js)
- [themes/_core/js/listing.js](themes/_core/js/listing.js)
- [themes/_core/js/migrate-mute.js](themes/_core/js/migrate-mute.js)
- [themes/_core/js/product.js](themes/_core/js/product.js)
- [themes/_core/js/selectors.js](themes/_core/js/selectors.js)
- [themes/_core/js/theme.js](themes/_core/js/theme.js)

</details>



## Purpose and Scope

This document explains PrestaShop's URL generation and routing system, which consists of two complementary mechanisms: the **Dispatcher** for parsing incoming URLs and routing requests to appropriate controllers, and the **Link** class for generating SEO-friendly URLs. Together, these systems enable clean, rewritable URLs throughout the application.

For information about controller initialization and request lifecycle, see [Frontend Controllers and Request Lifecycle](5.1). For admin-specific routing patterns, see [Admin Controllers and Backend Interface](5.2). For back-office configuration of SEO and URL rewriting parameters, see `MetaController` [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php:37-41]().

---

## System Architecture Overview

PrestaShop's URL system operates bidirectionally: incoming requests are parsed by the `Dispatcher`, while outgoing URLs are generated by the `Link` class. Both components share a common understanding of route definitions and URL patterns.

### Routing Logic Flow

The following diagram illustrates the relationship between Natural Language URL patterns and the Code Entities that process incoming requests.

**Diagram: Routing System Code Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserURL["User visits:<br/>/en/electronics/12-laptop.html"]
        SEOParams["SEO Keywords:<br/>{id}, {rewrite}, {category}"]
    end

    subgraph "Code Entity Space"
        Dispatcher["DispatcherCore<br/>(classes/Dispatcher.php)"]
        Link["LinkCore<br/>(classes/Link.php)"]
        
        subgraph "Default Routes ($default_routes)"
            ProductRule["product_rule"]
            CategoryRule["category_rule"]
            ModuleRule["module"]
        end
        
        subgraph "Controllers"
            ProductCtrl["ProductControllerCore"]
            CategoryCtrl["CategoryControllerCore"]
        end
    end

    UserURL --> Dispatcher
    Dispatcher -- "matches" --> ProductRule
    ProductRule -- "routes to" --> ProductCtrl
    
    Link -- "uses" --> ProductRule
    ProductRule -- "generates" --> SEOParams
    SEOParams -- "becomes" --> UserURL
```

Sources: [classes/Dispatcher.php:32-123](), [classes/Link.php:15-20]()

---

## The Dispatcher: Request Routing

The `Dispatcher` class is responsible for parsing incoming URLs and determining which controller should handle the request. It uses pattern matching against predefined routes and custom routes stored in the database.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Dispatcher::getInstance()` | Singleton pattern for dispatcher access | [classes/Dispatcher.php:185-212]() |
| `$default_routes` | Predefined route patterns | [classes/Dispatcher.php:32-123]() |
| `dispatch()` | Main routing logic | [classes/Dispatcher.php:346-461]() |
| `loadRoutes()` | Load routes from DB and modules | [classes/Dispatcher.php:463-575]() |

Sources: [classes/Dispatcher.php:8-850]()

### Default Route Definitions

The dispatcher defines standard routes for core PrestaShop entities. Each route consists of a controller name, a URL pattern (rule), and keyword definitions.

**Example: Product Route Definition**
[classes/Dispatcher.php:97-114]()
```php
'product_rule' => [
    'controller' => 'product',
    'rule' => '{id}{-:id_product_attribute}-{rewrite}.html',
    'keywords' => [
        'id' => ['regexp' => '[0-9]+', 'param' => 'id_product'],
        'id_product_attribute' => ['regexp' => '[0-9]*+', 'param' => 'id_product_attribute'],
        'rewrite' => ['regexp' => self::REWRITE_PATTERN, 'param' => 'rewrite'],
        // ... additional metadata keywords
    ],
],
```

Sources: [classes/Dispatcher.php:97-114]()

---

## The Link Class: URL Generation

The `Link` class provides methods for generating URLs for all types of entities in PrestaShop. It handles protocol selection (HTTP/HTTPS), language prefixes, shop context, and URL rewriting.

### URL Generation Logic

The `Link` class relies on the `Dispatcher` to apply rewriting rules if enabled via the `PS_REWRITING_SETTINGS` configuration (`LinkCore` constructor [classes/Link.php:37-60]()).

The following diagram bridges the Natural Language Space to Code Entity Space for outgoing URL generation.

**Diagram: URL Generation Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        GeneratedURL["Output URL:<br/>/en/12-laptop.html"]
        AnchorParams["Anchor & Parameters:<br/>#anchor, ?preview=1"]
    end

    subgraph "Code Entity Space"
        LinkCore["LinkCore<br/>(classes/Link.php)"]
        GetProductLink["getProductLink()<br/>(classes/Link.php:123)"]
        DispatcherInst["DispatcherCore<br/>(classes/Dispatcher.php)"]
        BaseLink["getBaseLink() & getLangLink()"]
    end

    LinkCore --> GetProductLink
    GetProductLink --> BaseLink
    BaseLink --> DispatcherInst
    DispatcherInst -- "matches rule" --> GeneratedURL
    GeneratedURL --> AnchorParams
```

Sources: [classes/Link.php:37-60](), [classes/Link.php:123-144](), [classes/Dispatcher.php:8-25]()

### Key Generation Methods

- **`getProductLink()`**: Generates product URLs. It checks if the `Dispatcher` requires specific keywords like `category` or `manufacturer` to build the full path [classes/Link.php:123-301]().
- **`getCategoryLink()`**: Generates category URLs [classes/Link.php:535-598]().
- **`getPageLink()`**: Generates URLs for static pages (cart, order, etc.) by looking up the `Meta` table [classes/Link.php:303-424]().
- **`getAdminLink()`**: Generates Back Office URLs including the security `token` [classes/Link.php:968-1037]().

Sources: [classes/Link.php:123-1037]()

---

## Canonical Redirection

To prevent duplicate content and improve SEO, controllers verify if the requested URL matches the canonical URL generated by the `Link` class.

### Product Controller Redirection
The `ProductControllerCore` calls `canonicalRedirection` during its initialization phase [controllers/front/ProductController.php:122-163]().

[controllers/front/ProductController.php:67-97]()
```php
public function canonicalRedirection(string $canonical_url = ''): void
{
    // ... validation logic ...
    parent::canonicalRedirection($this->context->link->getProductLink(
        $this->product,
        null,
        null,
        null,
        null,
        null,
        $this->id_product_attribute
    ));
}
```

The base `FrontControllerCore::canonicalRedirection()` compares the current `REQUEST_URI` with the generated canonical URL and performs a `301 Moved Permanently` redirect if they differ [classes/controller/FrontController.php:1044-1117]().

Sources: [controllers/front/ProductController.php:67-97](), [classes/controller/FrontController.php:1044-1117]()

---

## Tools Class and URL Utilities

The `Tools` class contains static helper methods for URL manipulation and redirection.

### Redirect Logic

- **`Tools::redirect()`**: Standard frontend redirection. If a relative path is provided, it uses the `Link` class to resolve the full URL.
- **`Tools::redirectAdmin()`**: Specifically for the Back Office. It ensures the admin directory and shop URL are correctly prepended via `sanitizeAdminUrl()`.
- **`Tools::sanitizeAdminUrl()`**: Validates that an admin URL is absolute and contains the correct admin directory name.

Sources: [classes/Tools.php:122-203]()

### Domain and Protocol Detection

- **`Tools::getShopDomain()`**: Retrieves the configured domain for the shop.
- **`Tools::usingSecureMode()`**: Detects if the current request is over HTTPS.

Sources: [classes/Tools.php:336-433]()

---

## Language and Localization in URLs

PrestaShop supports multi-language URLs by prefixing the path with the language ISO code (e.g., `/en/`, `/fr/`).

### Language Link Generation
The `getLangLink()` method in the `Link` class determines if a language prefix should be added based on the `PS_REWRITING_SETTINGS` and the number of active languages [classes/Link.php:1196-1238]().

### Dispatcher Language Detection
During `dispatch()`, the system identifies the language from the URL to set the global `Context` [classes/Dispatcher.php:577-669]().

Sources: [classes/Link.php:1196-1238](), [classes/Dispatcher.php:577-669]()

---

## Summary of Key Classes

| Class Name | File Path | Role |
|------------|-----------|------|
| `DispatcherCore` | `classes/Dispatcher.php` | Request parsing and route matching. |
| `LinkCore` | `classes/Link.php` | URL building for products, categories, and pages. |
| `ToolsCore` | `classes/Tools.php` | Static utilities for redirects and domain detection. |
| `MetaController` | `src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php` | Backend controller for configuring traffic, SEO, and URLs [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php:37-41](). |

Sources: [classes/Dispatcher.php:8](), [classes/Link.php:15](), [classes/Tools.php:24](), [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MetaController.php:37-41]()

---

# Page: Web Service API (legacy REST/XML)

# Web Service API (legacy REST/XML)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-api/.htaccess](admin-api/.htaccess)
- [admin-api/index.php](admin-api/index.php)
- [admin-dev/index.php](admin-dev/index.php)
- [admin-dev/themes/new-theme/js/pages/webservice/index.ts](admin-dev/themes/new-theme/js/pages/webservice/index.ts)
- [admin-dev/themes/new-theme/scss/components/_choice_table.scss](admin-dev/themes/new-theme/scss/components/_choice_table.scss)
- [app/AdminAPIKernel.php](app/AdminAPIKernel.php)
- [app/config/admin-api/config_dev.yml](app/config/admin-api/config_dev.yml)
- [app/config/admin-api/config_prod.yml](app/config/admin-api/config_prod.yml)
- [autoload.php](autoload.php)
- [bin/console](bin/console)
- [classes/Attachment.php](classes/Attachment.php)
- [classes/exception/PrestaShopException.php](classes/exception/PrestaShopException.php)
- [classes/webservice/WebserviceException.php](classes/webservice/WebserviceException.php)
- [classes/webservice/WebserviceOutputBuilder.php](classes/webservice/WebserviceOutputBuilder.php)
- [classes/webservice/WebserviceOutputInterface.php](classes/webservice/WebserviceOutputInterface.php)
- [classes/webservice/WebserviceOutputJSON.php](classes/webservice/WebserviceOutputJSON.php)
- [classes/webservice/WebserviceOutputXML.php](classes/webservice/WebserviceOutputXML.php)
- [classes/webservice/WebserviceRequest.php](classes/webservice/WebserviceRequest.php)
- [classes/webservice/WebserviceSpecificManagementAttachments.php](classes/webservice/WebserviceSpecificManagementAttachments.php)
- [classes/webservice/WebserviceSpecificManagementImages.php](classes/webservice/WebserviceSpecificManagementImages.php)
- [classes/webservice/WebserviceSpecificManagementInterface.php](classes/webservice/WebserviceSpecificManagementInterface.php)
- [classes/webservice/WebserviceSpecificManagementSearch.php](classes/webservice/WebserviceSpecificManagementSearch.php)
- [index.php](index.php)
- [src/Adapter/Form/ChoiceProvider/ResourcesChoiceProvider.php](src/Adapter/Form/ChoiceProvider/ResourcesChoiceProvider.php)
- [src/Adapter/Webservice/CommandHandler/AbstractWebserviceKeyHandler.php](src/Adapter/Webservice/CommandHandler/AbstractWebserviceKeyHandler.php)
- [src/Adapter/Webservice/CommandHandler/AddWebserviceKeyHandler.php](src/Adapter/Webservice/CommandHandler/AddWebserviceKeyHandler.php)
- [src/Adapter/Webservice/CommandHandler/EditWebserviceKeyHandler.php](src/Adapter/Webservice/CommandHandler/EditWebserviceKeyHandler.php)
- [src/Adapter/Webservice/QueryHandler/GetWebserviceKeyForEditingHandler.php](src/Adapter/Webservice/QueryHandler/GetWebserviceKeyForEditingHandler.php)
- [src/Core/Domain/Webservice/Command/AddWebserviceKeyCommand.php](src/Core/Domain/Webservice/Command/AddWebserviceKeyCommand.php)
- [src/Core/Domain/Webservice/Command/EditWebserviceKeyCommand.php](src/Core/Domain/Webservice/Command/EditWebserviceKeyCommand.php)
- [src/Core/Domain/Webservice/CommandHandler/AddWebserviceKeyHandlerInterface.php](src/Core/Domain/Webservice/CommandHandler/AddWebserviceKeyHandlerInterface.php)
- [src/Core/Domain/Webservice/CommandHandler/EditWebserviceKeyHandlerInterface.php](src/Core/Domain/Webservice/CommandHandler/EditWebserviceKeyHandlerInterface.php)
- [src/Core/Domain/Webservice/Exception/DuplicateWebserviceKeyException.php](src/Core/Domain/Webservice/Exception/DuplicateWebserviceKeyException.php)
- [src/Core/Domain/Webservice/Exception/WebserviceConstraintException.php](src/Core/Domain/Webservice/Exception/WebserviceConstraintException.php)
- [src/Core/Domain/Webservice/Exception/WebserviceException.php](src/Core/Domain/Webservice/Exception/WebserviceException.php)
- [src/Core/Domain/Webservice/Exception/WebserviceKeyNotFoundException.php](src/Core/Domain/Webservice/Exception/WebserviceKeyNotFoundException.php)
- [src/Core/Domain/Webservice/Query/GetWebserviceKeyForEditing.php](src/Core/Domain/Webservice/Query/GetWebserviceKeyForEditing.php)
- [src/Core/Domain/Webservice/QueryHandler/GetWebserviceKeyForEditingHandlerInterface.php](src/Core/Domain/Webservice/QueryHandler/GetWebserviceKeyForEditingHandlerInterface.php)
- [src/Core/Domain/Webservice/QueryResult/EditableWebserviceKey.php](src/Core/Domain/Webservice/QueryResult/EditableWebserviceKey.php)
- [src/Core/Domain/Webservice/ValueObject/Key.php](src/Core/Domain/Webservice/ValueObject/Key.php)
- [src/Core/Domain/Webservice/ValueObject/Permission.php](src/Core/Domain/Webservice/ValueObject/Permission.php)
- [src/Core/Domain/Webservice/ValueObject/WebserviceKeyId.php](src/Core/Domain/Webservice/ValueObject/WebserviceKeyId.php)
- [src/Core/File/Exception/MaximumSizeExceededException.php](src/Core/File/Exception/MaximumSizeExceededException.php)
- [src/Core/File/FileUploader.php](src/Core/File/FileUploader.php)
- [src/Core/File/FileUploaderInterface.php](src/Core/File/FileUploaderInterface.php)
- [src/Core/Form/ChoiceProvider/PermissionsChoiceProvider.php](src/Core/Form/ChoiceProvider/PermissionsChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/DataHandler/WebserviceKeyFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/WebserviceKeyFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/WebserviceKeyFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/WebserviceKeyFormDataProvider.php)
- [src/Core/Webservice/ServerRequirementsChecker.php](src/Core/Webservice/ServerRequirementsChecker.php)
- [src/Core/Webservice/ServerRequirementsCheckerInterface.php](src/Core/Webservice/ServerRequirementsCheckerInterface.php)
- [src/PrestaShopBundle/Console/PrestaShopApplication.php](src/PrestaShopBundle/Console/PrestaShopApplication.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceConfigurationType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceConfigurationType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceKeyType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceKeyType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Payment/Preferences/PaymentModulePreferencesType.php](src/PrestaShopBundle/Form/Admin/Improve/Payment/Preferences/PaymentModulePreferencesType.php)
- [src/PrestaShopBundle/Form/Admin/Type/Material/MaterialMultipleChoiceTableType.php](src/PrestaShopBundle/Form/Admin/Type/Material/MaterialMultipleChoiceTableType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/payment/preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/payment/preferences.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/webservice.yml](src/PrestaShopBundle/Resources/config/services/adapter/webservice.yml)
- [src/PrestaShopBundle/Resources/config/services/core/webservice.yml](src/PrestaShopBundle/Resources/config/services/core/webservice.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/webservice_settings.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Webservice/webservice_settings.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/bootstrap_4_layout.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/bootstrap_4_layout.html.twig)
- [webservice/dispatcher.php](webservice/dispatcher.php)

</details>



This page documents PrestaShop’s legacy REST/XML Web Service API architecture. It covers the entry-point dispatcher, request orchestration via `WebserviceRequest`, formatting and output generation through `WebserviceOutputBuilder` and `WebserviceOutputXML`, and specialized management handlers such as `WebserviceSpecificManagementAttachments` and `WebserviceSpecificManagementImages`.

---

## 1. Webservice Entry Point & Dispatcher

All web service requests enter through the legacy dispatcher script located at `webservice/dispatcher.php`. This script handles bootstrapping the PrestaShop environment, authenticating the request via API keys, parsing incoming XML payloads, and delegating execution to the webservice core classes.

The request lifecycle in `webservice/dispatcher.php` proceeds as follows:
1. Buffering output and loading the core configuration `config/config.inc.php` [webservice/dispatcher.php:10-16]().
2. Initializing the service container and context [webservice/dispatcher.php:25-28]().
3. Resolving authentication credentials from HTTP Basic Auth (`PHP_AUTH_USER`) or the `ws_key` query parameter [webservice/dispatcher.php:44-58](). If authentication fails or is missing, a `401 Unauthorized` header and challenge are returned.
4. Reading raw request payloads (`POST`, `PUT`, `PATCH`) from `php://input` [webservice/dispatcher.php:63-69]().
5. Fetching the corresponding webservice class via `WebserviceKey::getClassFromKey($key)` and calling `fetch()` on the `WebserviceRequest` instance [webservice/dispatcher.php:77-87]().

```mermaid
graph TD
    Client["Client Request"] --> Dispatcher["webservice/dispatcher.php"]
    Dispatcher --> Boot["config/config.inc.php Bootstrapping"]
    Boot --> AuthCheck{"Authenticate Request"}
    AuthCheck -- "Invalid / Missing" --> AuthFail["Send 401 Unauthorized"]
    AuthCheck -- "Valid Key" --> ReadPayload["Read php://input Stream"]
    ReadPayload --> ResolveClass["WebserviceKey::getClassFromKey()"]
    ResolveClass --> Inst["WebserviceRequest::getInstance()"]
    Inst --> Exec["WebserviceRequest::fetch()"]
    Exec --> SendResp["Send Headers and Output Content"]

    style Dispatcher fill:none,stroke:#000,stroke-width:2px
    style Inst fill:none,stroke:#000,stroke-width:2px
    style Exec fill:none,stroke:#000,stroke-width:2px
```

Sources: `webservice/dispatcher.php:1-111`

---

## 2. Request Handling and Routing (`WebserviceRequest`)

The `WebserviceRequest` class (defined in `classes/webservice/WebserviceRequest.php`) manages the lifecycle of an API call, mapping URL segments to PrestaShop `ObjectModel` entities or specific handlers.

### Key Properties and Methods
- **Constants**: Defines HTTP methods as bitmask/integer constants: `HTTP_GET` (1), `HTTP_POST` (2), `HTTP_PUT` (4), `HTTP_PATCH` (8) [classes/webservice/WebserviceRequest.php:6-11]().
- **Singleton Pattern**: Uses `getInstance()` and `$ws_current_classname` to support class overrides [classes/webservice/WebserviceRequest.php:210-217]().
- **Resource Registry**: `getResources()` returns a complete map of exposed API resources (e.g., `addresses`, `carriers`, `carts`, `categories`) and their backing ORM classes [classes/webservice/WebserviceRequest.php:254-262]().

Sources: `classes/webservice/WebserviceRequest.php:6-262`

---

## 3. Output Builders and Renderers

When a request executes successfully, output builders format the data into the requested format (primarily XML or JSON).

### `WebserviceOutputBuilder`
The base output builder (`classes/webservice/WebserviceOutputBuilder.php`) manages HTTP status codes, response headers (`Access-Time`, `PSWS-Version`, `Content-Type`), and delegates rendering to an implementation of `WebserviceOutputInterface`.

- **Status Codes**: Maps numeric HTTP status codes (200, 201, 204, 400, 401, 403, 404, 405, 500) to standard protocol header strings [classes/webservice/WebserviceOutputBuilder.php:195-235]().
- **Header Management**: Validates header keys and values using `Validate::isCleanHtml()` before assignment [classes/webservice/WebserviceOutputBuilder.php:130-138]().

Sources: `classes/webservice/WebserviceOutputBuilder.php:10-235`

### `WebserviceOutputXML`
The XML rendering engine (`classes/webservice/WebserviceOutputXML.php`) implements `WebserviceOutputInterface` to generate the hierarchical XML document structure used by the legacy API.

- **Content-Type**: Declares `text/xml` [classes/webservice/WebserviceOutputXML.php:39-42]().
- **Node Rendering**: `renderField()` constructs individual XML elements, handling multi-language (`i18n`) fields with `<language>` child elements, `CDATA` wrapping, and XLink attributes (`xlink:href`) for related resource associations [classes/webservice/WebserviceOutputXML.php:78-139]().
- **Document Root**: `overrideContent()` wraps rendered fragments inside the root `<prestashop xmlns:xlink="http://www.w3.org/1999/xlink">` element [classes/webservice/WebserviceOutputXML.php:173-181]().

Sources: `classes/webservice/WebserviceOutputXML.php:6-181`

---

## 4. Specific Management Classes

Certain resources require specialized logic outside standard CRUD operations on database rows—specifically when dealing with binary files, images, or multipart streams.

### Attachment Management (`WebserviceSpecificManagementAttachments`)
The `WebserviceSpecificManagementAttachmentsCore` class (`classes/webservice/WebserviceSpecificManagementAttachments.php`) handles binary file uploads and downloads for `Attachment` resources under the `/api/attachments/file/...` route.

```mermaid
graph TD
    Req["API Request /api/attachments/..."] --> CheckSeg{"urlSegment[1] == 'file'?"}
    CheckSeg -- "Yes" --> MethodCheck{"HTTP Method?"}
    MethodCheck -- "GET / HEAD" --> ExecGet["executeFileGetAndHead()"]
    ExecGet --> Stream["Stream File Content with Mime Headers"]
    MethodCheck -- "POST / PUT" --> ExecAdd["executeFileAddAndEdit()"]
    ExecAdd --> SaveFile["Save Uploaded File to Download Dir"]
    SaveFile --> Fallback["Emulate Entity GET Response"]
    CheckSeg -- "No" --> DefaultCRUD["Standard ObjectModel XML/JSON CRUD"]

    style Req fill:none,stroke:#000,stroke-width:2px
    style WebserviceSpecificManagementAttachmentsCore["WebserviceSpecificManagementAttachmentsCore"] fill:none,stroke:#000,stroke-width:2px
```

- **File Download**: When `urlSegment[1] == 'file'` and method is `GET`, headers (`Content-Type`, `Content-Length`, `Content-Disposition`) are set using the file's metadata, and raw file contents are returned [classes/webservice/WebserviceSpecificManagementAttachments.php:98-107]().
- **File Upload**: Handles `POST` or `PUT` multipart/binary uploads, attaches the file to the `Attachment` model, updates file sizes, and recalculates product attachment caches [classes/webservice/WebserviceSpecificManagementAttachments.php:182-199]() (see also `Attachment` model implementation in `classes/Attachment.php:69-115]`).

Sources: `classes/webservice/WebserviceSpecificManagementAttachments.php:18-200`, `classes/Attachment.php:69-115`

### Image Management (`WebserviceSpecificManagementImages`)
The `WebserviceSpecificManagementImagesCore` class (`classes/webservice/WebserviceSpecificManagementImages.php`) provides binary and resized image streaming for products, categories, manufacturers, suppliers, stores, and general assets.

- **Image Resource Loading**: Maps image extensions (`jpg`, `jpeg`, `png`, `gif`, `webp`) to PHP GD creation functions (`imagecreatefromjpeg`, `imagecreatefrompng`, etc.) [classes/webservice/WebserviceSpecificManagementImages.php:125-148]().
- **Content Delivery**: Sets appropriate `Content-Type` headers and outputs binary image streams via `getContent()` [classes/webservice/WebserviceSpecificManagementImages.php:114-162]().

Sources: `classes/webservice/WebserviceSpecificManagementImages.php:8-162`

---

## 5. Resource Configuration and Back Office Integration

Webservice keys and their associated resource permissions are configured in the PrestaShop administration panel.

- **Model Definition**: Object models declare webservice behavior via the `$webserviceParameters` property (e.g., `AttachmentCore::$webserviceParameters` defining node names, hidden fields, and associations) [classes/Attachment.php:46-64]().
- **Form Type**: The Symfony form type `PrestaShopBundle\Form\Admin\Configure\AdvancedParameters\Webservice\WebserviceKeyType` manages key creation, validation of key length constraints (`Key::LENGTH`), and multi-choice resource permission matrices [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceKeyType.php:26-163]().

Sources: `classes/Attachment.php:46-64`, `src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Webservice/WebserviceKeyType.php:26-163`

---

# Page: User Interface Systems

# User Interface Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/countries/helpers/list/list_footer.tpl](admin-dev/themes/default/template/controllers/countries/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/controllers/stores/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/stores/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/stores/helpers/options/options.tpl](admin-dev/themes/default/template/controllers/stores/helpers/options/options.tpl)
- [admin-dev/themes/default/template/controllers/tabs/helpers/index.php](admin-dev/themes/default/template/controllers/tabs/helpers/index.php)
- [admin-dev/themes/default/template/controllers/tabs/helpers/list/index.php](admin-dev/themes/default/template/controllers/tabs/helpers/list/index.php)
- [admin-dev/themes/default/template/controllers/tabs/helpers/list/list_content.tpl](admin-dev/themes/default/template/controllers/tabs/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/controllers/tabs/index.php](admin-dev/themes/default/template/controllers/tabs/index.php)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_content.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_footer.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_header.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/helpers/form/form.tpl](admin-dev/themes/default/template/helpers/form/form.tpl)
- [admin-dev/themes/default/template/helpers/form/form_category.tpl](admin-dev/themes/default/template/helpers/form/form_category.tpl)
- [admin-dev/themes/default/template/helpers/list/list_content.tpl](admin-dev/themes/default/template/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/helpers/list/list_footer.tpl](admin-dev/themes/default/template/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/helpers/list/list_header.tpl](admin-dev/themes/default/template/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/helpers/options/options.tpl](admin-dev/themes/default/template/helpers/options/options.tpl)
- [admin-dev/themes/default/template/helpers/uploader/ajax.tpl](admin-dev/themes/default/template/helpers/uploader/ajax.tpl)
- [admin-dev/themes/default/template/helpers/uploader/simple.tpl](admin-dev/themes/default/template/helpers/uploader/simple.tpl)
- [admin-dev/themes/default/template/helpers/view/view.tpl](admin-dev/themes/default/template/helpers/view/view.tpl)
- [classes/Uploader.php](classes/Uploader.php)
- [classes/helper/Helper.php](classes/helper/Helper.php)
- [classes/helper/HelperForm.php](classes/helper/HelperForm.php)
- [classes/helper/HelperImageUploader.php](classes/helper/HelperImageUploader.php)
- [classes/helper/HelperList.php](classes/helper/HelperList.php)
- [classes/helper/HelperOptions.php](classes/helper/HelperOptions.php)
- [classes/helper/HelperUploader.php](classes/helper/HelperUploader.php)
- [classes/helper/HelperView.php](classes/helper/HelperView.php)
- [classes/tax/Tax.php](classes/tax/Tax.php)
- [classes/tax/TaxRule.php](classes/tax/TaxRule.php)
- [classes/tax/TaxRulesGroup.php](classes/tax/TaxRulesGroup.php)
- [controllers/admin/AdminStoresController.php](controllers/admin/AdminStoresController.php)
- [controllers/admin/AdminTaxRulesGroupController.php](controllers/admin/AdminTaxRulesGroupController.php)
- [js/admin.js](js/admin.js)
- [src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php](src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php)
- [src/Core/Domain/Product/Command/AddProductCommand.php](src/Core/Domain/Product/Command/AddProductCommand.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php](src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/form.yml](src/PrestaShopBundle/Resources/config/services/adapter/form.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature)
- [tests/Integration/Classes/GetFrontFeaturesStaticTest.php](tests/Integration/Classes/GetFrontFeaturesStaticTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php)

</details>



This document provides an overview of the user interface systems in PrestaShop, focusing on the form handling, UI components, and theme management that power both the back office (admin) and front office (customer-facing) interfaces.

For information about controllers and routing that handle requests, see [Controllers and Request Handling](#5).

## Overview

PrestaShop's UI systems are divided into several key components that manage the transition from raw data to rendered HTML and interactive elements.

1.  **Form System** — Modern Symfony-based framework for form creation and processing.
2.  **Helper Classes** — Legacy UI components (`HelperList`, `HelperForm`) for standard admin interfaces.
3.  **Admin UI Components** — JavaScript utilities, SCSS themes, and Twig-based UI kits for the back office.
4.  **Grid System** — A modern component for rendering data tables in the admin panel.
5.  **Theme System** — Front office theme management and asset handling.

```mermaid
flowchart TB
    subgraph "UI Systems Namespace"
        FORM["ProductFormDataProvider"]
        HELPERFORM["HelperFormCore"]
        HELPERLIST["HelperListCore"]
        ADMINSTORE["AdminStoresControllerCore"]
    end
    
    subgraph "Data Layer & Models"
        MODEL["ObjectModel"]
        DB["Database / Configuration"]
    end
    
    ADMINSTORE --> HELPERFORM
    ADMINSTORE --> HELPERLIST
    HELPERFORM --> MODEL
    HELPERLIST --> MODEL
    FORM --> MODEL
    MODEL --> DB
```

Sources:
- [classes/helper/Helper.php:6-47]()
- [classes/helper/HelperList.php:11-25]()
- [classes/helper/HelperForm.php:6-25]()
- [controllers/admin/AdminStoresController.php:12-22]()

## Form System and Data Providers (#6.1)

PrestaShop utilizes the Symfony Form component to manage complex data entry in the modern admin interface. This system decouples form definition from data persistence using the CQRS (Command Query Responsibility Segregation) pattern.

For details, see [Form System and Data Providers](#6.1).

### Key Components
- **Form Types**: Classes extending `AbstractType` configured via dependency injection containers [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-52]().
- **Data Providers**: Services like `ProductFormDataProvider` responsible for fetching data to populate forms via query buses [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]().
- **Data Handlers**: Services that process submitted data, typically by dispatching a `Command` to the command bus.

Sources:
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-52]()
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml:1-30]()

## Admin UI Helpers and JavaScript (#6.2)

Legacy admin controllers (`AdminControllerCore` and controllers like `AdminStoresControllerCore`) rely on the `Helper` class hierarchy to generate standard UI elements using Smarty templates.

For details, see [Admin UI Helpers and JavaScript](#6.2).

### Legacy Helper Classes
- **HelperForm**: Generates forms based on structured array definitions [classes/helper/HelperForm.php:38-44]().
- **HelperList**: Renders data tables with filtering, sorting, and pagination [classes/helper/HelperList.php:180-217]().
- **HelperOptions**: Specifically designed for managing system settings stored in the `configuration` table [admin-dev/themes/default/template/helpers/options/options.tpl:18-38]().

### Admin JavaScript Utilities
The core admin interface is supported by `js/admin.js`, which provides essential utilities for URL sanitization (`str2url`) and friendly URL syncing (`copy2friendlyURL`) [js/admin.js:11-134]().

Sources:
- [classes/helper/Helper.php:48-88]()
- [classes/helper/HelperForm.php:6-44]()
- [classes/helper/HelperList.php:11-25]()
- [js/admin.js:11-134]()
- [controllers/admin/AdminStoresController.php:12-66]()

## Theme Management and Frontend Templates (#6.3)

The frontend interface is managed through a theme system that combines Smarty templates, CSS/SCSS assets, and JavaScript.

For details, see [Theme Management and Frontend Templates](#6.3).

### Theme Structure
Themes are organized in the `/themes` directory. Admin and frontend templates leverage Twig and Smarty layouts for rendering UI kit elements.

Sources:
- [admin-dev/themes/default/template/helpers/form/form.tpl:1-30]()
- [admin-dev/themes/default/template/helpers/options/options.tpl:1-26]()

## Grid System (#6.4)

The Grid system is the modern replacement for `HelperList` in Symfony-based admin pages. It provides a robust, component-based way to display and interact with data lists using definition factories, query builders, and Twig rendering.

For details, see [Grid System](#6.4).

Sources:
- [classes/helper/HelperList.php:187-217]()
- [admin-dev/themes/default/template/helpers/list/list_header.tpl:104-162]()

## Multi-Shop UI Integration

UI systems must account for the multi-shop architecture. Modern forms integrate multi-shop extensions, while legacy helpers like `HelperOptions` and `HelperForm` include specific logic to render multi-shop checkboxes and handle parameter overriding [admin-dev/themes/default/template/helpers/options/options.tpl:38-68]().

Sources:
- [admin-dev/themes/default/template/helpers/options/options.tpl:38-68]()
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:12-17]()

---

# Page: Form System and Data Providers

# Form System and Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/components/form/change-password-control.ts](admin-dev/themes/new-theme/js/components/form/change-password-control.ts)
- [admin-dev/themes/new-theme/js/pages/currency/ExchangeRatesUpdateScheduler.ts](admin-dev/themes/new-theme/js/pages/currency/ExchangeRatesUpdateScheduler.ts)
- [admin-dev/themes/new-theme/js/pages/employee/EmployeeForm.ts](admin-dev/themes/new-theme/js/pages/employee/EmployeeForm.ts)
- [admin-dev/themes/new-theme/js/pages/employee/employee-form-map.ts](admin-dev/themes/new-theme/js/pages/employee/employee-form-map.ts)
- [admin-dev/themes/new-theme/js/pages/error/index.ts](admin-dev/themes/new-theme/js/pages/error/index.ts)
- [admin-dev/themes/new-theme/js/pages/geolocation/index.ts](admin-dev/themes/new-theme/js/pages/geolocation/index.ts)
- [admin-dev/themes/new-theme/js/pages/import-data/ImportBatchSizeCalculator.ts](admin-dev/themes/new-theme/js/pages/import-data/ImportBatchSizeCalculator.ts)
- [admin-dev/themes/new-theme/js/pages/improve/design_positions/positions-list-handler.ts](admin-dev/themes/new-theme/js/pages/improve/design_positions/positions-list-handler.ts)
- [admin-dev/themes/new-theme/js/pages/localization/index.ts](admin-dev/themes/new-theme/js/pages/localization/index.ts)
- [admin-dev/themes/new-theme/js/pages/maintenance/index.ts](admin-dev/themes/new-theme/js/pages/maintenance/index.ts)
- [admin-dev/themes/new-theme/js/pages/order/create/create-order-map.ts](admin-dev/themes/new-theme/js/pages/order/create/create-order-map.ts)
- [admin-dev/themes/new-theme/js/pages/order/create/customer-manager.ts](admin-dev/themes/new-theme/js/pages/order/create/customer-manager.ts)
- [admin-dev/themes/new-theme/js/pages/order/create/customer-renderer.ts](admin-dev/themes/new-theme/js/pages/order/create/customer-renderer.ts)
- [admin-dev/themes/new-theme/js/pages/order/create/event-map.ts](admin-dev/themes/new-theme/js/pages/order/create/event-map.ts)
- [admin-dev/themes/new-theme/js/pages/sql-manager/index.ts](admin-dev/themes/new-theme/js/pages/sql-manager/index.ts)
- [admin-dev/themes/new-theme/js/pages/themes/delete-theme-handler.ts](admin-dev/themes/new-theme/js/pages/themes/delete-theme-handler.ts)
- [admin-dev/themes/new-theme/scss/components/_form.scss](admin-dev/themes/new-theme/scss/components/_form.scss)
- [admin-dev/themes/new-theme/scss/components/_form_popover_error.scss](admin-dev/themes/new-theme/scss/components/_form_popover_error.scss)
- [admin-dev/themes/new-theme/scss/components/_translatable_input.scss](admin-dev/themes/new-theme/scss/components/_translatable_input.scss)
- [src/Adapter/Customer/QueryHandler/SearchCustomersHandler.php](src/Adapter/Customer/QueryHandler/SearchCustomersHandler.php)
- [src/Adapter/Domain/LocalizedObjectModelTrait.php](src/Adapter/Domain/LocalizedObjectModelTrait.php)
- [src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php](src/Adapter/Form/ChoiceProvider/InstalledPaymentModulesChoiceProvider.php)
- [src/Adapter/Language/LanguageCopier.php](src/Adapter/Language/LanguageCopier.php)
- [src/Adapter/Language/LanguageDataProvider.php](src/Adapter/Language/LanguageDataProvider.php)
- [src/Adapter/Language/LanguagePackInstaller.php](src/Adapter/Language/LanguagePackInstaller.php)
- [src/Adapter/Language/LanguageValidator.php](src/Adapter/Language/LanguageValidator.php)
- [src/Adapter/Language/Pack/LanguagePackImporter.php](src/Adapter/Language/Pack/LanguagePackImporter.php)
- [src/Adapter/Product/Combination/Update/Filler/StockInformationFiller.php](src/Adapter/Product/Combination/Update/Filler/StockInformationFiller.php)
- [src/Adapter/Product/CommandHandler/AbstractBulkHandler.php](src/Adapter/Product/CommandHandler/AbstractBulkHandler.php)
- [src/Adapter/Product/CommandHandler/BulkDuplicateProductHandler.php](src/Adapter/Product/CommandHandler/BulkDuplicateProductHandler.php)
- [src/Adapter/Product/CommandHandler/BulkUpdateProductStatusHandler.php](src/Adapter/Product/CommandHandler/BulkUpdateProductStatusHandler.php)
- [src/Adapter/Product/CommandHandler/DuplicateProductHandler.php](src/Adapter/Product/CommandHandler/DuplicateProductHandler.php)
- [src/Adapter/Product/CommandHandler/UpdateProductHandler.php](src/Adapter/Product/CommandHandler/UpdateProductHandler.php)
- [src/Adapter/Product/Update/Filler/BasicInformationFiller.php](src/Adapter/Product/Update/Filler/BasicInformationFiller.php)
- [src/Adapter/Product/Update/Filler/DetailsFiller.php](src/Adapter/Product/Update/Filler/DetailsFiller.php)
- [src/Adapter/Product/Update/Filler/OptionsFiller.php](src/Adapter/Product/Update/Filler/OptionsFiller.php)
- [src/Adapter/Product/Update/Filler/ProductFiller.php](src/Adapter/Product/Update/Filler/ProductFiller.php)
- [src/Adapter/Product/Update/Filler/SeoFiller.php](src/Adapter/Product/Update/Filler/SeoFiller.php)
- [src/Adapter/Product/Update/Filler/ShippingFiller.php](src/Adapter/Product/Update/Filler/ShippingFiller.php)
- [src/Adapter/Product/Update/Filler/StockInformationFiller.php](src/Adapter/Product/Update/Filler/StockInformationFiller.php)
- [src/Adapter/Product/Update/ProductAttachmentUpdater.php](src/Adapter/Product/Update/ProductAttachmentUpdater.php)
- [src/Adapter/Product/Update/ProductIndexationUpdater.php](src/Adapter/Product/Update/ProductIndexationUpdater.php)
- [src/Adapter/Product/Validate/ProductSupplierValidator.php](src/Adapter/Product/Validate/ProductSupplierValidator.php)
- [src/Core/Domain/Customer/Query/SearchCustomers.php](src/Core/Domain/Customer/Query/SearchCustomers.php)
- [src/Core/Domain/Customer/QueryHandler/SearchCustomersHandlerInterface.php](src/Core/Domain/Customer/QueryHandler/SearchCustomersHandlerInterface.php)
- [src/Core/Domain/Product/Command/AddProductCommand.php](src/Core/Domain/Product/Command/AddProductCommand.php)
- [src/Core/Domain/Product/Command/BulkDuplicateProductCommand.php](src/Core/Domain/Product/Command/BulkDuplicateProductCommand.php)
- [src/Core/Domain/Product/Command/BulkUpdateProductStatusCommand.php](src/Core/Domain/Product/Command/BulkUpdateProductStatusCommand.php)
- [src/Core/Domain/Product/Command/DuplicateProductCommand.php](src/Core/Domain/Product/Command/DuplicateProductCommand.php)
- [src/Core/Domain/Product/Command/UpdateProductCommand.php](src/Core/Domain/Product/Command/UpdateProductCommand.php)
- [src/Core/Domain/Product/CommandHandler/BulkDuplicateProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/BulkDuplicateProductHandlerInterface.php)
- [src/Core/Domain/Product/CommandHandler/DuplicateProductHandlerInterface.php](src/Core/Domain/Product/CommandHandler/DuplicateProductHandlerInterface.php)
- [src/Core/Domain/Product/Exception/CannotBulkDuplicateProductException.php](src/Core/Domain/Product/Exception/CannotBulkDuplicateProductException.php)
- [src/Core/Domain/Product/Stock/Command/UpdateProductStockAvailableCommand.php](src/Core/Domain/Product/Stock/Command/UpdateProductStockAvailableCommand.php)
- [src/Core/Domain/Product/Stock/CommandHandler/UpdateProductStockHandlerInterface.php](src/Core/Domain/Product/Stock/CommandHandler/UpdateProductStockHandlerInterface.php)
- [src/Core/Domain/Product/Stock/ValueObject/LowStockThreshold.php](src/Core/Domain/Product/Stock/ValueObject/LowStockThreshold.php)
- [src/Core/Domain/Product/ValueObject/Dimension.php](src/Core/Domain/Product/ValueObject/Dimension.php)
- [src/Core/Form/ChoiceProvider/NonInstalledLocalizationChoiceProvider.php](src/Core/Form/ChoiceProvider/NonInstalledLocalizationChoiceProvider.php)
- [src/Core/Form/IdentifiableObject/CommandBuilder/Product/UpdateProductCommandsBuilder.php](src/Core/Form/IdentifiableObject/CommandBuilder/Product/UpdateProductCommandsBuilder.php)
- [src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/ProductFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProvider.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php)
- [src/Core/Language/Copier/LanguageCopierConfig.php](src/Core/Language/Copier/LanguageCopierConfig.php)
- [src/Core/Language/Copier/LanguageCopierConfigInterface.php](src/Core/Language/Copier/LanguageCopierConfigInterface.php)
- [src/Core/Language/Copier/LanguageCopierInterface.php](src/Core/Language/Copier/LanguageCopierInterface.php)
- [src/Core/Language/LanguageValidatorInterface.php](src/Core/Language/LanguageValidatorInterface.php)
- [src/Core/Language/Pack/LanguagePackInstallerInterface.php](src/Core/Language/Pack/LanguagePackInstallerInterface.php)
- [src/Core/Language/Pack/Loader/LanguagePackLoaderInterface.php](src/Core/Language/Pack/Loader/LanguagePackLoaderInterface.php)
- [src/Core/Language/Pack/Loader/RemoteLanguagePackLoader.php](src/Core/Language/Pack/Loader/RemoteLanguagePackLoader.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/TrafficSeo/Meta/MetaType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/TrafficSeo/Meta/MetaType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyExchangeRateType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyExchangeRateType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyFormDataProvider.php](src/PrestaShopBundle/Form/Admin/Improve/International/Currencies/CurrencyFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php](src/PrestaShopBundle/Form/Admin/Sell/Order/CartSummaryType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationAvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationFormType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationImagesChoiceType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationPriceImpactType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Combination/CombinationStockType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/AvailabilityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/QuantityType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockMovementType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/Stock/StockType.php)
- [src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php](src/PrestaShopBundle/Form/Admin/Type/ProductSearchType.php)
- [src/PrestaShopBundle/Form/Admin/Type/TranslatableType.php](src/PrestaShopBundle/Form/Admin/Type/TranslatableType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/_advanced_parameters.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/_advanced_parameters.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/data_configuration.yml](src/PrestaShopBundle/Resources/config/services/adapter/data_configuration.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/form.yml](src/PrestaShopBundle/Resources/config/services/adapter/form.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml](src/PrestaShopBundle/Resources/config/services/adapter/product/_combination_feature_value.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_data_provider.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_data_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_handler.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_handler.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form.yml](src/PrestaShopBundle/Resources/config/services/core/form.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/command_builder.yml](src/PrestaShopBundle/Resources/config/services/core/form/command_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml)
- [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml](src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml)
- [src/PrestaShopBundle/Resources/config/services/core/help.yml](src/PrestaShopBundle/Resources/config/services/core/help.yml)
- [src/PrestaShopBundle/Resources/config/services/core/language.yml](src/PrestaShopBundle/Resources/config/services/core/language.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/Combination/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/macros.html.twig](src/PrestaShopBundle/Resources/views/Admin/macros.html.twig)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/AddProductFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/Combination/UpdateCombinationFeatureValuesFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/DetailsAssertionFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/DetailsAssertionFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateStatusFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Product/UpdateStatusFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature](tests/Integration/Behaviour/Features/Scenario/Product/Combination/update_combination_feature_values.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/bulk_update_product_status.feature](tests/Integration/Behaviour/Features/Scenario/Product/bulk_update_product_status.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/update_status.feature](tests/Integration/Behaviour/Features/Scenario/Product/update_status.feature)
- [tests/Integration/Classes/GetFrontFeaturesStaticTest.php](tests/Integration/Classes/GetFrontFeaturesStaticTest.php)
- [tests/Integration/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Employee/EmployeeTypeTest.php](tests/Integration/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Employee/EmployeeTypeTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/BasicInformationFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/BasicInformationFillerTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/OptionsFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/OptionsFillerTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/PricesFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/PricesFillerTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/ProductFillerTestCase.php](tests/Unit/Adapter/Product/Update/Filler/ProductFillerTestCase.php)
- [tests/Unit/Adapter/Product/Update/Filler/SeoFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/SeoFillerTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/ShippingFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/ShippingFillerTest.php)
- [tests/Unit/Adapter/Product/Update/Filler/StockInformationFillerTest.php](tests/Unit/Adapter/Product/Update/Filler/StockInformationFillerTest.php)
- [tests/Unit/Core/Domain/ValueObject/DimensionTest.php](tests/Unit/Core/Domain/ValueObject/DimensionTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/CommandBuilder/Product/ProductStockAvailableCommandsBuilderTest.php](tests/Unit/Core/Form/IdentifiableObject/CommandBuilder/Product/ProductStockAvailableCommandsBuilderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/CommandBuilder/Product/UpdateProductCommandsBuilderTest.php](tests/Unit/Core/Form/IdentifiableObject/CommandBuilder/Product/UpdateProductCommandsBuilderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CombinationFormDataProviderTest.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php)

</details>



This page provides a technical overview of PrestaShop's form handling architecture, focusing on the modern Symfony-based implementation used in the Back Office. The system leverages Symfony Form components while introducing specialized layers for data retrieval (`FormDataProviderInterface`), persistence (`DataHandler`), command orchestration (`CommandBuilder`), and handling to support the CQRS (Command Query Responsibility Segregation) pattern.

---

## 1. Architecture Overview

PrestaShop's modern form system enforces a strict separation of concerns. Controllers do not execute direct business logic; instead, they delegate form creation, request handling, and persistence to dedicated service layers.

### Core Workflow Diagram

```mermaid
graph TD
    subgraph "RequestLayer"
        AC["AdminController"]
    end

    subgraph "FormComposition"
        FB["FormBuilder"]
        FT["FormType"]
        FDP["ProductFormDataProvider"]
    end

    subgraph "DataHandlingAndPersistence"
        FH["FormHandler"]
        FDH["ProductFormDataHandler"]
        CB["CommandBus"]
        CH["CommandHandler"]
    end

    AC -->|RequestForm| FB
    FB -->|GetData| FDP
    FDP -->|QueryData| QB["QueryBus"]
    FB -->|Build| FT
    AC -->|Submit| FH
    FH -->|Process| FDH
    FDH -->|Dispatch| CB
    CB -->|Execute| CH
    CH -->|Update| DB[("Database")]
```

Sources:
- [src/PrestaShopBundle/Resources/config/services/core/form/form_builder.yml:1-10]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml:1-10]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_handler.yml:1-10]()

---

## 2. Key Components

### Form Data Providers
Data Providers fetch data from the domain layer and format it into structured arrays consumable by Symfony forms. They implement `PrestaShop\PrestaShop\Core\Form\IdentifiableObject\DataProvider\FormDataProviderInterface`. 

For instance, `ProductFormDataProvider` queries the domain via the query bus and structures data across multiple tabs and sections (`header`, `description`, `details`, `stock`, `pricing`, `seo`, `shipping`, `options`) [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]().

```php
public function getData($id): array
{
    $productId = (int) $id;
    $shopConstraint = ShopConstraint::shop($this->contextShopId ?? $this->defaultShopId);
    
    $productForEditing = $this->queryBus->handle(
        new GetProductForEditing($productId, $shopConstraint, $this->contextLangId)
    );

    return [
        'id' => $productId,
        'header' => $this->extractHeaderData($productForEditing),
        'pricing' => $this->extractPricingData($productForEditing),
        // ... other sections
    ];
}
```

DataProvider services for core entities are registered in dependency injection containers [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml:1-137]().

Sources:
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]()
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_provider.yml:1-137]()

### Form Data Handlers
Data Handlers process submitted, validated form data. Their primary role is to translate form arrays back into domain commands (e.g., `UpdateProductCommand`), which are then dispatched through the command bus. Data handlers are registered under `[src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml:1-134]()`.

### Form Handlers
The `FormHandler` class orchestrates the overall form submission flow:
1. Handling the HTTP `Request`.
2. Checking if the form has been submitted and validated.
3. Delegating persistence to the Data Handler.
4. Dispatching domain hooks (e.g., `action{Entity}FormHandler`).

Concrete form handlers for shop parameters, performance, and international options are configured in `[src/PrestaShopBundle/Resources/config/services/bundle/form/form_handler.yml:1-113]()`.

### Command Builders
For complex forms such as product editing, multiple domain commands must be derived from a single form submission. PrestaShop uses tagged `CommandBuilder` services (such as `ProductCommandsBuilder`, `TagsCommandsBuilder`, `CarriersCommandsBuilder`) to parse different parts of the form array and generate granular commands via the `core.product_command_builder` tag [src/PrestaShopBundle/Resources/config/services/core/form/command_builder.yml:1-86]().

Sources:
- [src/PrestaShopBundle/Resources/config/services/core/form/form_data_handler.yml:1-134]()
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_handler.yml:1-113]()
- [src/PrestaShopBundle/Resources/config/services/core/form/command_builder.yml:1-86]()

---

## 3. Form Type Service Binding and Choice Providers

Form types are autowired and configured globally via container parameter binding. Common context variables—such as active locales, multi-store status, and default currency configurations—are injected into all form types under `PrestaShopBundle\Form\` using expression language syntax [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-44]().

Choice providers supply data arrays for drop-down menus, choice lists, and selectors across admin forms. They are declared in `[src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml:1-152]()`:
- `CurrencyByIdChoiceProvider`
- `GroupByIdChoiceProvider`
- `OrderStateByIdChoiceProvider`
- `LanguageChoiceProvider`

Sources:
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_type.yml:1-44]()
- [src/PrestaShopBundle/Resources/config/services/core/form/choice_provider.yml:1-152]()

---

## 4. Form Rendering and UI Kit

PrestaShop forms use a custom Bootstrap 4 layout and UI Kit (`prestashop_ui_kit_base.html.twig`), supporting:
- **Multi-shop checkboxes**: Applying modifications across multiple selected shops.
- **Translatable inputs**: Tabbed or dropdown-based language toggles for localized fields.
- **Material Design components**: Styled checkboxes, switches, and radio groups.

### Mapping UI Components to Code

| UI Feature | Twig Block / Form Type | File Reference |
| :--- | :--- | :--- |
| **Translatable Field** | `translatable_field` / `TranslatableType` | [src/PrestaShopBundle/Form/Admin/Type/TranslatableType.php:1-40]() |
| **Form Macros & Errors** | `form_widget_with_error` / `form_error_with_popover` | [src/PrestaShopBundle/Resources/views/Admin/macros.html.twig:86-173]() |
| **Form Layout SCSS** | `.form-horizontal`, `.accordion-form` | [admin-dev/themes/new-theme/scss/components/_form.scss:1-276]() |

### Form System Entity Map

```mermaid
classDiagram
    class FormInterface {
        <<Interface>>
        IdentifiableObjectDataHandlerInterface
    }

    class ProductImplementation {
        ProductFormDataProvider
        ProductFormDataHandler
        GetProductForEditingHandler
    }

    class ServiceIds {
        prestashop.core.form.identifiable_object.builder.product_form_builder
        prestashop.core.form.identifiable_object.product_form_handler
    }

    ProductImplementation --|> FormInterface : Implements
    ProductImplementation -- ServiceIds : Registered as
```

Sources:
- [src/PrestaShopBundle/Form/Admin/Type/TranslatableType.php:1-40]()
- [src/PrestaShopBundle/Resources/views/Admin/macros.html.twig:86-173]()
- [admin-dev/themes/new-theme/scss/components/_form.scss:1-276]()

---

## 5. Multi-Store and Configuration Integration

Forms handling preferences and settings integrate with the `Configuration` system via configuration adapters (e.g., `GeneralConfiguration`, `CustomerConfiguration`, `StockConfiguration`) defined in `[src/PrestaShopBundle/Resources/config/services/adapter/data_configuration.yml:1-168]()`. 

These adapters resolve cascading scope hierarchies (**Shop > Shop Group > Global**) when retrieving or persisting configuration keys.

Sources:
- [src/PrestaShopBundle/Resources/config/services/adapter/data_configuration.yml:1-168]()

---

## 6. Data Providers in Practice: Product Editing

`ProductFormDataProvider` handles comprehensive aggregation for product records. It executes queries through the `CommandBusInterface` (acting as a query bus) to assemble categories, pricing rules, supplier options, stock movements, and customization fields into a single associative array [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]().

Unit tests validate these extraction methods against mock domain responses [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php:1-145]().

Sources:
- [src/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProvider.php:41-136]()
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/ProductFormDataProviderTest.php:1-145]()

---

# Page: Admin UI Helpers and JavaScript

# Admin UI Helpers and JavaScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/filemanager/ajax_calls.php](admin-dev/filemanager/ajax_calls.php)
- [admin-dev/filemanager/config/config.php](admin-dev/filemanager/config/config.php)
- [admin-dev/filemanager/dialog.php](admin-dev/filemanager/dialog.php)
- [admin-dev/filemanager/execute.php](admin-dev/filemanager/execute.php)
- [admin-dev/filemanager/force_download.php](admin-dev/filemanager/force_download.php)
- [admin-dev/filemanager/include/php_image_magician.php](admin-dev/filemanager/include/php_image_magician.php)
- [admin-dev/filemanager/include/utils.php](admin-dev/filemanager/include/utils.php)
- [admin-dev/filemanager/plugin.min.js](admin-dev/filemanager/plugin.min.js)
- [admin-dev/filemanager/upload.php](admin-dev/filemanager/upload.php)
- [admin-dev/filemanager/uploader/index.php](admin-dev/filemanager/uploader/index.php)
- [admin-dev/themes/default/template/controllers/countries/helpers/list/list_footer.tpl](admin-dev/themes/default/template/controllers/countries/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/controllers/stores/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/stores/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/stores/helpers/options/options.tpl](admin-dev/themes/default/template/controllers/stores/helpers/options/options.tpl)
- [admin-dev/themes/default/template/controllers/tabs/helpers/index.php](admin-dev/themes/default/template/controllers/tabs/helpers/index.php)
- [admin-dev/themes/default/template/controllers/tabs/helpers/list/index.php](admin-dev/themes/default/template/controllers/tabs/helpers/list/index.php)
- [admin-dev/themes/default/template/controllers/tabs/helpers/list/list_content.tpl](admin-dev/themes/default/template/controllers/tabs/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/controllers/tabs/index.php](admin-dev/themes/default/template/controllers/tabs/index.php)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_content.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_footer.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_header.tpl](admin-dev/themes/default/template/controllers/tax_rules/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/helpers/form/form.tpl](admin-dev/themes/default/template/helpers/form/form.tpl)
- [admin-dev/themes/default/template/helpers/form/form_category.tpl](admin-dev/themes/default/template/helpers/form/form_category.tpl)
- [admin-dev/themes/default/template/helpers/list/list_content.tpl](admin-dev/themes/default/template/helpers/list/list_content.tpl)
- [admin-dev/themes/default/template/helpers/list/list_footer.tpl](admin-dev/themes/default/template/helpers/list/list_footer.tpl)
- [admin-dev/themes/default/template/helpers/list/list_header.tpl](admin-dev/themes/default/template/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/helpers/options/options.tpl](admin-dev/themes/default/template/helpers/options/options.tpl)
- [admin-dev/themes/default/template/helpers/uploader/ajax.tpl](admin-dev/themes/default/template/helpers/uploader/ajax.tpl)
- [admin-dev/themes/default/template/helpers/uploader/simple.tpl](admin-dev/themes/default/template/helpers/uploader/simple.tpl)
- [admin-dev/themes/default/template/helpers/view/view.tpl](admin-dev/themes/default/template/helpers/view/view.tpl)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/app.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/app.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters/filter-component.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters/filter-component.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters/low-filter.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/header/filters/low-filter.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/header/search.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/header/search.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/movements/index.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/movements/index.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/movements/movement-line.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/movements/movement-line.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/index.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/index.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/movement-type.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/movement-type.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/product-line.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/product-line.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/products-actions.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/products-actions.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/products-table.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/products-table.vue)
- [admin-dev/themes/new-theme/js/app/pages/stock/components/overview/spinner.vue](admin-dev/themes/new-theme/js/app/pages/stock/components/overview/spinner.vue)
- [admin-dev/themes/new-theme/js/app/pages/translations/components/app.vue](admin-dev/themes/new-theme/js/app/pages/translations/components/app.vue)
- [admin-dev/themes/new-theme/js/app/pages/translations/components/header/search.vue](admin-dev/themes/new-theme/js/app/pages/translations/components/header/search.vue)
- [admin-dev/themes/new-theme/js/app/pages/translations/components/principal/index.vue](admin-dev/themes/new-theme/js/app/pages/translations/components/principal/index.vue)
- [admin-dev/themes/new-theme/js/app/pages/translations/components/principal/translation-input.vue](admin-dev/themes/new-theme/js/app/pages/translations/components/principal/translation-input.vue)
- [admin-dev/themes/new-theme/js/app/pages/translations/components/sidebar/index.vue](admin-dev/themes/new-theme/js/app/pages/translations/components/sidebar/index.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-alert.vue](admin-dev/themes/new-theme/js/app/widgets/ps-alert.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-button.vue](admin-dev/themes/new-theme/js/app/widgets/ps-button.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-checkbox.vue](admin-dev/themes/new-theme/js/app/widgets/ps-checkbox.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-datepicker.vue](admin-dev/themes/new-theme/js/app/widgets/ps-datepicker.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-loader.vue](admin-dev/themes/new-theme/js/app/widgets/ps-loader.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-media.vue](admin-dev/themes/new-theme/js/app/widgets/ps-media.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-modal.vue](admin-dev/themes/new-theme/js/app/widgets/ps-modal.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-number.vue](admin-dev/themes/new-theme/js/app/widgets/ps-number.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-pagination.vue](admin-dev/themes/new-theme/js/app/widgets/ps-pagination.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-radio.vue](admin-dev/themes/new-theme/js/app/widgets/ps-radio.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-select.vue](admin-dev/themes/new-theme/js/app/widgets/ps-select.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-tags.vue](admin-dev/themes/new-theme/js/app/widgets/ps-tags.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree-item.vue](admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree-item.vue)
- [admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree.vue](admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree.vue)
- [admin-dev/themes/new-theme/js/nav_bar.ts](admin-dev/themes/new-theme/js/nav_bar.ts)
- [admin-dev/themes/new-theme/js/notifications.ts](admin-dev/themes/new-theme/js/notifications.ts)
- [admin-dev/themes/new-theme/template/header.tpl](admin-dev/themes/new-theme/template/header.tpl)
- [classes/Notification.php](classes/Notification.php)
- [classes/Uploader.php](classes/Uploader.php)
- [classes/helper/Helper.php](classes/helper/Helper.php)
- [classes/helper/HelperForm.php](classes/helper/HelperForm.php)
- [classes/helper/HelperImageUploader.php](classes/helper/HelperImageUploader.php)
- [classes/helper/HelperList.php](classes/helper/HelperList.php)
- [classes/helper/HelperOptions.php](classes/helper/HelperOptions.php)
- [classes/helper/HelperUploader.php](classes/helper/HelperUploader.php)
- [classes/helper/HelperView.php](classes/helper/HelperView.php)
- [classes/tax/Tax.php](classes/tax/Tax.php)
- [classes/tax/TaxRule.php](classes/tax/TaxRule.php)
- [classes/tax/TaxRulesGroup.php](classes/tax/TaxRulesGroup.php)
- [config/alias.php](config/alias.php)
- [controllers/admin/AdminStoresController.php](controllers/admin/AdminStoresController.php)
- [controllers/admin/AdminTaxRulesGroupController.php](controllers/admin/AdminTaxRulesGroupController.php)
- [js/admin.js](js/admin.js)
- [js/admin/notifications.js](js/admin/notifications.js)
- [src/Adapter/Notification/CommandHandler/UpdateEmployeeNotificationLastElementHandler.php](src/Adapter/Notification/CommandHandler/UpdateEmployeeNotificationLastElementHandler.php)
- [src/Adapter/Notification/QueryHandler/GetNotificationLastElementsHandler.php](src/Adapter/Notification/QueryHandler/GetNotificationLastElementsHandler.php)
- [src/Core/Domain/Customer/ValueObject/FirstName.php](src/Core/Domain/Customer/ValueObject/FirstName.php)
- [src/Core/Domain/Customer/ValueObject/LastName.php](src/Core/Domain/Customer/ValueObject/LastName.php)
- [src/Core/Domain/Customer/ValueObject/Password.php](src/Core/Domain/Customer/ValueObject/Password.php)
- [src/Core/Domain/Notification/Command/UpdateEmployeeNotificationLastElementCommand.php](src/Core/Domain/Notification/Command/UpdateEmployeeNotificationLastElementCommand.php)
- [src/Core/Domain/Notification/CommandHandler/UpdateEmployeeNotificationLastElementCommandHandlerInterface.php](src/Core/Domain/Notification/CommandHandler/UpdateEmployeeNotificationLastElementCommandHandlerInterface.php)
- [src/Core/Domain/Notification/Exception/NotificationException.php](src/Core/Domain/Notification/Exception/NotificationException.php)
- [src/Core/Domain/Notification/Query/GetNotificationLastElements.php](src/Core/Domain/Notification/Query/GetNotificationLastElements.php)
- [src/Core/Domain/Notification/QueryHandler/GetNotificationLastElementsHandlerInterface.php](src/Core/Domain/Notification/QueryHandler/GetNotificationLastElementsHandlerInterface.php)
- [src/Core/Domain/Notification/QueryResult/NotificationResult.php](src/Core/Domain/Notification/QueryResult/NotificationResult.php)
- [src/Core/Domain/Notification/QueryResult/NotificationsResult.php](src/Core/Domain/Notification/QueryResult/NotificationsResult.php)
- [src/Core/Domain/Notification/QueryResult/NotificationsResults.php](src/Core/Domain/Notification/QueryResult/NotificationsResults.php)
- [src/Core/Domain/Notification/ValueObject/Type.php](src/Core/Domain/Notification/ValueObject/Type.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/notification.yml](src/PrestaShopBundle/Resources/config/services/adapter/notification.yml)
- [src/PrestaShopBundle/Translation/Api/InternationalApi.php](src/PrestaShopBundle/Translation/Api/InternationalApi.php)

</details>



This page documents the user interface helpers, administration components, file manager integration, and JavaScript/Vue utilities used in the PrestaShop admin backend (`AdminController` and legacy/modern themes). For information regarding form handling patterns and CQRS, see [Form System and Data Providers](#6.1). For frontend theming and template structure, see [Theme Management and Frontend Templates](#6.3).

## Overview

The PrestaShop admin interface is constructed using a hybrid architecture:
1. **PHP Helper Classes** (`HelperList`, `HelperForm`, `HelperOptions`) extending `HelperCore` to render standard UI blocks [classes/helper/Helper.php:6-48](), [classes/helper/HelperList.php:11](), [classes/helper/HelperForm.php:6](), [classes/helper/HelperOptions.php:10]().
2. **Smarty Templates** (`.tpl`) located under `admin-dev/themes/default/template/helpers/` for rendering markup [classes/helper/Helper.php:30]().
3. **Legacy JavaScript Utilities** (`js/admin.js`) providing client-side behaviors like slug generation (`str2url`), AJAX messaging, and notifications [js/admin.js:1-161]().
4. **Modern Admin Theme Stack** (`new-theme`) built on Vue.js 3, Bootstrap 4, and Webpack [admin-dev/themes/new-theme/package.json:1-120]().
5. **File Manager Integration** (`admin-dev/filemanager/`) for media and file browsing.

Sources:
[classes/helper/Helper.php:6-48]()
[classes/helper/HelperList.php:11-177]()
[classes/helper/HelperForm.php:1-43]()
[classes/helper/HelperOptions.php:1-22]()
[js/admin.js:1-161]()

## Admin Interface Layout Architecture

```mermaid
flowchart TB
    subgraph "Layout and Template Space"
        layoutTpl["layout.tpl"]
        navBar["nav_bar.tpl"]
        headerInfos["header_infos"]
        contentDiv["main-div"]
    end

    subgraph "Helper Output Space"
        helperList["HelperListCore\n(list.tpl)"]
        helperForm["HelperFormCore\n(form.tpl)"]
        helperOptions["HelperOptionsCore\n(options.tpl)"]
    end

    layoutTpl --> headerInfos
    layoutTpl --> navBar
    layoutTpl --> contentDiv
    contentDiv --> helperList
    contentDiv --> helperForm
    contentDiv --> helperOptions
```

The administrative interface layout resolves templates dynamically via `HelperCore::createTemplate()` which handles overrides from module directories or custom admin themes [classes/helper/Helper.php:65-88]().

Sources:
[classes/helper/Helper.php:65-88]()
[admin-dev/themes/new-theme/template/layout.tpl:1-168]()

## Helper Classes Architecture

PrestaShop provides a robust set of helper classes to maintain consistent UI rendering across legacy and modern admin controllers.

```mermaid
classDiagram
    class HelperCore {
        +string currentIndex
        +string table
        +string identifier
        +string token
        +Context context
        +createTemplate(string tpl_name) Smarty_Internal_Template
        +generate() string
        +renderCategoryTree(...) string
    }

    class HelperListCore {
        +array fields_list
        +array actions
        +array bulk_actions
        +generateList(array list, array fields_display) string
    }

    class HelperFormCore {
        +array fields_form
        +array fields_value
        +generateForm(array fields_form) string
    }

    class HelperOptionsCore {
        +generateOptions(array option_list) string
    }

    HelperCore <|-- HelperListCore : extends
    HelperCore <|-- HelperFormCore : extends
    HelperCore <|-- HelperOptionsCore : extends
```

Sources:
[classes/helper/Helper.php:6-48]()
[classes/helper/HelperList.php:11-177]()
[classes/helper/HelperForm.php:6-43]()
[classes/helper/HelperOptions.php:10-22]()

### HelperList

`HelperListCore` generates data tables complete with filtering, sorting, pagination, row actions, and bulk actions [classes/helper/HelperList.php:11-187]().

- **Configuration**: Columns are configured using the `$fields_list` property, specifying alignments, titles, filters, callbacks, and types (`bool`, `price`, `date`, `editable`) [classes/helper/HelperList.php:70-80](), [admin-dev/themes/default/template/helpers/list/list_content.tpl:21-120]().
- **Actions**: Row actions (such as `edit`, `delete`) and bulk actions are managed through controller definitions [controllers/admin/AdminStoresController.php:46-52](), [controllers/admin/AdminStoresController.php:98-99]().
- **Link Builder**: It leverages `EntityLinkBuilderFactory` to support migrated Symfony routes alongside legacy helper links [classes/helper/HelperList.php:118-174]().

Sources:
[classes/helper/HelperList.php:11-187]()
[admin-dev/themes/default/template/helpers/list/list_header.tpl:1-162]()
[admin-dev/themes/default/template/helpers/list/list_content.tpl:1-138]()

### HelperForm

`HelperFormCore` renders configuration and entity modification forms using a structured array definitions (`$fields_form`) [classes/helper/HelperForm.php:6-43]().

- **Multilingual Fields**: Inputs marked with `'lang' => true` generate translatable field blocks across active languages [admin-dev/themes/default/template/helpers/form/form.tpl:82-95]().
- **Specialized Input Types**: Supports advanced input types such as `tags` (using Tagify plugin), `categories` (rendering `HelperTreeCategories`), `file` (via `HelperUploader`), and `switch` toggles [classes/helper/HelperForm.php:89-152](), [admin-dev/themes/default/template/helpers/form/form.tpl:96-125]().

Sources:
[classes/helper/HelperForm.php:6-161]()
[admin-dev/themes/default/template/helpers/form/form.tpl:1-150]()

### HelperOptions

`HelperOptionsCore` constructs preference and configuration screens where values are stored directly in the `configuration` database table [classes/helper/HelperOptions.php:8-22]().

- **Category Grouping**: Organizes options into categorical fieldsets with descriptions, icons, and multi-store override switches [admin-dev/themes/default/template/helpers/options/options.tpl:19-68]().
- **Context Awareness**: Automatically checks multishop context visibility and disabled flags for individual configuration options [classes/helper/HelperOptions.php:70-82]().

Sources:
[classes/helper/HelperOptions.php:8-146]()
[admin-dev/themes/default/template/helpers/options/options.tpl:1-136]()

## File Manager Integration

PrestaShop integrates a file and media manager (`admin-dev/filemanager/`) for browsing, uploading, and selecting images or documents within the back office.

```mermaid
flowchart LR
    subgraph "File Manager Space"
        dialogPhp["admin-dev/filemanager/dialog.php"]
        configPhp["admin-dev/filemanager/config/config.php"]
        uploadPhp["admin-dev/filemanager/upload.php"]
        executePhp["admin-dev/filemanager/execute.php"]
    end

    dialogPhp --> configPhp
    dialogPhp --> uploadPhp
    dialogPhp --> executePhp
```

- **Configuration**: Settings and security restrictions (allowed extensions, max upload sizes) are managed in `admin-dev/filemanager/config/config.php`.
- **Dialog & Operations**: `admin-dev/filemanager/dialog.php` provides the file browsing modal interface, while `upload.php` and `execute.php` handle file operations and server-side processing.

Sources:
[admin-dev/filemanager/dialog.php]()
[admin-dev/filemanager/config/config.php]()
[admin-dev/filemanager/upload.php]()
[admin-dev/filemanager/execute.php]()

## Admin JavaScript and Modern Vue Utilities

### Core Admin Scripts (`js/admin.js`)

Legacy scripts provide foundational helpers used across admin controllers:
- `str2url(str, encoding, ucfirst)`: Generates SEO-friendly slugs by stripping accents and special characters [js/admin.js:11-116]().
- `copy2friendlyURL()`: Automatically binds name fields to friendly URL inputs on product and category views [js/admin.js:118-134]().
- AJAX messaging bindings handle success/error growl notifications (`showSuccessMessage`, `showErrorMessage`) [admin-dev/themes/default/template/helpers/list/list_header.tpl:17-33]().

Sources:
[js/admin.js:1-160]()
[admin-dev/themes/default/template/helpers/list/list_header.tpl:6-39]()

### Modern Theme Stack (`new-theme`)

The modern admin interface (`new-theme`) incorporates Webpack bundles containing Vue.js 3 components and widget libraries [admin-dev/themes/new-theme/package.json:1-120]().

```mermaid
flowchart TB
    subgraph "Vue Application Space"
        stockApp["stock/components/app.vue"]
        translationApp["translations/components/app.vue"]
        psNumber["widgets/ps-number.vue"]
        psTags["widgets/ps-tags.vue"]
        psTree["widgets/ps-tree/ps-tree.vue"]
    end

    stockApp --> psNumber
    translationApp --> psTags
    stockApp --> psTree
```

- **Widgets**: Reusable Vue widgets like `ps-number.vue`, `ps-tags.vue`, and `ps-tree.vue` power complex inputs in modern admin screens [admin-dev/themes/new-theme/js/app/widgets/ps-number.vue](), [admin-dev/themes/new-theme/js/app/widgets/ps-tags.vue](), [admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree.vue]().
- **Pages**: Specialized apps for Stock management and Translations are modularized into dedicated components [admin-dev/themes/new-theme/js/app/pages/stock/components/app.vue](), [admin-dev/themes/new-theme/js/app/pages/translations/components/app.vue]().

Sources:
[admin-dev/themes/new-theme/package.json:1-120]()
[admin-dev/themes/new-theme/js/app/widgets/ps-number.vue]()
[admin-dev/themes/new-theme/js/app/widgets/ps-tags.vue]()
[admin-dev/themes/new-theme/js/app/widgets/ps-tree/ps-tree.vue]()
[admin-dev/themes/new-theme/js/app/pages/stock/components/app.vue]()

## Interaction Patterns

### Drag-and-Drop (DnD) Sorting
When `is_order_position` is enabled in `HelperList`, `jquery.tablednd.js` and `admin/dnd.js` are loaded to allow sorting table rows interactively via drag handles [admin-dev/themes/default/template/helpers/list/list_header.tpl:41-48]().

### AJAX Status Toggles
Elements carrying the `.ajax_table_link` class send asynchronous POST requests on click. Depending on the JSON response (`success == 1` or `status === true`), the UI toggles CSS classes (`action-enabled` / `action-disabled`) and updates icon visibility instantly without a page reload [admin-dev/themes/default/template/helpers/list/list_header.tpl:6-36]().

Sources:
[admin-dev/themes/default/template/helpers/list/list_header.tpl:6-48]()

---

# Page: Theme Management and Frontend Templates

# Theme Management and Frontend Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [admin-dev/themes/default/.eslintignore](admin-dev/themes/default/.eslintignore)
- [admin-dev/themes/default/.eslintrc.js](admin-dev/themes/default/.eslintrc.js)
- [admin-dev/themes/default/js/bundle/components/navbar-transition-handler.js](admin-dev/themes/default/js/bundle/components/navbar-transition-handler.js)
- [admin-dev/themes/default/js/theme.js](admin-dev/themes/default/js/theme.js)
- [admin-dev/themes/default/package-lock.json](admin-dev/themes/default/package-lock.json)
- [admin-dev/themes/default/package.json](admin-dev/themes/default/package.json)
- [admin-dev/themes/default/scss/font.scss](admin-dev/themes/default/scss/font.scss)
- [admin-dev/themes/default/webpack.config.js](admin-dev/themes/default/webpack.config.js)
- [admin-dev/themes/new-theme/.eslintrc.js](admin-dev/themes/new-theme/.eslintrc.js)
- [admin-dev/themes/new-theme/.webpack/common.js](admin-dev/themes/new-theme/.webpack/common.js)
- [admin-dev/themes/new-theme/.webpack/dev.js](admin-dev/themes/new-theme/.webpack/dev.js)
- [admin-dev/themes/new-theme/.webpack/prod.js](admin-dev/themes/new-theme/.webpack/prod.js)
- [admin-dev/themes/new-theme/package-lock.json](admin-dev/themes/new-theme/package-lock.json)
- [admin-dev/themes/new-theme/package.json](admin-dev/themes/new-theme/package.json)
- [admin-dev/themes/new-theme/postcss.config.js](admin-dev/themes/new-theme/postcss.config.js)
- [admin-dev/themes/new-theme/scss/pages/_themes_logo.scss](admin-dev/themes/new-theme/scss/pages/_themes_logo.scss)
- [admin-dev/themes/new-theme/scss/pages/partials/_theme_logo_configuration.scss](admin-dev/themes/new-theme/scss/pages/partials/_theme_logo_configuration.scss)
- [admin-dev/themes/new-theme/scss/pages/partials/_theme_logo_theme_card.scss](admin-dev/themes/new-theme/scss/pages/partials/_theme_logo_theme_card.scss)
- [admin-dev/themes/new-theme/webpack.config.js](admin-dev/themes/new-theme/webpack.config.js)
- [cache/deprecated.txt](cache/deprecated.txt)
- [src/Adapter/CMS/Page/CommandHandler/BulkDeleteCmsPageHandler.php](src/Adapter/CMS/Page/CommandHandler/BulkDeleteCmsPageHandler.php)
- [src/Adapter/CMS/Page/CommandHandler/DeleteCmsPageHandler.php](src/Adapter/CMS/Page/CommandHandler/DeleteCmsPageHandler.php)
- [src/Adapter/CMS/PageCategory/CommandHandler/BulkDeleteCmsPageCategoryHandler.php](src/Adapter/CMS/PageCategory/CommandHandler/BulkDeleteCmsPageCategoryHandler.php)
- [src/Adapter/CMS/PageCategory/CommandHandler/BulkDisableCmsPageCategoryHandler.php](src/Adapter/CMS/PageCategory/CommandHandler/BulkDisableCmsPageCategoryHandler.php)
- [src/Adapter/CMS/PageCategory/CommandHandler/BulkEnableCmsPageCategoryHandler.php](src/Adapter/CMS/PageCategory/CommandHandler/BulkEnableCmsPageCategoryHandler.php)
- [src/Adapter/CMS/PageCategory/CommandHandler/DeleteCmsPageCategoryHandler.php](src/Adapter/CMS/PageCategory/CommandHandler/DeleteCmsPageCategoryHandler.php)
- [src/Adapter/CMS/PageCategory/CommandHandler/ToggleCmsPageCategoryStatusHandler.php](src/Adapter/CMS/PageCategory/CommandHandler/ToggleCmsPageCategoryStatusHandler.php)
- [src/Adapter/Hook/HookInformationProvider.php](src/Adapter/Hook/HookInformationProvider.php)
- [src/Adapter/LegacyContext.php](src/Adapter/LegacyContext.php)
- [src/Adapter/Shop/CommandHandler/UploadLogosHandler.php](src/Adapter/Shop/CommandHandler/UploadLogosHandler.php)
- [src/Adapter/Shop/QueryHandler/GetLogosPathsHandler.php](src/Adapter/Shop/QueryHandler/GetLogosPathsHandler.php)
- [src/Adapter/Theme/ThemeMultiStoreSettingsFormDataProvider.php](src/Adapter/Theme/ThemeMultiStoreSettingsFormDataProvider.php)
- [src/Core/Addon/Theme/Theme.php](src/Core/Addon/Theme/Theme.php)
- [src/Core/Addon/Theme/ThemeCollection.php](src/Core/Addon/Theme/ThemeCollection.php)
- [src/Core/Addon/Theme/ThemeManager.php](src/Core/Addon/Theme/ThemeManager.php)
- [src/Core/Addon/Theme/ThemeManagerBuilder.php](src/Core/Addon/Theme/ThemeManagerBuilder.php)
- [src/Core/Addon/Theme/ThemeRepository.php](src/Core/Addon/Theme/ThemeRepository.php)
- [src/Core/Addon/Theme/ThemeValidator.php](src/Core/Addon/Theme/ThemeValidator.php)
- [src/Core/Domain/CmsPage/Command/DeleteCmsPageCommand.php](src/Core/Domain/CmsPage/Command/DeleteCmsPageCommand.php)
- [src/Core/Domain/CmsPage/CommandHandler/DeleteCmsPageHandlerInterface.php](src/Core/Domain/CmsPage/CommandHandler/DeleteCmsPageHandlerInterface.php)
- [src/Core/Domain/CmsPage/Exception/CannotDeleteCmsPageException.php](src/Core/Domain/CmsPage/Exception/CannotDeleteCmsPageException.php)
- [src/Core/Domain/CmsPageCategory/CommandHandler/BulkDeleteCmsPageCategoryHandlerInterface.php](src/Core/Domain/CmsPageCategory/CommandHandler/BulkDeleteCmsPageCategoryHandlerInterface.php)
- [src/Core/Domain/CmsPageCategory/CommandHandler/BulkDisableCmsPageCategoryHandlerInterface.php](src/Core/Domain/CmsPageCategory/CommandHandler/BulkDisableCmsPageCategoryHandlerInterface.php)
- [src/Core/Domain/CmsPageCategory/CommandHandler/BulkEnableCmsPageCategoryHandlerInterface.php](src/Core/Domain/CmsPageCategory/CommandHandler/BulkEnableCmsPageCategoryHandlerInterface.php)
- [src/Core/Domain/CmsPageCategory/CommandHandler/DeleteCmsPageCategoryHandlerInterface.php](src/Core/Domain/CmsPageCategory/CommandHandler/DeleteCmsPageCategoryHandlerInterface.php)
- [src/Core/Domain/CmsPageCategory/CommandHandler/ToggleCmsPageCategoryStatusHandlerInterface.php](src/Core/Domain/CmsPageCategory/CommandHandler/ToggleCmsPageCategoryStatusHandlerInterface.php)
- [src/Core/Domain/CmsPageCategory/Exception/CannotDeleteCmsPageCategoryException.php](src/Core/Domain/CmsPageCategory/Exception/CannotDeleteCmsPageCategoryException.php)
- [src/Core/Domain/CmsPageCategory/Exception/CannotDisableCmsPageCategoryException.php](src/Core/Domain/CmsPageCategory/Exception/CannotDisableCmsPageCategoryException.php)
- [src/Core/Domain/CmsPageCategory/Exception/CannotEnableCmsPageCategoryException.php](src/Core/Domain/CmsPageCategory/Exception/CannotEnableCmsPageCategoryException.php)
- [src/Core/Domain/CmsPageCategory/Exception/CannotToggleCmsPageCategoryStatusException.php](src/Core/Domain/CmsPageCategory/Exception/CannotToggleCmsPageCategoryStatusException.php)
- [src/Core/Domain/CmsPageCategory/Exception/CmsPageCategoryException.php](src/Core/Domain/CmsPageCategory/Exception/CmsPageCategoryException.php)
- [src/Core/Domain/CmsPageCategory/Exception/CmsPageCategoryNotFoundException.php](src/Core/Domain/CmsPageCategory/Exception/CmsPageCategoryNotFoundException.php)
- [src/Core/Domain/Shop/Command/UploadLogosCommand.php](src/Core/Domain/Shop/Command/UploadLogosCommand.php)
- [src/Core/Domain/Shop/CommandHandler/UploadLogosHandlerInterface.php](src/Core/Domain/Shop/CommandHandler/UploadLogosHandlerInterface.php)
- [src/Core/Domain/Shop/DTO/ShopLogoSettings.php](src/Core/Domain/Shop/DTO/ShopLogoSettings.php)
- [src/Core/Domain/Shop/Exception/NotSupportedFaviconExtensionException.php](src/Core/Domain/Shop/Exception/NotSupportedFaviconExtensionException.php)
- [src/Core/Domain/Shop/Exception/NotSupportedMailAndInvoiceImageExtensionException.php](src/Core/Domain/Shop/Exception/NotSupportedMailAndInvoiceImageExtensionException.php)
- [src/Core/Domain/Shop/Exception/ShopException.php](src/Core/Domain/Shop/Exception/ShopException.php)
- [src/Core/Domain/Shop/Query/GetLogosPaths.php](src/Core/Domain/Shop/Query/GetLogosPaths.php)
- [src/Core/Domain/Shop/QueryHandler/GetLogosPathsHandlerInterface.php](src/Core/Domain/Shop/QueryHandler/GetLogosPathsHandlerInterface.php)
- [src/Core/Domain/Shop/QueryResult/LogosPaths.php](src/Core/Domain/Shop/QueryResult/LogosPaths.php)
- [src/Core/Domain/Theme/CommandHandler/AdaptThemeToRTLLanguagesHandlerInterface.php](src/Core/Domain/Theme/CommandHandler/AdaptThemeToRTLLanguagesHandlerInterface.php)
- [src/Core/Domain/Theme/CommandHandler/DeleteThemeHandlerInterface.php](src/Core/Domain/Theme/CommandHandler/DeleteThemeHandlerInterface.php)
- [src/Core/Domain/Theme/Exception/CannotAdaptThemeToRTLLanguagesException.php](src/Core/Domain/Theme/Exception/CannotAdaptThemeToRTLLanguagesException.php)
- [src/Core/Domain/Theme/Exception/CannotDeleteThemeException.php](src/Core/Domain/Theme/Exception/CannotDeleteThemeException.php)
- [src/Core/Domain/Theme/Exception/CannotEnableThemeException.php](src/Core/Domain/Theme/Exception/CannotEnableThemeException.php)
- [src/Core/Domain/Theme/Exception/InvalidThemeNameException.php](src/Core/Domain/Theme/Exception/InvalidThemeNameException.php)
- [src/Core/Domain/Theme/Exception/ThemeConstraintException.php](src/Core/Domain/Theme/Exception/ThemeConstraintException.php)
- [src/Core/Form/ChoiceProvider/ThemeByNameChoiceProvider.php](src/Core/Form/ChoiceProvider/ThemeByNameChoiceProvider.php)
- [src/Core/Form/MultiStoreSettingsFormDataProviderInterface.php](src/Core/Form/MultiStoreSettingsFormDataProviderInterface.php)
- [src/Core/Grid/Definition/Factory/CmsPageCategoryDefinitionFactory.php](src/Core/Grid/Definition/Factory/CmsPageCategoryDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/CmsPageDefinitionFactory.php](src/Core/Grid/Definition/Factory/CmsPageDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/Monitoring/EmptyCategoryGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/Monitoring/EmptyCategoryGridDefinitionFactory.php)
- [src/Core/Grid/Filter/CmsPageFilterFormFactory.php](src/Core/Grid/Filter/CmsPageFilterFormFactory.php)
- [src/Core/Grid/Query/CmsPageCategoryQueryBuilder.php](src/Core/Grid/Query/CmsPageCategoryQueryBuilder.php)
- [src/Core/Grid/Query/CmsPageQueryBuilder.php](src/Core/Grid/Query/CmsPageQueryBuilder.php)
- [src/Core/Grid/Query/Filter/DoctrineFilterApplicatorInterface.php](src/Core/Grid/Query/Filter/DoctrineFilterApplicatorInterface.php)
- [src/Core/Grid/Query/Monitoring/EmptyCategoryQueryBuilder.php](src/Core/Grid/Query/Monitoring/EmptyCategoryQueryBuilder.php)
- [src/Core/Grid/Query/WebserviceKeyQueryBuilder.php](src/Core/Grid/Query/WebserviceKeyQueryBuilder.php)
- [src/Core/Module/HookConfigurator.php](src/Core/Module/HookConfigurator.php)
- [src/Core/Module/HookRepository.php](src/Core/Module/HookRepository.php)
- [src/Core/Util/Url/BackUrlProvider.php](src/Core/Util/Url/BackUrlProvider.php)
- [src/Core/Util/Url/UrlFileChecker.php](src/Core/Util/Url/UrlFileChecker.php)
- [src/Core/Util/Url/UrlFileCheckerInterface.php](src/Core/Util/Url/UrlFileCheckerInterface.php)
- [src/PrestaShopBundle/Cache/CacheWarmer.php](src/PrestaShopBundle/Cache/CacheWarmer.php)
- [src/PrestaShopBundle/Cache/LocalizationWarmer.php](src/PrestaShopBundle/Cache/LocalizationWarmer.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Design/CmsPageController.php](src/PrestaShopBundle/Controller/Admin/Improve/Design/CmsPageController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php](src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/MonitoringController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/MonitoringController.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/ModuleControllerRegisterPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/ModuleControllerRegisterPass.php)
- [src/PrestaShopBundle/Entity/Translation.php](src/PrestaShopBundle/Entity/Translation.php)
- [src/PrestaShopBundle/EventListener/FilterCmsPageCategorySearchCriteriaListener.php](src/PrestaShopBundle/EventListener/FilterCmsPageCategorySearchCriteriaListener.php)
- [src/PrestaShopBundle/Exception/ServiceContainerException.php](src/PrestaShopBundle/Exception/ServiceContainerException.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Design/Theme/ShopLogosFormDataProvider.php](src/PrestaShopBundle/Form/Admin/Improve/Design/Theme/ShopLogosFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Design/Theme/ShopLogosType.php](src/PrestaShopBundle/Form/Admin/Improve/Design/Theme/ShopLogosType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/EventListener/ProductTypeListener.php](src/PrestaShopBundle/Form/Admin/Sell/Product/EventListener/ProductTypeListener.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Product/ExtraModulesType.php](src/PrestaShopBundle/Form/Admin/Sell/Product/ExtraModulesType.php)
- [src/PrestaShopBundle/Form/Validator/Constraints/TinyMceMaxLength.php](src/PrestaShopBundle/Form/Validator/Constraints/TinyMceMaxLength.php)
- [src/PrestaShopBundle/Form/Validator/Constraints/TinyMceMaxLengthValidator.php](src/PrestaShopBundle/Form/Validator/Constraints/TinyMceMaxLengthValidator.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/_design.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/_design.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/cms_pages.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/cms_pages.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/image_settings.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/image_settings.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/theme.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/theme.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/monitoring.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/monitoring.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/shop.yml](src/PrestaShopBundle/Resources/config/services/adapter/shop.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/theme.yml](src/PrestaShopBundle/Resources/config/services/adapter/theme.yml)
- [src/PrestaShopBundle/Resources/config/services/alias.yml](src/PrestaShopBundle/Resources/config/services/alias.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/event_listener.yml](src/PrestaShopBundle/Resources/config/services/bundle/event_listener.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form.yml](src/PrestaShopBundle/Resources/config/services/bundle/form.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_data_transformer.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_data_transformer.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_factory.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/form/form_validator.yml](src/PrestaShopBundle/Resources/config/services/bundle/form/form_validator.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/twig.yml](src/PrestaShopBundle/Resources/config/services/bundle/twig.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/utils.yml](src/PrestaShopBundle/Resources/config/services/bundle/utils.yml)
- [src/PrestaShopBundle/Resources/config/services/core/addon.yml](src/PrestaShopBundle/Resources/config/services/core/addon.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/doctrine_query_builder.yml](src/PrestaShopBundle/Resources/config/services/core/grid/doctrine_query_builder.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_data_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_data_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_definition_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_definition_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_filter_form_factory.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_filter_form_factory.yml)
- [src/PrestaShopBundle/Resources/config/services/core/util.yml](src/PrestaShopBundle/Resources/config/services/core/util.yml)
- [src/PrestaShopBundle/Resources/config/services/legacy.yml](src/PrestaShopBundle/Resources/config/services/legacy.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Cms/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Cms/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/logo_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/logo_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/theme_card.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/theme_card.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/theme_card_container.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/Partials/theme_card_container.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/logo_configuration.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/logo_configuration.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/multishop_switch.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/multishop_switch.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/rtl_configuration.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/rtl_configuration.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/use_theme_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/Blocks/use_theme_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/Theme/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Monitoring/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Monitoring/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/extra_modules.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/FormTheme/extra_modules.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/WebProfiler/config.html.twig](src/PrestaShopBundle/Resources/views/Admin/WebProfiler/config.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/layout.html.twig](src/PrestaShopBundle/Resources/views/Admin/layout.html.twig)
- [src/PrestaShopBundle/Routing/YamlModuleLoader.php](src/PrestaShopBundle/Routing/YamlModuleLoader.php)
- [src/PrestaShopBundle/Service/Form/MultistoreConfigurationDropdownRenderer.php](src/PrestaShopBundle/Service/Form/MultistoreConfigurationDropdownRenderer.php)
- [src/PrestaShopBundle/Translation/Constraints/PassVsprintf.php](src/PrestaShopBundle/Translation/Constraints/PassVsprintf.php)
- [src/PrestaShopBundle/Translation/Constraints/PassVsprintfValidator.php](src/PrestaShopBundle/Translation/Constraints/PassVsprintfValidator.php)
- [src/PrestaShopBundle/Twig/Extension/LocalizationExtension.php](src/PrestaShopBundle/Twig/Extension/LocalizationExtension.php)
- [src/PrestaShopBundle/Twig/Extension/PathWithBackUrlExtension.php](src/PrestaShopBundle/Twig/Extension/PathWithBackUrlExtension.php)
- [src/PrestaShopBundle/Twig/LayoutExtension.php](src/PrestaShopBundle/Twig/LayoutExtension.php)
- [src/PrestaShopBundle/Utils/SafeUnserializeTrait.php](src/PrestaShopBundle/Utils/SafeUnserializeTrait.php)
- [tests/Integration/Core/Module/HookRepositoryTest.php](tests/Integration/Core/Module/HookRepositoryTest.php)
- [tests/Integration/PrestaShopBundle/Form/TestProductFormType.php](tests/Integration/PrestaShopBundle/Form/TestProductFormType.php)
- [tests/Resources/SampleFilters.php](tests/Resources/SampleFilters.php)
- [tests/Unit/Core/Addon/Theme/ThemeTest.php](tests/Unit/Core/Addon/Theme/ThemeTest.php)
- [tests/Unit/Core/Addon/Theme/ThemeValidatorTest.php](tests/Unit/Core/Addon/Theme/ThemeValidatorTest.php)
- [tests/Unit/Core/Domain/Shop/DTO/ShopLogoSettingsTest.php](tests/Unit/Core/Domain/Shop/DTO/ShopLogoSettingsTest.php)
- [tests/Unit/Core/Module/HookConfiguratorTest.php](tests/Unit/Core/Module/HookConfiguratorTest.php)
- [tests/Unit/Core/Search/FiltersTest.php](tests/Unit/Core/Search/FiltersTest.php)
- [tests/Unit/Core/Util/Url/BackUrlProviderTest.php](tests/Unit/Core/Util/Url/BackUrlProviderTest.php)
- [tests/Unit/PrestaShopBundle/Form/Validator/TinyMceMaxLengthValidatorTest.php](tests/Unit/PrestaShopBundle/Form/Validator/TinyMceMaxLengthValidatorTest.php)
- [tests/Unit/PrestaShopBundle/PassVsprintfContraintTest.php](tests/Unit/PrestaShopBundle/PassVsprintfContraintTest.php)
- [tests/Unit/PrestaShopBundle/Twig/Extension/PathWithBackUrlExtensionTest.php](tests/Unit/PrestaShopBundle/Twig/Extension/PathWithBackUrlExtensionTest.php)
- [themes/package-lock.json](themes/package-lock.json)
- [themes/package.json](themes/package.json)

</details>



The Theme Management system in PrestaShop handles the shop's visual appearance and layout. It provides a robust framework for installing, enabling, and configuring themes that control the front office presentation, including Smarty templates, CSS/JS assets, asset build pipelines using Webpack, and mail/logo configurations.

Sources: [src/Core/Addon/Theme/ThemeManager.php:38-40](), [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php:55-57]()

## Core Architecture

The Theme System consists of several key components that manage the lifecycle of a theme from validation to activation, binding backend controllers to storage and file systems.

```mermaid
graph TD
    subgraph "Theme System Core Components"
        Theme["PrestaShop\PrestaShop\Core\Addon\Theme\Theme"]
        ThemeManager["PrestaShop\PrestaShop\Core\Addon\Theme\ThemeManager"]
        ThemeRepository["PrestaShop\PrestaShop\Core\Addon\Theme\ThemeRepository"]
        ThemeValidator["PrestaShop\PrestaShop\Core\Addon\Theme\ThemeValidator"]
        ThemeExporter["PrestaShop\PrestaShop\Core\Addon\Theme\ThemeExporter"]
    end
    
    subgraph "Integration Points"
        HookConfigurator["PrestaShop\PrestaShop\Core\Module\HookConfigurator"]
        Shop["Shop"]
        ImageTypeRepo["PrestaShop\PrestaShop\Core\Image\ImageTypeRepository"]
        Filesystem["Symfony\Component\Filesystem\Filesystem"]
    end
    
    ThemeManager --> ThemeRepository
    ThemeManager --> ThemeValidator
    ThemeManager --> HookConfigurator
    ThemeManager --> ImageTypeRepo
    ThemeManager --> Filesystem
    
    ThemeRepository --> Theme
    ThemeValidator --> Theme
    ThemeExporter --> Theme
```

Sources: [src/Core/Addon/Theme/ThemeManager.php:48-65](), [src/Core/Addon/Theme/Theme.php:15-16]()

### Key Classes and Roles

*   **`Theme`**: A value object representing a theme's metadata and configuration loaded from `theme.yml`. It handles parent/child inheritance logic [src/Core/Addon/Theme/Theme.php:52-67]().
*   **`ThemeManager`**: The primary service implementing `AddonManagerInterface` for high-level operations like `install()`, `uninstall()`, and `enable()`. It orchestrates module enabling, hook registration, and image type generation during theme switches [src/Core/Addon/Theme/ThemeManager.php:38-170]().
*   **`ThemeRepository`**: Responsible for finding themes on the disk and instantiating `Theme` objects [src/Core/Addon/Theme/ThemeManager.php:57-57]().
*   **`ThemeValidator`**: Ensures a theme meets mandatory requirements (required files and configuration keys) before it can be installed or enabled [src/Core/Addon/Theme/ThemeManager.php:51-51](), [src/Core/Addon/Theme/ThemeManager.php:158-160]().

Sources: [src/Core/Addon/Theme/ThemeManager.php:38-65](), [src/Core/Addon/Theme/Theme.php:15-67]()

## Theme Configuration and Inheritance

Themes are defined by a `config/theme.yml` file. This file specifies supported layouts, image dimensions, and module dependencies.

### Parent/Child Inheritance
PrestaShop supports theme inheritance. If a theme defines a `parent` in its attributes, the `Theme` constructor merges the parent's `theme.yml` with the child's, allowing the child to override specific templates or configurations while falling back to the parent for others.

```php
// src/Core/Addon/Theme/Theme.php:57-67
if (isset($attributes['parent'])) {
    // ... logic to find parent directory ...
    $yamlParser = new YamlParser($configurationCacheDirectory);
    $parentAttributes = $yamlParser->parse($themesDirectory . '/' . $attributes['parent'] . '/config/theme.yml');
    // ...
    $attributes = array_merge($parentAttributes, $attributes);
}
```

Sources: [src/Core/Addon/Theme/Theme.php:52-76]()

### Layout Management
Themes define available layouts (e.g., full width, three columns). The system resolves which layout to use based on the current page.

| Method | Purpose | Source Reference |
|--------|---------|------------------|
| `getLayoutNameForPage($page)` | Returns the layout identifier for a specific page (e.g., 'category') | [src/Core/Addon/Theme/Theme.php:214-223]() |
| `getDefaultLayout()` | Returns the fallback layout defined in `theme_settings.default_layout` | [src/Core/Addon/Theme/Theme.php:186-195]() |

Sources: [src/Core/Addon/Theme/Theme.php:186-223]()

## Theme Activation Workflow

When a user switches themes in the Back Office via `ThemeController`, the `ThemeManager::enable()` method executes a complex pipeline to synchronize the database with the theme's requirements.

```mermaid
sequenceDiagram
    participant TM as "PrestaShop\PrestaShop\Core\Addon\Theme\ThemeManager"
    participant HC as "PrestaShop\PrestaShop\Core\Module\HookConfigurator"
    participant TR as "PrestaShop\PrestaShop\Core\Addon\Theme\ThemeRepository"
    participant IT as "PrestaShop\PrestaShop\Core\Image\ImageTypeRepository"
    participant S as "Shop"

    TM->>TR: getInstanceByName(name)
    TM->>TM: disable(shop->theme_name)
    TM->>HC: doCreateCustomHooks(theme.custom_hooks)
    TM->>TM: doApplyConfiguration(theme.configuration)
    TM->>TM: doDisableModules(theme.modules.to_disable)
    TM->>TM: doEnableModules(theme.getModulesToEnable())
    TM->>IT: doApplyImageTypes(theme.image_types)
    TM->>HC: doHookModules(theme.hooks.modules_to_hook)
    TM->>S: update(theme_name)
```

Sources: [src/Core/Addon/Theme/ThemeManager.php:146-172]()

## CSS/JS Asset Builds and Webpack Tooling

PrestaShop utilizes Webpack for building and bundling frontend and admin assets (such as in `admin-dev/themes/new-theme/`). The build scripts manage caching, loaders for Sass/TypeScript, and asset optimization.

### Build Scripts and Configuration
The admin theme configuration defines build scripts and rules in `package.json` and uses modular Webpack configuration files [admin-dev/themes/new-theme/package.json:6-16](), [admin-dev/themes/new-theme/webpack.config.js:12-15]():

```json
{
  "scripts": {
    "test": "NODE_ENV=test ./node_modules/.bin/mocha --require ts-node/register --require tsconfig-paths/register --reporter spec \"tests/**/*.spec.js\"",
    "build": "webpack --progress --mode=production",
    "dev": "webpack --progress --watch --mode=development",
    "serve": "webpack serve --mode=development",
    "lint": "eslint -c .eslintrc.js --ext .js,.vue,.ts .",
    "scss-lint": "stylelint \"**/*.scss\" --formatter verbose"
  }
}
```

Sources: [admin-dev/themes/new-theme/package.json:6-16](), [admin-dev/themes/new-theme/webpack.config.js:12-15]()

### Webpack 5 Caching and Externals
The common Webpack configuration establishes persistent filesystem caching and external dependencies (such as jQuery mapping) to speed up builds:

```javascript
// admin-dev/themes/new-theme/.webpack/common.js:38-67
module.exports = {
  cache: {
    type: 'filesystem',
    maxAge: 7 * 24 * 60 * 60 * 1000,
    buildDependencies: {
      config: [
        path.resolve(__dirname, '../webpack.config.js'),
        path.resolve(__dirname, '../tsconfig.json'),
      ],
    },
  },
  externals: {
    jquery: 'jQuery',
  },
  // ... entries and loaders configuration ...
};
```

Sources: [admin-dev/themes/new-theme/.webpack/common.js:38-67]()

## Admin Interface for Themes

The `ThemeController` manages the "Improve > Design > Theme & Logo" section of the Back Office [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php:55-57]().

### Logo Management
Logos (Header, Mail, Invoice, Favicon) are processed via `ShopLogosType` and saved using `UploadLogosHandler` [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php:104-135](), [src/Adapter/Shop/CommandHandler/UploadLogosHandler.php]().

### RTL Support
The system checks if RTL (Right-to-Left) languages are installed via `InstalledLanguageChecker` and provides an interface to adapt theme styles accordingly [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php:67-95]().

Sources: [src/PrestaShopBundle/Controller/Admin/Improve/Design/ThemeController.php:57-135]()

---

# Page: Grid System

# Grid System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/components/filter/filter-link-group.ts](admin-dev/themes/new-theme/js/components/filter/filter-link-group.ts)
- [admin-dev/themes/new-theme/js/pages/discount/index.ts](admin-dev/themes/new-theme/js/pages/discount/index.ts)
- [admin-dev/themes/new-theme/scss/components/_button_groups.scss](admin-dev/themes/new-theme/scss/components/_button_groups.scss)
- [admin-dev/themes/new-theme/scss/components/_cards.scss](admin-dev/themes/new-theme/scss/components/_cards.scss)
- [admin-dev/themes/new-theme/scss/components/_grid.scss](admin-dev/themes/new-theme/scss/components/_grid.scss)
- [admin-dev/themes/new-theme/scss/pages/orders/_orders_main.scss](admin-dev/themes/new-theme/scss/pages/orders/_orders_main.scss)
- [admin-dev/themes/new-theme/scss/pages/orders/_orders_view.scss](admin-dev/themes/new-theme/scss/pages/orders/_orders_view.scss)
- [admin-dev/themes/new-theme/scss/pages/product/_product_light_list.scss](admin-dev/themes/new-theme/scss/pages/product/_product_light_list.scss)
- [admin-dev/themes/new-theme/scss/pages/stock/stock_page.scss](admin-dev/themes/new-theme/scss/pages/stock/stock_page.scss)
- [src/Adapter/Attribute/AbstractAttributeHandler.php](src/Adapter/Attribute/AbstractAttributeHandler.php)
- [src/Adapter/Attribute/CommandHandler/BulkDeleteAttributeHandler.php](src/Adapter/Attribute/CommandHandler/BulkDeleteAttributeHandler.php)
- [src/Adapter/Attribute/CommandHandler/DeleteAttributeHandler.php](src/Adapter/Attribute/CommandHandler/DeleteAttributeHandler.php)
- [src/Adapter/Configuration/LogsConfiguration.php](src/Adapter/Configuration/LogsConfiguration.php)
- [src/Adapter/Discount/Repository/DiscountTypeRepository.php](src/Adapter/Discount/Repository/DiscountTypeRepository.php)
- [src/Adapter/Form/ChoiceProvider/DiscountTypeChoiceProvider.php](src/Adapter/Form/ChoiceProvider/DiscountTypeChoiceProvider.php)
- [src/Adapter/Product/Grid/Data/Factory/ProductLightGridDataFactoryDecorator.php](src/Adapter/Product/Grid/Data/Factory/ProductLightGridDataFactoryDecorator.php)
- [src/Core/Domain/Discount/DiscountSettings.php](src/Core/Domain/Discount/DiscountSettings.php)
- [src/Core/Domain/Order/QueryResult/OrderHistoryForViewing.php](src/Core/Domain/Order/QueryResult/OrderHistoryForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderStatusForViewing.php](src/Core/Domain/Order/QueryResult/OrderStatusForViewing.php)
- [src/Core/Form/IdentifiableObject/OptionProvider/DiscountFormOptionsProvider.php](src/Core/Form/IdentifiableObject/OptionProvider/DiscountFormOptionsProvider.php)
- [src/Core/Grid/Action/AbstractGridAction.php](src/Core/Grid/Action/AbstractGridAction.php)
- [src/Core/Grid/Action/GridActionCollection.php](src/Core/Grid/Action/GridActionCollection.php)
- [src/Core/Grid/Action/GridActionCollectionInterface.php](src/Core/Grid/Action/GridActionCollectionInterface.php)
- [src/Core/Grid/Action/Row/AbstractRowAction.php](src/Core/Grid/Action/Row/AbstractRowAction.php)
- [src/Core/Grid/Action/Row/AccessibilityChecker/PrintDeliverySlipAccessibilityChecker.php](src/Core/Grid/Action/Row/AccessibilityChecker/PrintDeliverySlipAccessibilityChecker.php)
- [src/Core/Grid/Action/Row/AccessibilityChecker/PrintInvoiceAccessibilityChecker.php](src/Core/Grid/Action/Row/AccessibilityChecker/PrintInvoiceAccessibilityChecker.php)
- [src/Core/Grid/Action/Row/RowActionCollection.php](src/Core/Grid/Action/Row/RowActionCollection.php)
- [src/Core/Grid/Action/Row/RowActionCollectionInterface.php](src/Core/Grid/Action/Row/RowActionCollectionInterface.php)
- [src/Core/Grid/Action/Row/RowActionInterface.php](src/Core/Grid/Action/Row/RowActionInterface.php)
- [src/Core/Grid/Action/Row/Type/Category/DeleteCategoryRowAction.php](src/Core/Grid/Action/Row/Type/Category/DeleteCategoryRowAction.php)
- [src/Core/Grid/Action/Row/Type/Customer/DeleteCustomerRowAction.php](src/Core/Grid/Action/Row/Type/Customer/DeleteCustomerRowAction.php)
- [src/Core/Grid/Action/Row/Type/LinkRowAction.php](src/Core/Grid/Action/Row/Type/LinkRowAction.php)
- [src/Core/Grid/Action/Row/Type/SubmitRowAction.php](src/Core/Grid/Action/Row/Type/SubmitRowAction.php)
- [src/Core/Grid/Column/AbstractColumn.php](src/Core/Grid/Column/AbstractColumn.php)
- [src/Core/Grid/Column/ColumnCollection.php](src/Core/Grid/Column/ColumnCollection.php)
- [src/Core/Grid/Column/ColumnCollectionInterface.php](src/Core/Grid/Column/ColumnCollectionInterface.php)
- [src/Core/Grid/Column/ColumnInterface.php](src/Core/Grid/Column/ColumnInterface.php)
- [src/Core/Grid/Column/Type/Category/CategoryPositionColumn.php](src/Core/Grid/Column/Type/Category/CategoryPositionColumn.php)
- [src/Core/Grid/Column/Type/Common/ActionColumn.php](src/Core/Grid/Column/Type/Common/ActionColumn.php)
- [src/Core/Grid/Column/Type/Common/BulkActionColumn.php](src/Core/Grid/Column/Type/Common/BulkActionColumn.php)
- [src/Core/Grid/Column/Type/Common/ChoiceColumn.php](src/Core/Grid/Column/Type/Common/ChoiceColumn.php)
- [src/Core/Grid/Column/Type/Common/DateTimeColumn.php](src/Core/Grid/Column/Type/Common/DateTimeColumn.php)
- [src/Core/Grid/Column/Type/Common/LinkColumn.php](src/Core/Grid/Column/Type/Common/LinkColumn.php)
- [src/Core/Grid/Column/Type/Employee/EmployeeNameWithAvatarColumn.php](src/Core/Grid/Column/Type/Employee/EmployeeNameWithAvatarColumn.php)
- [src/Core/Grid/Column/Type/Status/SeverityLevelColumn.php](src/Core/Grid/Column/Type/Status/SeverityLevelColumn.php)
- [src/Core/Grid/Data/Factory/DoctrineGridDataFactory.php](src/Core/Grid/Data/Factory/DoctrineGridDataFactory.php)
- [src/Core/Grid/Data/Factory/OrderGridDataFactory.php](src/Core/Grid/Data/Factory/OrderGridDataFactory.php)
- [src/Core/Grid/Data/GridData.php](src/Core/Grid/Data/GridData.php)
- [src/Core/Grid/Data/GridDataInterface.php](src/Core/Grid/Data/GridDataInterface.php)
- [src/Core/Grid/Definition/Factory/AbstractGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/AbstractGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/DeleteActionTrait.php](src/Core/Grid/Definition/Factory/DeleteActionTrait.php)
- [src/Core/Grid/Definition/Factory/DiscountGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/DiscountGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/GridDefinitionFactoryInterface.php](src/Core/Grid/Definition/Factory/GridDefinitionFactoryInterface.php)
- [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/Monitoring/AbstractProductGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/Monitoring/AbstractProductGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/OrderGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/OrderGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/ProductLightGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/ProductLightGridDefinitionFactory.php)
- [src/Core/Grid/Exception/UnsupportedParameterException.php](src/Core/Grid/Exception/UnsupportedParameterException.php)
- [src/Core/Grid/Filter/GridFilterFormFactory.php](src/Core/Grid/Filter/GridFilterFormFactory.php)
- [src/Core/Grid/Filter/GridFilterFormFactoryInterface.php](src/Core/Grid/Filter/GridFilterFormFactoryInterface.php)
- [src/Core/Grid/Grid.php](src/Core/Grid/Grid.php)
- [src/Core/Grid/GridFactory.php](src/Core/Grid/GridFactory.php)
- [src/Core/Grid/GridFactoryInterface.php](src/Core/Grid/GridFactoryInterface.php)
- [src/Core/Grid/GridInterface.php](src/Core/Grid/GridInterface.php)
- [src/Core/Grid/Presenter/GridPresenter.php](src/Core/Grid/Presenter/GridPresenter.php)
- [src/Core/Grid/Query/DiscountQueryBuilder.php](src/Core/Grid/Query/DiscountQueryBuilder.php)
- [src/Core/Grid/Query/DoctrineQueryBuilderInterface.php](src/Core/Grid/Query/DoctrineQueryBuilderInterface.php)
- [src/Core/Grid/Query/DoctrineQueryParser.php](src/Core/Grid/Query/DoctrineQueryParser.php)
- [src/Core/Grid/Query/OrderQueryBuilder.php](src/Core/Grid/Query/OrderQueryBuilder.php)
- [src/Core/Grid/Query/ProductLightQueryBuilder.php](src/Core/Grid/Query/ProductLightQueryBuilder.php)
- [src/Core/Grid/Query/QueryParserInterface.php](src/Core/Grid/Query/QueryParserInterface.php)
- [src/Core/Search/Filters/DiscountFilters.php](src/Core/Search/Filters/DiscountFilters.php)
- [src/PrestaShopBundle/Command/APIClientCommand.php](src/PrestaShopBundle/Command/APIClientCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/LogsController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/LogsController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/DiscountController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/DiscountController.php)
- [src/PrestaShopBundle/Entity/Repository/LogRepository.php](src/PrestaShopBundle/Entity/Repository/LogRepository.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountPeriodType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountPeriodType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeChoiceType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeChoiceType.php)
- [src/PrestaShopBundle/Form/Admin/Type/FilterLinkFilterType.php](src/PrestaShopBundle/Form/Admin/Type/FilterLinkFilterType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/discount.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/discount.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid.yml](src/PrestaShopBundle/Resources/config/services/core/grid.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/link.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/link.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/submit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Actions/Row/submit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/Table/filters_row.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/Table/filters_row.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/Table/headers_row.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/Table/headers_row.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/bulk_actions.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/bulk_actions.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/bulk_actions_select_all.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/bulk_actions_select_all.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/filter_link_group.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/filter_link_group.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/table.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/table.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/action.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/action.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/choice.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/choice.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link_group.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/link_group.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Header/Content/default.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Header/Content/default.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/grid.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/grid.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/grid_panel.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/grid_panel.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/create_discount_modal.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/create_discount_modal.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Discount/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/light_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Catalog/Product/light_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/history.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/history.html.twig)
- [src/PrestaShopBundle/Twig/Extension/GridExtension.php](src/PrestaShopBundle/Twig/Extension/GridExtension.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/CommonConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/CommonConfigurationFeatureContext.php)
- [tests/Integration/Core/Grid/Query/OrderQueryBuilderTest.php](tests/Integration/Core/Grid/Query/OrderQueryBuilderTest.php)
- [tests/Unit/Core/Grid/Data/Factory/DoctrineGridDataFactoryTest.php](tests/Unit/Core/Grid/Data/Factory/DoctrineGridDataFactoryTest.php)
- [tests/Unit/Core/Grid/Definition/Factory/AbstractGridDefinitionFactoryTest.php](tests/Unit/Core/Grid/Definition/Factory/AbstractGridDefinitionFactoryTest.php)
- [tests/Unit/Core/Grid/Presenter/GridPresenterTest.php](tests/Unit/Core/Grid/Presenter/GridPresenterTest.php)
- [tests/Unit/Core/Grid/Query/DoctrineQueryParserTest.php](tests/Unit/Core/Grid/Query/DoctrineQueryParserTest.php)
- [tests/Unit/Core/Search/Builder/RequestFiltersBuilderTest.php](tests/Unit/Core/Search/Builder/RequestFiltersBuilderTest.php)
- [tests/Unit/Core/Search/Builder/TypedBuilder/ProductCombinationFiltersBuilderTest.php](tests/Unit/Core/Search/Builder/TypedBuilder/ProductCombinationFiltersBuilderTest.php)

</details>



The Grid System is the modern architectural replacement for `HelperList` in the PrestaShop admin panel. It is a decoupled, component-based system built on Symfony principles to display, filter, and manage data tables. The system separates the definition of the grid (columns, filters, actions) from the data retrieval logic (SQL/Doctrine) and the presentation layer (Twig).

## Core Architecture

The Grid system operates through a pipeline where a `GridFactory` orchestrates the creation of a `Grid` object by combining a `GridDefinition` and `GridData`.

### Grid Components Relationship

The following diagram maps the high-level concepts to their corresponding code entities within the `PrestaShop\PrestaShop\Core\Grid` namespace.

**Grid Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TableDefinition["Table Structure"]
        DataFetch["Data Retrieval"]
        UserSearch["Search & Pagination"]
        Render["UI Rendering"]
    end

    subgraph "Code Entity Space"
        Factory["GridFactoryInterface"]
        Definition["GridDefinitionInterface"]
        DataFactory["GridDataFactoryInterface"]
        QueryBuilder["DoctrineQueryBuilderInterface"]
        Presenter["GridPresenterInterface"]
    end

    TableDefinition --> Definition
    DataFetch --> DataFactory
    DataFetch --> QueryBuilder
    UserSearch --> Definition
    Render --> Presenter
    Factory -->|Combines| Definition
    Factory -->|Combines| DataFactory
```
Sources: [src/Core/Grid/Definition/Factory/AbstractGridDefinitionFactory.php:26-73](), [src/Core/Grid/Presenter/GridPresenter.php:22-82]()

## Grid Definition

A `GridDefinition` contains the metadata for the table. This includes column types, available filters, row actions, and bulk actions. Definitions are created via factories implementing `GridDefinitionFactoryInterface`.

### Definition Factories
Most factories extend `AbstractGridDefinitionFactory`, which provides a hook-driven mechanism (`action{GridId}GridDefinitionModifier`) to allow modules to modify the grid structure dynamically [src/Core/Grid/Definition/Factory/AbstractGridDefinitionFactory.php:67-71]().

*   **Columns**: Defined in `getColumns()`. Types include `DataColumn`, `DateTimeColumn`, `ActionColumn`, and specialized types like `EmployeeNameWithAvatarColumn` [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:65-146]().
*   **Filters**: Defined in `getFilters()`. These map UI inputs to data fields [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:151-200]().
*   **Actions**: Include `RowAction` (per row) and `BulkAction` (on selection) [src/Core/Grid/Definition/Factory/OrderGridDefinitionFactory.php:12-20]().

### Example: Log Grid Definition
The `LogGridDefinitionFactory` defines the structure for the "Advanced Parameters > Logs" page.

| Component | Implementation |
| :--- | :--- |
| **Grid ID** | `logs` [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:31]() |
| **Columns** | `id_log`, `employee`, `severity`, `message`, `date_add` [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:65-143]() |
| **Filters** | `id_log` (TextType), `severity` (LogSeverityChoiceType) [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:155-171]() |

Sources: [src/Core/Grid/Definition/Factory/AbstractGridDefinitionFactory.php:26-73](), [src/Core/Grid/Definition/Factory/LogGridDefinitionFactory.php:29-200]()

## Data Retrieval and Query Building

The Grid system uses a specialized Query Builder layer to fetch data, typically using Doctrine DBAL.

### Data Flow
1.  The `GridFactory` calls a `GridDataFactory`.
2.  The `GridDataFactory` uses a `DoctrineQueryBuilderInterface` to generate two SQL queries: one for the records (with limit/offset) and one for the total count.
3.  The `DoctrineSearchCriteriaApplicator` applies pagination and sorting to the QueryBuilder [src/PrestaShopBundle/Resources/config/services/core/grid.yml:28-32]().

**Data Retrieval Sequence**
```mermaid
sequenceDiagram
    participant C as LogsController
    participant GF as GridFactory
    participant QB as OrderQueryBuilder
    participant DB as Database

    C->>GF: getGrid(SearchCriteria)
    GF->>QB: getSearchQueryBuilder(SearchCriteria)
    QB-->>GF: QueryBuilder Object
    GF->>DB: Execute SQL (Records + Count)
    DB-->>GF: ResultSet
    GF-->>C: Grid Object
```
Sources: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/LogsController.php:34-58](), [src/Core/Grid/Query/OrderQueryBuilder.php:67-128](), [src/PrestaShopBundle/Resources/config/services/core/grid.yml:25-32]()

### Query Builders
Classes like `OrderQueryBuilder` implement the specific SQL logic for a grid, including complex joins, id-first pagination optimizations, and filter applications [src/Core/Grid/Query/OrderQueryBuilder.php:17-128]().
*   `getSearchQueryBuilder`: Returns the query for the actual data [src/Core/Grid/Query/OrderQueryBuilder.php:67-128]().
*   `getCountQueryBuilder`: Returns the query to count total matching rows [src/Core/Grid/Query/OrderQueryBuilder.php:133-140]().

Sources: [src/Core/Grid/Query/OrderQueryBuilder.php:17-140]()

## Presenting and Rendering

The `GridPresenter` transforms the `Grid` object into a plain array suitable for Twig templates.

### GridPresenter
The `present()` method prepares data, including formatting columns, handling position columns, mapping filters, and dispatching the `action{GridId}GridPresenterModifier` hook [src/Core/Grid/Presenter/GridPresenter.php:37-82]().

```php
$this->hookDispatcher->dispatchWithParameters('action' . Container::camelize($definition->getId()) . 'GridPresenterModifier', [
    'presented_grid' => &$presentedGrid,
]);
```
Sources: [src/Core/Grid/Presenter/GridPresenter.php:22-82]()

### Twig Rendering
Grids are rendered in templates using blocks defined in table partials such as `table.html.twig`.
```twig
<table class="grid-table js-grid-table table {% if is_ordering_column(grid) %}grid-ordering-column{% endif %} {% if grid.attributes.is_empty_state %}border-0{% endif %}"
       id="{{ grid.id }}_grid_table"
       data-query="{{ grid.data.query }}"
       data-limit="{{ grid.pagination.limit }}"
       data-offset="{{ grid.pagination.offset }}"
       data-total="{{ grid.data.records_total }}"
>
```
Sources: [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Blocks/table.html.twig:27-33]()

## Service Configuration

Grids are defined in the Symfony container. Core grid services, such as doctrine query parsers, criteria applicators, and grid presenters, are wired in service configuration files.

```yaml
services:
  _defaults:
    public: true

  PrestaShop\PrestaShop\Core\Grid\Presenter\GridPresenter:
    public: false
    arguments:
      - '@prestashop.core.hook.dispatcher'

  PrestaShop\PrestaShop\Core\Grid\Query\DoctrineSearchCriteriaApplicator:
    autowire: true
    public: false
```
Sources: [src/PrestaShopBundle/Resources/config/services/core/grid.yml:8-32]()

### Implementation in Controller
A controller uses injected grid factories to fetch grid instances and present them to the view via admin controller helper methods.

```php
#[AdminSecurity("is_granted('read', request.get('_legacy_controller'))", message: 'Access denied.')]
public function indexAction(
    LogsFilters $filters,
    #[Autowire(service: 'prestashop.core.grid.log_factory')]
    GridFactoryInterface $gridLogFactory,
    #[Autowire(service: 'prestashop.adapter.logs.form_handler')]
    FormHandlerInterface $formHandler,
    #[Autowire(service: 'prestashop.adapter.logs_database.form_handler')]
    FormHandlerInterface $databaseFormHandler,
): Response {
    $grid = $gridLogFactory->getGrid($filters);
    
    return $this->render('@PrestaShop/Admin/Configure/AdvancedParameters/LogsPage/index.html.twig', [
        'grid' => $this->presentGrid($grid),
    ]);
}
```
Sources: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/LogsController.php:33-58]()

---

# Page: System Administration and Configuration

# System Administration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/phpstan/autoload.php](.github/workflows/phpstan/autoload.php)
- [admin-dev/themes/new-theme/js/pages/product-preferences/index.ts](admin-dev/themes/new-theme/js/pages/product-preferences/index.ts)
- [classes/Configuration.php](classes/Configuration.php)
- [classes/ConfigurationKPI.php](classes/ConfigurationKPI.php)
- [phpstan-baseline.neon](phpstan-baseline.neon)
- [phpstan.neon.dist](phpstan.neon.dist)
- [src/Adapter/CMS/CMSDataProvider.php](src/Adapter/CMS/CMSDataProvider.php)
- [src/Adapter/Configuration.php](src/Adapter/Configuration.php)
- [src/Adapter/Order/Delivery/SlipOptionsConfiguration.php](src/Adapter/Order/Delivery/SlipOptionsConfiguration.php)
- [src/Adapter/Order/Delivery/SlipPdfConfiguration.php](src/Adapter/Order/Delivery/SlipPdfConfiguration.php)
- [src/Adapter/Order/GeneralConfiguration.php](src/Adapter/Order/GeneralConfiguration.php)
- [src/Adapter/Order/GiftOptionsConfiguration.php](src/Adapter/Order/GiftOptionsConfiguration.php)
- [src/Adapter/Order/Invoice.php](src/Adapter/Order/Invoice.php)
- [src/Adapter/Preferences/PreferencesConfiguration.php](src/Adapter/Preferences/PreferencesConfiguration.php)
- [src/Adapter/Product/GeneralConfiguration.php](src/Adapter/Product/GeneralConfiguration.php)
- [src/Adapter/Product/PageConfiguration.php](src/Adapter/Product/PageConfiguration.php)
- [src/Adapter/Product/PaginationConfiguration.php](src/Adapter/Product/PaginationConfiguration.php)
- [src/Adapter/Product/StockConfiguration.php](src/Adapter/Product/StockConfiguration.php)
- [src/Adapter/Shop/MaintenanceConfiguration.php](src/Adapter/Shop/MaintenanceConfiguration.php)
- [src/Core/Configuration/AbstractMultistoreConfiguration.php](src/Core/Configuration/AbstractMultistoreConfiguration.php)
- [src/Core/ConfigurationInterface.php](src/Core/ConfigurationInterface.php)
- [src/Core/Domain/Shop/ValueObject/ShopCollection.php](src/Core/Domain/Shop/ValueObject/ShopCollection.php)
- [src/Core/Domain/Shop/ValueObject/ShopConstraint.php](src/Core/Domain/Shop/ValueObject/ShopConstraint.php)
- [src/Core/Feature/Enum/ShopModeEnum.php](src/Core/Feature/Enum/ShopModeEnum.php)
- [src/Core/Feature/ShopModeFeature.php](src/Core/Feature/ShopModeFeature.php)
- [src/Core/Form/FormHandler.php](src/Core/Form/FormHandler.php)
- [src/Core/Order/InvoiceInterface.php](src/Core/Order/InvoiceInterface.php)
- [src/PrestaShopBundle/Command/ModuleCommand.php](src/PrestaShopBundle/Command/ModuleCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/OrderPreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/OrderPreferencesController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/PreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/PreferencesController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ProductPreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ProductPreferencesController.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GeneralType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GeneralType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GiftOptionsType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GiftOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/GeneralType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/GeneralType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PageType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PageType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PaginationType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PaginationType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/StockType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/StockType.php)
- [src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php](src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php)
- [src/PrestaShopBundle/Form/Admin/Type/MoneyWithSuffixType.php](src/PrestaShopBundle/Form/Admin/Type/MoneyWithSuffixType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/product_preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/product_preferences.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_general.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_general.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_page.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_page.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_pagination.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_pagination.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_stock.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_stock.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_general.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_general.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_gift_options.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_gift_options.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/order_preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/order_preferences.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/preferences.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/product_preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/product_preferences.html.twig)
- [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php](src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php)
- [src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php](src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php)
- [tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php](tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php)
- [tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Resources/DummyMultistoreConfiguration.php](tests/Resources/DummyMultistoreConfiguration.php)
- [tests/TestCase/AbstractConfigurationTestCase.php](tests/TestCase/AbstractConfigurationTestCase.php)
- [tests/Unit/Adapter/Order/GeneralConfigurationTest.php](tests/Unit/Adapter/Order/GeneralConfigurationTest.php)
- [tests/Unit/Adapter/Order/GiftOptionsConfigurationTest.php](tests/Unit/Adapter/Order/GiftOptionsConfigurationTest.php)
- [tests/Unit/Adapter/Preferences/PreferencesConfigurationTest.php](tests/Unit/Adapter/Preferences/PreferencesConfigurationTest.php)
- [tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php](tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php)
- [tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php](tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php)
- [tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php](tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php)
- [tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php](tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php)
- [tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php](tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php)
- [tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)

</details>



This document covers the administrative functions in PrestaShop that allow store administrators to configure, manage, and maintain their e-commerce installation. It focuses on configuration management, multi-shop parameter scoping, data import/export, translation management, access control, module positioning, and experimental feature flags.

## Purpose and Scope

The System Administration components in PrestaShop provide mechanisms for:

1. Managing system configuration, performance settings, and store preferences across single or multi-shop contexts.
2. Importing and exporting data through CSV files.
3. Managing translations and internationalization.
4. Controlling access through employees, profiles, and permissions.
5. Positioning modules within hooks for display customization.
6. Providing programmatic management via the Admin API and OAuth2.
7. Toggling experimental features and feature flags.

For details on specific topics, see:
- [Configuration and Performance Settings](#7.1) — Detail system configuration management, shop preferences, caching, profiling and performance optimization
- [Import and Export System](#7.2) — Explain CSV import for products, customers, and other entities, plus data export functionality
- [Translations and Internationalization](#7.3) — Document translation management, language packs, translation providers/extractors and the AdminTranslationsController
- [Access Control and Security](#7.4) — Explain employee profiles, permissions, customer groups, sessions and security mechanisms
- [Module Positions and Hook Management](#7.5) — Document the AdminModulesPositionsController, the Symfony PositionsController and hook-to-module assignment interface
- [Admin API and OAuth2](#7.6) — Document the AdminAPIKernel, API Platform resources, OAuth2 client credentials flow, and REST endpoints for programmatic management
- [Feature Flags and Experimental Features](#7.7) — Document the feature flag entity, settings, admin controller and how experimental subsystems are toggled

## Overview of Administrative Systems

PrestaShop's administration architecture bridges legacy ORM-based configuration stores with modern Symfony service adapters, form types, and multistore constraint value objects.

Diagram: Configuration & Multistore Architecture (Bridging Natural Language to Code Entity Space)
```mermaid
flowchart TB
    subgraph "Natural Language Space"
        direction TB
        StorePreferences["Store Preferences & Maintenance"]
        ConfigurationStore["Configuration Key-Value Store"]
        MultistoreContext["Multi-Shop Hierarchy & Constraints"]
    end

    subgraph "Code Entity Space"
        direction TB
        PreferencesConfig["PreferencesConfiguration<br/>(src/Adapter/Preferences/PreferencesConfiguration.php)"]
        MaintenanceConfig["MaintenanceConfiguration<br/>(src/Adapter/Shop/MaintenanceConfiguration.php)"]
        ConfigurationLegacy["ConfigurationCore<br/>(classes/Configuration.php)"]
        ConfigurationAdapter["PrestaShop\\PrestaShop\\Adapter\\Configuration<br/>(src/Adapter/Configuration.php)"]
        ShopConstraintObj["PrestaShop\\PrestaShop\\Core\\Domain\\Shop\\ValueObject\\ShopConstraint<br/>(src/Core/Domain/Shop/ValueObject/ShopConstraint.php)"]
        MultistoreEnabler["PrestaShopBundle\\Service\\Form\\MultistoreCheckboxEnabler<br/>(src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php)"]
    end

    StorePreferences --> PreferencesConfig
    StorePreferences --> MaintenanceConfig
    ConfigurationStore --> ConfigurationLegacy
    ConfigurationStore --> ConfigurationAdapter
    MultistoreContext --> ShopConstraintObj
    MultistoreContext --> MultistoreEnabler
    ConfigurationAdapter --> ConfigurationLegacy
```
Sources:
- [classes/Configuration.php:12-46]()
- [src/Adapter/Configuration.php:26-170]()
- [src/Adapter/Preferences/PreferencesConfiguration.php:20-51]()
- [src/Adapter/Shop/MaintenanceConfiguration.php:15-35]()
- [src/Core/Domain/Shop/ValueObject/ShopConstraint.php:13-87]()
- [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php:35-57]()

## Configuration and Performance Settings (#7.1)

System configuration settings are persisted in the `ps_configuration` table via the `ConfigurationCore` model [classes/Configuration.php:12-46](). Modern Symfony services interact with these settings through `PrestaShop\PrestaShop\Adapter\Configuration` [src/Adapter/Configuration.php:26-170](), which supports hierarchical lookup across shops, shop groups, and global contexts using `ShopConstraint` [src/Core/Domain/Shop/ValueObject/ShopConstraint.php:13-87]().

Specialized configuration adapters such as `PreferencesConfiguration` [src/Adapter/Preferences/PreferencesConfiguration.php:20-51]() and `MaintenanceConfiguration` [src/Adapter/Shop/MaintenanceConfiguration.php:15-35]() handle domain-specific options like shop mode, maintenance IP restrictions, and SSL preferences. Form handling in the back office leverages services like `MultistoreCheckboxEnabler` to manage field overrides across multiple shops [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php:35-82]().

Diagram: Command and Form Execution Flow (Bridging Code Entity Space)
```mermaid
flowchart LR
    subgraph "CLI / Admin UI"
        CLI["ModuleCommand<br/>(src/PrestaShopBundle/Command/ModuleCommand.php)"]
        Form["PreferencesType<br/>(src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php)"]
    end

    subgraph "Core Business Logic"
        ModManager["ModuleManager"]
        ShopConstraintVal["ShopConstraint<br/>(src/Core/Domain/Shop/ValueObject/ShopConstraint.php)"]
    end

    CLI --> ModManager
    Form --> ShopConstraintVal
```
Sources:
- [src/PrestaShopBundle/Command/ModuleCommand.php:24-82]()
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php:28-84]()
- [src/Core/Domain/Shop/ValueObject/ShopConstraint.php:13-87]()

For details, see [Configuration and Performance Settings](#7.1).

## Import and Export System (#7.2)

The import system provides bulk creation and updating capabilities for entities such as products, categories, and customers through CSV uploads. Modern controllers and form data providers validate files and handle row-by-row mapping.

For details, see [Import and Export System](#7.2).

## Translations and Internationalization (#7.3)

Localization is managed through language packs, CLDR data readers, and translation controllers. Strings across the Back Office, Front Office, and modules are handled via XLIFF files and database translation tables.

For details, see [Translations and Internationalization](#7.3).

## Access Control and Security (#7.4)

Administrative security relies on `Employee` records assigned to specific `Profile` definitions that restrict access across controllers and views. Session tokens and security checks prevent unauthorized requests.

For details, see [Access Control and Security](#7.4).

## Module Positions and Hook Management (#7.5)

Modules hook into execution points throughout the application lifecycle. Hook assignment, ordering, and graphical positioning are managed through administrative controllers and services such as `ModuleCommand` [src/PrestaShopBundle/Command/ModuleCommand.php:24-82]().

Sources:
- [src/PrestaShopBundle/Command/ModuleCommand.php:24-82]()

For details, see [Module Positions and Hook Management](#7.5).

## Admin API and OAuth2 (#7.6)

Programmatic access is provided via an API Platform-based REST API initialized through `AdminAPIKernel`. It utilizes the OAuth2 client credentials flow for secure machine-to-machine communication.

For details, see [Admin API and OAuth2](#7.6).

## Feature Flags and Experimental Features (#7.7)

Experimental subsystems and UI enhancements (such as improved B2B modes and shop features) are governed by feature flag settings and state checkers. These allow developers and administrators to opt-in to pre-release architectural changes safely.

For details, see [Feature Flags and Experimental Features](#7.7).

---

# Page: Configuration and Performance Settings

# Configuration and Performance Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/phpstan/autoload.php](.github/workflows/phpstan/autoload.php)
- [admin-dev/themes/new-theme/js/pages/product-preferences/index.ts](admin-dev/themes/new-theme/js/pages/product-preferences/index.ts)
- [classes/Configuration.php](classes/Configuration.php)
- [classes/ConfigurationKPI.php](classes/ConfigurationKPI.php)
- [phpstan-baseline.neon](phpstan-baseline.neon)
- [phpstan.neon.dist](phpstan.neon.dist)
- [src/Adapter/Backup/Backup.php](src/Adapter/Backup/Backup.php)
- [src/Adapter/Backup/BackupRemover.php](src/Adapter/Backup/BackupRemover.php)
- [src/Adapter/Backup/BackupRepository.php](src/Adapter/Backup/BackupRepository.php)
- [src/Adapter/Backup/DatabaseBackupCreator.php](src/Adapter/Backup/DatabaseBackupCreator.php)
- [src/Adapter/CMS/CMSDataProvider.php](src/Adapter/CMS/CMSDataProvider.php)
- [src/Adapter/Configuration.php](src/Adapter/Configuration.php)
- [src/Adapter/Order/Delivery/SlipOptionsConfiguration.php](src/Adapter/Order/Delivery/SlipOptionsConfiguration.php)
- [src/Adapter/Order/Delivery/SlipPdfConfiguration.php](src/Adapter/Order/Delivery/SlipPdfConfiguration.php)
- [src/Adapter/Order/GeneralConfiguration.php](src/Adapter/Order/GeneralConfiguration.php)
- [src/Adapter/Order/GiftOptionsConfiguration.php](src/Adapter/Order/GiftOptionsConfiguration.php)
- [src/Adapter/Order/Invoice.php](src/Adapter/Order/Invoice.php)
- [src/Adapter/Preferences/PreferencesConfiguration.php](src/Adapter/Preferences/PreferencesConfiguration.php)
- [src/Adapter/Product/GeneralConfiguration.php](src/Adapter/Product/GeneralConfiguration.php)
- [src/Adapter/Product/PageConfiguration.php](src/Adapter/Product/PageConfiguration.php)
- [src/Adapter/Product/PaginationConfiguration.php](src/Adapter/Product/PaginationConfiguration.php)
- [src/Adapter/Product/StockConfiguration.php](src/Adapter/Product/StockConfiguration.php)
- [src/Adapter/Shop/MaintenanceConfiguration.php](src/Adapter/Shop/MaintenanceConfiguration.php)
- [src/Core/Backup/BackupCollection.php](src/Core/Backup/BackupCollection.php)
- [src/Core/Backup/BackupCollectionInterface.php](src/Core/Backup/BackupCollectionInterface.php)
- [src/Core/Backup/BackupInterface.php](src/Core/Backup/BackupInterface.php)
- [src/Core/Backup/Comparator/BackupByDateComparator.php](src/Core/Backup/Comparator/BackupByDateComparator.php)
- [src/Core/Backup/Comparator/BackupComparatorInterface.php](src/Core/Backup/Comparator/BackupComparatorInterface.php)
- [src/Core/Backup/Configuration/BackupOptionsConfiguration.php](src/Core/Backup/Configuration/BackupOptionsConfiguration.php)
- [src/Core/Backup/Exception/BackupException.php](src/Core/Backup/Exception/BackupException.php)
- [src/Core/Backup/Exception/DirectoryIsNotWritableException.php](src/Core/Backup/Exception/DirectoryIsNotWritableException.php)
- [src/Core/Backup/Listing/BackupGridDataFactory.php](src/Core/Backup/Listing/BackupGridDataFactory.php)
- [src/Core/Backup/Manager/BackupCreatorInterface.php](src/Core/Backup/Manager/BackupCreatorInterface.php)
- [src/Core/Backup/Manager/BackupRemoverInterface.php](src/Core/Backup/Manager/BackupRemoverInterface.php)
- [src/Core/Backup/Repository/BackupRepositoryInterface.php](src/Core/Backup/Repository/BackupRepositoryInterface.php)
- [src/Core/Configuration/AbstractMultistoreConfiguration.php](src/Core/Configuration/AbstractMultistoreConfiguration.php)
- [src/Core/ConfigurationInterface.php](src/Core/ConfigurationInterface.php)
- [src/Core/Domain/Shop/ValueObject/ShopCollection.php](src/Core/Domain/Shop/ValueObject/ShopCollection.php)
- [src/Core/Domain/Shop/ValueObject/ShopConstraint.php](src/Core/Domain/Shop/ValueObject/ShopConstraint.php)
- [src/Core/Feature/Enum/ShopModeEnum.php](src/Core/Feature/Enum/ShopModeEnum.php)
- [src/Core/Feature/ShopModeFeature.php](src/Core/Feature/ShopModeFeature.php)
- [src/Core/Form/FormHandler.php](src/Core/Form/FormHandler.php)
- [src/Core/Grid/Definition/Factory/BackupDefinitionFactory.php](src/Core/Grid/Definition/Factory/BackupDefinitionFactory.php)
- [src/Core/Order/InvoiceInterface.php](src/Core/Order/InvoiceInterface.php)
- [src/Core/Search/Filters/BackupFilters.php](src/Core/Search/Filters/BackupFilters.php)
- [src/PrestaShopBundle/Command/ModuleCommand.php](src/PrestaShopBundle/Command/ModuleCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/BackupController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/BackupController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/SqlManagerController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/SqlManagerController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/MaintenanceController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/OrderPreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/OrderPreferencesController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/PreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/PreferencesController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ProductPreferencesController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/ProductPreferencesController.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/CommandAndQueryRegisterPass.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Backup/BackupOptionsType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Backup/BackupOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/RequestSql/SqlRequestType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/RequestSql/SqlRequestType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/MaintenanceType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GeneralType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GeneralType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GiftOptionsType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/OrderPreferences/GiftOptionsType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/GeneralType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/GeneralType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PageType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PageType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PaginationType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/PaginationType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/StockType.php](src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/ProductPreferences/StockType.php)
- [src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php](src/PrestaShopBundle/Form/Admin/Type/IpAddressType.php)
- [src/PrestaShopBundle/Form/Admin/Type/MoneyWithSuffixType.php](src/PrestaShopBundle/Form/Admin/Type/MoneyWithSuffixType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/backup.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/backup.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/product_preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/product_preferences.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/admin.yml](src/PrestaShopBundle/Resources/config/services/adapter/admin.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/backup.yml](src/PrestaShopBundle/Resources/config/services/adapter/backup.yml)
- [src/PrestaShopBundle/Resources/config/services/core/backup.yml](src/PrestaShopBundle/Resources/config/services/core/backup.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_info.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_info.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_warning.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/backup_warning.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/download_file.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/download_file.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/options.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/Blocks/options.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/download_view.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/download_view.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/db_tables_panel.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/db_tables_panel.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/settings_panel.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/Blocks/settings_panel.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/view.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/view.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_general.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_general.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_page.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_page.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_pagination.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_pagination.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_stock.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/Blocks/product_preferences_stock.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_general.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_general.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_gift_options.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/Blocks/order_preferences_gift_options.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/order_preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/OrderPreferences/order_preferences.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/maintenance.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/preferences.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/product_preferences.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/product_preferences.html.twig)
- [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php](src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php)
- [src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php](src/PrestaShopBundle/Service/Multistore/CustomizedConfigurationChecker.php)
- [tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php](tests/Integration/Core/Addon/Theme/ThemeRepositoryTest.php)
- [tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Integration/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Resources/DummyMultistoreConfiguration.php](tests/Resources/DummyMultistoreConfiguration.php)
- [tests/TestCase/AbstractConfigurationTestCase.php](tests/TestCase/AbstractConfigurationTestCase.php)
- [tests/Unit/Adapter/Order/GeneralConfigurationTest.php](tests/Unit/Adapter/Order/GeneralConfigurationTest.php)
- [tests/Unit/Adapter/Order/GiftOptionsConfigurationTest.php](tests/Unit/Adapter/Order/GiftOptionsConfigurationTest.php)
- [tests/Unit/Adapter/Preferences/PreferencesConfigurationTest.php](tests/Unit/Adapter/Preferences/PreferencesConfigurationTest.php)
- [tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php](tests/Unit/Adapter/Shop/MaintenanceConfigurationTest.php)
- [tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php](tests/Unit/Core/Configuration/AbstractMultistoreConfigurationTest.php)
- [tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php](tests/Unit/PrestaShopBundle/Command/ExportThemeCommandTest.php)
- [tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php](tests/Unit/PrestaShopBundle/Service/Form/MultistoreCheckboxEnablerTest.php)
- [tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php](tests/Unit/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactoryTest.php)
- [tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php](tests/Unit/PrestaShopBundle/Twig/Locator/ModuleTemplateLoaderTest.php)
- [tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module1/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/AdvancedParameters/list.html.twig)
- [tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig](tests/Unit/Resources/twig/module3/views/PrestaShop/Admin/Configure/ShopParameters/test.html.twig)
- [tools/profiling/Controller.php](tools/profiling/Controller.php)
- [tools/profiling/Db.php](tools/profiling/Db.php)
- [tools/profiling/Hook.php](tools/profiling/Hook.php)
- [tools/profiling/Module.php](tools/profiling/Module.php)
- [tools/profiling/ObjectModel.php](tools/profiling/ObjectModel.php)
- [tools/profiling/Profiler.php](tools/profiling/Profiler.php)
- [tools/profiling/Tools.php](tools/profiling/Tools.php)
- [tools/profiling/index.php](tools/profiling/index.php)
- [tools/profiling/templates/configuration.tpl](tools/profiling/templates/configuration.tpl)
- [tools/profiling/templates/doubles.tpl](tools/profiling/templates/doubles.tpl)
- [tools/profiling/templates/files.tpl](tools/profiling/templates/files.tpl)
- [tools/profiling/templates/functions.tpl](tools/profiling/templates/functions.tpl)
- [tools/profiling/templates/functions/load-time.tpl](tools/profiling/templates/functions/load-time.tpl)
- [tools/profiling/templates/functions/memory.tpl](tools/profiling/templates/functions/memory.tpl)
- [tools/profiling/templates/functions/mysql-version.tpl](tools/profiling/templates/functions/mysql-version.tpl)
- [tools/profiling/templates/functions/objectmodel.tpl](tools/profiling/templates/functions/objectmodel.tpl)
- [tools/profiling/templates/functions/peak-memory.tpl](tools/profiling/templates/functions/peak-memory.tpl)
- [tools/profiling/templates/functions/php-version.tpl](tools/profiling/templates/functions/php-version.tpl)
- [tools/profiling/templates/functions/table.tpl](tools/profiling/templates/functions/table.tpl)
- [tools/profiling/templates/hooks.tpl](tools/profiling/templates/hooks.tpl)
- [tools/profiling/templates/links.tpl](tools/profiling/templates/links.tpl)
- [tools/profiling/templates/modules.tpl](tools/profiling/templates/modules.tpl)
- [tools/profiling/templates/objectmodel.tpl](tools/profiling/templates/objectmodel.tpl)
- [tools/profiling/templates/profiling.tpl](tools/profiling/templates/profiling.tpl)
- [tools/profiling/templates/redirect.tpl](tools/profiling/templates/redirect.tpl)
- [tools/profiling/templates/run.tpl](tools/profiling/templates/run.tpl)
- [tools/profiling/templates/stopwatch.tpl](tools/profiling/templates/stopwatch.tpl)
- [tools/profiling/templates/styles.tpl](tools/profiling/templates/styles.tpl)
- [tools/profiling/templates/summary.tpl](tools/profiling/templates/summary.tpl)
- [tools/profiling/templates/table-stress.tpl](tools/profiling/templates/table-stress.tpl)

</details>



## Purpose and Scope

This document explains PrestaShop's configuration management system, system preferences, caching layers, and performance optimization mechanisms. It details how database-backed configuration storage operates through `ConfigurationCore` [classes/Configuration.php:12-46](), how the modern Symfony Adapter layer bridges domain models via `PrestaShop\PrestaShop\Adapter\Configuration` [src/Adapter/Configuration.php:26-27](), and how runtime profiling and maintenance settings are coordinated.

---

## Configuration Storage Architecture

### Database Schema and Core Model

PrestaShop stores system configurations as key-value pairs in the database, with built-in multi-shop and multi-language support. 

- **`configuration`**: Main table storing configuration keys (`name`), values (`value`), and foreign key associations for shop groups (`id_shop_group`) and shops (`id_shop`). [classes/Configuration.php:35-42]()
- **`configuration_lang`**: Stores localized variants of configuration values for keys flagged as multilingual. [classes/Configuration.php:37]()

### Configuration Context Hierarchy

When retrieving configuration values, PrestaShop applies a hierarchical fallback mechanism: Shop-level settings take precedence over Shop Group-level settings, which in turn override global settings. This is managed via `ShopConstraint` value objects [src/Core/Domain/Shop/ValueObject/ShopConstraint.php:13-32]() within the `PrestaShop\PrestaShop\Adapter\Configuration` adapter [src/Adapter/Configuration.php:88-129]().

```mermaid
graph TB
    subgraph "Context Resolution Space"
        Req["Adapter\\Configuration::get()"]
        Const["ShopConstraint"]
        CheckStrict["ShopConstraint::isStrict()"]
        
        subgraph "Fallback Chain"
            ShopCheck["ConfigurationCore::hasKey(..., id_shop)"]
            GroupCheck["ConfigurationCore::hasKey(..., id_shop_group)"]
            GlobalCheck["ConfigurationCore::hasKey(...)"]
        end
        
        Val["Return Value"]
        Def["Return Default"]
    end

    Req --> Const
    Const --> CheckStrict
    CheckStrict -- "false" --> ShopCheck
    ShopCheck -- "Found" --> Val
    ShopCheck -- "Not Found" --> GroupCheck
    GroupCheck -- "Found" --> Val
    GroupCheck -- "Not Found" --> GlobalCheck
    GlobalCheck -- "Found" --> Val
    GlobalCheck -- "Not Found" --> Def
```
*Sources:* [src/Adapter/Configuration.php:88-129](), [src/Core/Domain/Shop/ValueObject/ShopConstraint.php:13-32]()

---

## Configuration API Layers

### Legacy Static API (`ConfigurationCore`)

The legacy configuration engine [classes/Configuration.php:10-46]() maintains static cache structures (`$_cache`, `$_new_cache_shop`, `$_new_cache_group`, `$_new_cache_global`) to avoid repeated database lookups during a single execution cycle [classes/Configuration.php:48-55]().

- `ConfigurationCore::loadConfiguration()`: Executes a single SQL query joining `configuration` and `configuration_lang` to load all settings into memory [classes/Configuration.php:154-193]().
- `ConfigurationCore::resetStaticCache()`: Clears static caches, primarily used during unit testing and state resets [classes/Configuration.php:142-149]().
- `ConfigurationCore::getIdByName()`: Resolves a configuration name to its primary key based on the active shop context [classes/Configuration.php:89-99]().

### Modern Symfony Adapter API (`PrestaShop\PrestaShop\Adapter\Configuration`)

Extending Symfony's `ParameterBag` and implementing `ShopConfigurationInterface`, the modern adapter layer abstracts legacy static method calls into dependency-injectable services [src/Adapter/Configuration.php:26-27]().

- `PrestaShop\PrestaShop\Adapter\Configuration::get()`: Fetches settings utilizing `ShopConstraint` resolution logic or falling back to PHP defined constants [src/Adapter/Configuration.php:88-129]().
- `PrestaShop\PrestaShop\Adapter\Configuration::set()`: Persists configuration values via `ConfigurationCore::updateValue()` with optional HTML sanitization parameters [src/Adapter/Configuration.php:144-170]().

*Sources:* [classes/Configuration.php:12-193](), [src/Adapter/Configuration.php:26-170]()

---

## Shop Preferences and Maintenance Configuration

### General Shop Preferences

Preferences such as security tokens, SSL settings, and shop modes are managed via `PreferencesConfiguration` [src/Adapter/Preferences/PreferencesConfiguration.php:20-21](). This class implements `DataConfigurationInterface` to read and write options defined in `PreferencesType` [src/PrestaShopBundle/Form/Admin/Configure/ShopParameters/General/PreferencesType.php:28-30]().

- **SSL & Tokens**: Controls `PS_SSL_ENABLED` and `PS_TOKEN_ENABLE` flags for front-office security [src/Adapter/Preferences/PreferencesConfiguration.php:39-40]().
- **Shop Mode**: Handles business contexts (B2C, B2B) via `ShopModeEnum` [src/Adapter/Preferences/PreferencesConfiguration.php:32-36]() and records changes using `PrestaShopLogger::addLog()` [src/Adapter/Preferences/PreferencesConfiguration.php:89-97]().

### Maintenance Mode Configuration

Maintenance settings are handled by `MaintenanceConfiguration`, which extends `AbstractMultistoreConfiguration` [src/Adapter/Shop/MaintenanceConfiguration.php:15-16]() to isolate multi-shop overrides.

- **Managed Options**: `enable_shop` (`PS_SHOP_ENABLE`), `maintenance_allow_admins` (`PS_MAINTENANCE_ALLOW_ADMINS`), `maintenance_ip` (`PS_MAINTENANCE_IP`), and `maintenance_text` (`PS_MAINTENANCE_TEXT`) [src/Adapter/Shop/MaintenanceConfiguration.php:20-34]().
- **Validation**: Enforces strict options validation via Symfony's `OptionsResolver` [src/Adapter/Shop/MaintenanceConfiguration.php:57-67]().

*Sources:* [src/Adapter/Preferences/PreferencesConfiguration.php:20-112](), [src/Adapter/Shop/MaintenanceConfiguration.php:15-68]()

---

## Performance Optimization and Profiling

### Profiling Architecture

When profiling mode is active, `tools/profiling/Controller.php` overrides core controller workflows to track execution stamps across application lifecycles [tools/profiling/Controller.php:6-22]().

```mermaid
graph TB
    subgraph "Execution Profiling Space"
        Init["Controller::__construct()"] --> Stamp1["Profiler::stamp('config')"]
        Stamp1 --> Run["Controller::run()"]
        Run --> StampInit["Profiler::stamp('init')"]
        StampInit --> Post["Controller::postProcess()"]
        Post --> StampPost["Profiler::stamp('postProcess')"]
        StampPost --> Disp["Controller::displayProfiling()"]
        Disp --> Proc["Profiler::processData()"]
    end
```
*Sources:* [tools/profiling/Controller.php:15-103]()

### Multistore Configuration UI Overrides

To handle configuration inheritance across multiple shops in the back office, `MultistoreCheckboxEnabler` inspects form fields and injects contextual override checkboxes (`multistore_` prefix) depending on whether the configuration key is overridden in the current shop context [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php:35-96]().

*Sources:* [src/PrestaShopBundle/Service/Form/MultistoreCheckboxEnabler.php:35-143]()

---

# Page: Import and Export System

# Import and Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl)
- [admin-dev/themes/new-theme/js/pages/import-data/ImportProgressModal.js](admin-dev/themes/new-theme/js/pages/import-data/ImportProgressModal.js)
- [classes/Currency.php](classes/Currency.php)
- [classes/Hook.php](classes/Hook.php)
- [classes/Language.php](classes/Language.php)
- [classes/LocalizationPack.php](classes/LocalizationPack.php)
- [classes/Tools.php](classes/Tools.php)
- [classes/module/Module.php](classes/module/Module.php)
- [controllers/admin/AdminImportController.php](controllers/admin/AdminImportController.php)
- [controllers/admin/AdminTranslationsController.php](controllers/admin/AdminTranslationsController.php)
- [src/Adapter/Import/DataMatchSaver.php](src/Adapter/Import/DataMatchSaver.php)
- [src/Core/Http/CookieOptions.php](src/Core/Http/CookieOptions.php)
- [src/Core/Import/File/FileFinder.php](src/Core/Import/File/FileFinder.php)
- [src/Core/Import/File/FileRemoval.php](src/Core/Import/File/FileRemoval.php)
- [src/Core/Import/File/FileUploader.php](src/Core/Import/File/FileUploader.php)
- [src/Core/Import/ImportDirectory.php](src/Core/Import/ImportDirectory.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportDataConfigurationFormDataProvider.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportDataConfigurationFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportDataConfigurationType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportDataConfigurationType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormDataProvider.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormDataProviderInterface.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormDataProviderInterface.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormHandler.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormHandler.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormHandlerInterface.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportFormHandlerInterface.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/GenerateMailsType.php](src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/GenerateMailsType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/TranslateMailsBodyType.php](src/PrestaShopBundle/Form/Admin/Improve/Design/MailTheme/TranslateMailsBodyType.php)
- [src/PrestaShopBundle/Form/Admin/Type/CommonAbstractType.php](src/PrestaShopBundle/Form/Admin/Type/CommonAbstractType.php)
- [src/PrestaShopBundle/Form/Admin/Type/LocaleChoiceType.php](src/PrestaShopBundle/Form/Admin/Type/LocaleChoiceType.php)
- [src/PrestaShopBundle/Form/FormHelper.php](src/PrestaShopBundle/Form/FormHelper.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/import.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/import.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_available_fields.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_available_fields.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_file_history.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_file_history.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_panel.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_panel.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_sample_files.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Blocks/import_sample_files.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/ImportDataConfiguration/Blocks/import_data_configuration.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/ImportDataConfiguration/Blocks/import_data_configuration.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/ImportPage/import.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/ImportPage/import.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/translate_mails_body_form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/MailTheme/Blocks/translate_mails_body_form.html.twig)
- [src/PrestaShopBundle/Translation/Provider/MailsBodyProvider.php](src/PrestaShopBundle/Translation/Provider/MailsBodyProvider.php)

</details>



## Purpose and Scope

This document covers PrestaShop's CSV-based import and export functionality for bulk data operations. The system allows administrators to import and export various business entities including products, categories, customers, addresses, brands, suppliers, search aliases, and store contacts. The architecture bridges a modern Symfony UI controller (`PrestaShopBundle\Controller\Admin\Configure\AdvancedParameters\ImportController`) with a robust legacy processing backend (`AdminImportControllerCore`). For information about database configuration and persistence, see [Database Schema and Configuration System](2.2). For product-specific data management, see [Product Data Model and Services](3.1).

**Sources**: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php:38-42](), [controllers/admin/AdminImportController.php:22-23]()

---

## Overview

PrestaShop's import/export system provides CSV-based bulk data operations through the admin interface. The import functionality is centralized in `AdminImportController`, while export capabilities are distributed across entity-specific admin controllers through list view functionality.

### Supported Entities

| Entity Type | Import | Export | Key Use Cases |
|------------|--------|--------|---------------|
| Products | Yes | Yes | Catalog management, bulk updates |
| Combinations | Yes | Yes | Product variations, attributes |
| Categories | Yes | Yes | Catalog structure |
| Customers | Yes | Yes | Customer data migration |
| Addresses | Yes | Yes | Customer/supplier addresses |
| Brands (Manufacturers) | Yes | Yes | Brand information |
| Suppliers | Yes | Yes | Supplier management |
| Search Aliases | Yes | Yes | Search optimization |
| Store Contacts | Yes | Yes | Physical store locations |

**Sources**: [controllers/admin/AdminImportController.php:80-90]()

---

## Import System Architecture

### Component Overview

The import architecture bridges natural language concepts (e.g., administrator actions and CSV definitions) to code entities across both the Symfony bundle and the legacy class structure.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["Administrator"]
    end

    subgraph "CodeEntitySpace"
        UI["ImportTypeForm<br/>src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Import/ImportType.php"]
        SymfonyCtrl["ImportController<br/>src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php"]
        LegacyCtrl["AdminImportController<br/>controllers/admin/AdminImportController.php"]
        Parser["PhpSpreadsheetIOFactory<br/>controllers/admin/AdminImportController.php:6"]
        OM["ObjectModel<br/>classes/ObjectModel.php"]
    end
    
    User -->| "Uploads CSV & Maps Fields" | UI
    UI -->| "Submits Request" | SymfonyCtrl
    SymfonyCtrl -->| "Forwards Request" | LegacyCtrl
    LegacyCtrl -->| "Parses File" | Parser
    Parser -->| "Instantiates & Saves" | OM
```

**Sources**: [controllers/admin/AdminImportController.php:22-93](), [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php:50-104](), [classes/ObjectModel.php:10-27]()

---

## Import Process Flow

### Request Processing Sequence

The import system utilizes a hybrid architecture where Symfony forms collect parameters and files, but execution is forwarded to the legacy `AdminImportController`.

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Symfony as "ImportController"
    participant AIC as "AdminImportControllerCore"
    participant Spreadsheet as "PhpSpreadsheet"
    participant OM as "ObjectModel"
    
    Admin->>Symfony: "Upload CSV & Submit Form"
    Symfony->>AIC: "Forward Request via legacyContext"
    AIC->>Spreadsheet: "IOFactory::load($file)"
    
    loop For each row in CSV
        AIC->>AIC: "applyValidators($row)"
        Note over AIC: "getPrice(), getBoolean(), etc."
        
        alt Entity is Product
            AIC->>OM: "new Product()"
            AIC->>OM: "$product->add()"
        else Entity is Combination
            AIC->>OM: "new Combination()"
            AIC->>OM: "$combination->add()"
        end
        
        OM-->>AIC: "Success/Failure"
    end
    
    AIC-->>Symfony: "Import Results"
    Symfony-->>Admin: "Display Flash Messages"
```

**Sources**: [controllers/admin/AdminImportController.php:74-95](), [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ImportController.php:50-120]()

---

## Entity-Specific Import Configuration

### Product Import Fields

The `AdminImportController` defines available fields, required fields, and default values for each entity type.

| Field Category | Examples | Validator | Default Value |
|----------------|----------|-----------|---------------|
| Identity | `id`, `reference`, `ean13`, `upc` | None | `id`: auto-generated |
| Naming | `name`, `description`, `description_short` | `createMultiLangField` | [controllers/admin/AdminImportController.php:46-48]() |
| Pricing | `price_tex`, `price_tin`, `wholesale_price` | `getPrice` | [controllers/admin/AdminImportController.php:39-44]() |
| Status | `active`, `online_only` | `getBoolean` | [controllers/admin/AdminImportController.php:36-55]() |
| Categories | `category` | `split` | [controllers/admin/AdminImportController.php:54]() |

**Sources**: [controllers/admin/AdminImportController.php:35-60](), [classes/Product.php:27-235]()

### Combination Import Fields

Combinations (product variations) require specific mapping to parent products.

**Required Fields**: `group`, `attribute` 

**Available Fields** include:
- `id_product`: Parent product identifier [controllers/admin/AdminImportController.php:103]()
- `group`: Attribute (Name:Type:Position) [controllers/admin/AdminImportController.php:105]()
- `attribute`: Value (Value:Position) [controllers/admin/AdminImportController.php:108]()
- `quantity`: Stock level [controllers/admin/AdminImportController.php:120]()

**Sources**: [controllers/admin/AdminImportController.php:96-136]()

### Customer Import Fields

**Required Fields**: `email`, `passwd`, `lastname`, `firstname`.

**Default Values**:
- `active`: 1
- `id_shop`: Default Shop ID

**Sources**: [classes/Customer.php:158-189](), [controllers/admin/AdminImportController.php:84]()

---

## CSV Processing and Field Mapping

### CSV File Handling

PrestaShop handles CSV files with no strict line limits to accommodate large catalogs, using `PhpSpreadsheet` loaders and stream settings.

**Constants & Settings**:
- `MAX_LINE_SIZE`: `0` (Unlimited line length) [controllers/admin/AdminImportController.php:11]()
- `MAX_COLUMNS`: `6` (Displayed columns in mapping UI) [controllers/admin/AdminImportController.php:17]()
- `auto_detect_line_endings`: `1` (Ensures compatibility with Mac-generated files) [controllers/admin/AdminImportController.php:20]()

**Sources**: [controllers/admin/AdminImportController.php:9-21]()

### Field Validators

The `$validators` static array in `AdminImportController` maps CSV column keys to static methods for data cleaning:

```php
public static $validators = [
    'active' => ['AdminImportController', 'getBoolean'],
    'tax_rate' => ['AdminImportController', 'getPrice'],
    'name' => ['AdminImportController', 'createMultiLangField'],
    'category' => ['AdminImportController', 'split'],
];
```

- `getBoolean`: Normalizes boolean representations (Yes/No, 1/0, True/False) [controllers/admin/AdminImportController.php:36]().
- `getPrice`: Sanitizes currency symbols and decimal separators [controllers/admin/AdminImportController.php:37-45]().
- `createMultiLangField`: Wraps the value in an array indexed by `id_lang` for `ObjectModel` persistence [controllers/admin/AdminImportController.php:46-53]().
- `split`: Converts a string with a separator into an array [controllers/admin/AdminImportController.php:54-57]().

**Sources**: [controllers/admin/AdminImportController.php:35-60]()

---

## Multi-Language and Multi-Shop Support

### Multi-Language Field Handling

When a field is processed by `createMultiLangField`, it prepares the data for `ObjectModel::validateFieldsLang()`.

```mermaid
graph LR
    subgraph "AdminImportController"
        CSV["CSVInputText"] --> MLF["createMultiLangField()"]
        MLF --> Arr["LocalizedArray['1'=>'Text']"]
    end
    
    subgraph "ObjectModelPersistence"
        Arr --> VFL["validateFieldsLang()"]
        VFL --> GFL["getFieldsLang()"]
        GFL --> DB[(DatabaseLangTable)]
    end
```

**Sources**: [controllers/admin/AdminImportController.php:46](), [classes/ObjectModel.php:283-306]()

### Multi-Shop Import Handling

Imports respect the current Shop context. If the `id_shop` is not provided in the CSV, the system defaults to the active context or the default shop.

- `Shop::$id_shop_default_tables`: List of tables that always require a default shop association. [classes/shop/Shop.php:141]()
- `ObjectModel::$id_shop_list`: Controls which shops are impacted by the current import operation. [classes/ObjectModel.php:60]()

**Sources**: [classes/shop/Shop.php:139-182](), [classes/ObjectModel.php:49-60]()

---

## Export System

The export system is handled through `AdminController`'s list rendering engine and toolbar integration.

### Data Flow for Export

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserClicksExportButton"]
    end
    
    subgraph "CodeEntitySpace"
        Btn["renderListToolbar"]
        Process["processExport()"]
        Query["getList() SQL Execution"]
        Output["StreamCSVResponse"]
    end
    
    User --> Btn
    Btn --> Process
    Process --> Query
    Query --> Output
```

1. **Toolbar Integration**: Any controller extending `AdminController` can enable export by adding the button to the toolbar configuration array.
2. **Query Execution**: The `getList()` method retrieves data, applying any filters currently active in the UI grid.
3. **CSV Generation**: The system iterates through the query results, escapes values, and streams them directly to the browser with headers indicating a CSV download.

**Sources**: [classes/ObjectModel.php:89-91](), [classes/Category.php:136-148]()

---

## Performance and Error Handling

### Memory Management

Large imports often hit PHP resource limits. PrestaShop mitigates this via configuration overrides:
- **Execution Time**: `max_execution_time` is set to `0` (unlimited) at the start of `AdminImportController` execution. [controllers/admin/AdminImportController.php:9]()
- **Error Reporting**: Errors are collected into an array during row processing and rendered as a summary block rather than throwing fatal exceptions on the first bad record.

### Validation Layer

Before persistence, every imported entity passes through `ObjectModel::validateFields()`. This validates:
- **Data Types**: Matches fields against `TYPE_INT`, `TYPE_STRING`, `TYPE_FLOAT`, etc. [classes/ObjectModel.php:15-22]()
- **Size Constraints**: Checks against the `size` property defined in the entity's static `$definition`. [classes/Product.php:117-140]()
- **Custom Validators**: Executes registered validation methods (e.g., `isCatalogName`, `isPrice`). [classes/Category.php:114]()

**Sources**: [classes/ObjectModel.php:221-240](), [classes/Category.php:100-130]()

---

# Page: Translations and Internationalization

# Translations and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_errors.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_form.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_mails.tpl)
- [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl](admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl)
- [classes/Currency.php](classes/Currency.php)
- [classes/Hook.php](classes/Hook.php)
- [classes/Language.php](classes/Language.php)
- [classes/LocalizationPack.php](classes/LocalizationPack.php)
- [classes/Tools.php](classes/Tools.php)
- [classes/module/Module.php](classes/module/Module.php)
- [controllers/admin/AdminImportController.php](controllers/admin/AdminImportController.php)
- [controllers/admin/AdminTranslationsController.php](controllers/admin/AdminTranslationsController.php)
- [src/Adapter/Profile/Permission/QueryHandler/GetPermissionsForConfigurationHandler.php](src/Adapter/Profile/Permission/QueryHandler/GetPermissionsForConfigurationHandler.php)
- [src/Adapter/Profile/QueryHandler/GetProfileForEditingHandler.php](src/Adapter/Profile/QueryHandler/GetProfileForEditingHandler.php)
- [src/Core/Addon/Theme/ThemeExporter.php](src/Core/Addon/Theme/ThemeExporter.php)
- [src/Core/Currency/CurrencyGridDataFactory.php](src/Core/Currency/CurrencyGridDataFactory.php)
- [src/Core/Domain/Profile/QueryResult/EditableProfile.php](src/Core/Domain/Profile/QueryResult/EditableProfile.php)
- [src/Core/Form/IdentifiableObject/DataProvider/ProfileFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/ProfileFormDataProvider.php)
- [src/Core/Foundation/Filesystem/FileSystem.php](src/Core/Foundation/Filesystem/FileSystem.php)
- [src/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CurrencyGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/LanguageGridDefinitionFactory.php)
- [src/Core/Grid/Query/CurrencyQueryBuilder.php](src/Core/Grid/Query/CurrencyQueryBuilder.php)
- [src/Core/Search/Filters/CurrencyFilters.php](src/Core/Search/Filters/CurrencyFilters.php)
- [src/Core/Search/Filters/LanguageFilters.php](src/Core/Search/Filters/LanguageFilters.php)
- [src/PrestaShopBundle/Command/ExportThemeCommand.php](src/PrestaShopBundle/Command/ExportThemeCommand.php)
- [src/PrestaShopBundle/Command/UpdateEUTaxruleGroupsCommand.php](src/PrestaShopBundle/Command/UpdateEUTaxruleGroupsCommand.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ProfileController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/ProfileController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php](src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php)
- [src/PrestaShopBundle/Controller/Api/TranslationController.php](src/PrestaShopBundle/Controller/Api/TranslationController.php)
- [src/PrestaShopBundle/DependencyInjection/Compiler/PopulateTranslationProvidersPass.php](src/PrestaShopBundle/DependencyInjection/Compiler/PopulateTranslationProvidersPass.php)
- [src/PrestaShopBundle/EventListener/Admin/ImprovedB2bFeatureFlagListener.php](src/PrestaShopBundle/EventListener/Admin/ImprovedB2bFeatureFlagListener.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Profile/ProfileType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Profile/ProfileType.php)
- [src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php](src/PrestaShopBundle/Form/Admin/Improve/International/Language/LanguageType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/international/language.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/international/language.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/profile.yml](src/PrestaShopBundle/Resources/config/services/adapter/profile.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/event_subscriber.yml](src/PrestaShopBundle/Resources/config/services/bundle/event_subscriber.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/translation.yml](src/PrestaShopBundle/Resources/config/services/bundle/translation.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Backup/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Profiles/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/RequestSql/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/TrafficSeo/Meta/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Language/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/International/Tax/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/International/Tax/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/CustomerService/OrderMessage/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/CustomerService/OrderMessage/create.html.twig)
- [src/PrestaShopBundle/Service/Form/ImprovedB2bTabsToggler.php](src/PrestaShopBundle/Service/Form/ImprovedB2bTabsToggler.php)
- [src/PrestaShopBundle/Service/TranslationService.php](src/PrestaShopBundle/Service/TranslationService.php)
- [src/PrestaShopBundle/Translation/Exporter/ThemeExporter.php](src/PrestaShopBundle/Translation/Exporter/ThemeExporter.php)
- [src/PrestaShopBundle/Translation/Extractor/LegacyModuleExtractor.php](src/PrestaShopBundle/Translation/Extractor/LegacyModuleExtractor.php)
- [src/PrestaShopBundle/Translation/Extractor/LegacyModuleExtractorInterface.php](src/PrestaShopBundle/Translation/Extractor/LegacyModuleExtractorInterface.php)
- [src/PrestaShopBundle/Translation/Extractor/ThemeExtractor.php](src/PrestaShopBundle/Translation/Extractor/ThemeExtractor.php)
- [src/PrestaShopBundle/Translation/Factory/ProviderNotFoundException.php](src/PrestaShopBundle/Translation/Factory/ProviderNotFoundException.php)
- [src/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactory.php](src/PrestaShopBundle/Translation/Factory/ThemeTranslationsFactory.php)
- [src/PrestaShopBundle/Translation/Factory/TranslationsFactory.php](src/PrestaShopBundle/Translation/Factory/TranslationsFactory.php)
- [src/PrestaShopBundle/Translation/Factory/TranslationsFactoryInterface.php](src/PrestaShopBundle/Translation/Factory/TranslationsFactoryInterface.php)
- [src/PrestaShopBundle/Translation/Loader/DatabaseTranslationLoader.php](src/PrestaShopBundle/Translation/Loader/DatabaseTranslationLoader.php)
- [src/PrestaShopBundle/Translation/Loader/SqlTranslationLoader.php](src/PrestaShopBundle/Translation/Loader/SqlTranslationLoader.php)
- [src/PrestaShopBundle/Translation/Provider/AbstractProvider.php](src/PrestaShopBundle/Translation/Provider/AbstractProvider.php)
- [src/PrestaShopBundle/Translation/Provider/BackOfficeProvider.php](src/PrestaShopBundle/Translation/Provider/BackOfficeProvider.php)
- [src/PrestaShopBundle/Translation/Provider/DatabaseCatalogueInterface.php](src/PrestaShopBundle/Translation/Provider/DatabaseCatalogueInterface.php)
- [src/PrestaShopBundle/Translation/Provider/ExternalModuleLegacySystemProvider.php](src/PrestaShopBundle/Translation/Provider/ExternalModuleLegacySystemProvider.php)
- [src/PrestaShopBundle/Translation/Provider/FrontOfficeProvider.php](src/PrestaShopBundle/Translation/Provider/FrontOfficeProvider.php)
- [src/PrestaShopBundle/Translation/Provider/MailsProvider.php](src/PrestaShopBundle/Translation/Provider/MailsProvider.php)
- [src/PrestaShopBundle/Translation/Provider/ModuleProvider.php](src/PrestaShopBundle/Translation/Provider/ModuleProvider.php)
- [src/PrestaShopBundle/Translation/Provider/ModulesProvider.php](src/PrestaShopBundle/Translation/Provider/ModulesProvider.php)
- [src/PrestaShopBundle/Translation/Provider/OthersProvider.php](src/PrestaShopBundle/Translation/Provider/OthersProvider.php)
- [src/PrestaShopBundle/Translation/Provider/ProviderInterface.php](src/PrestaShopBundle/Translation/Provider/ProviderInterface.php)
- [src/PrestaShopBundle/Translation/Provider/SearchProvider.php](src/PrestaShopBundle/Translation/Provider/SearchProvider.php)
- [src/PrestaShopBundle/Translation/Provider/SearchProviderInterface.php](src/PrestaShopBundle/Translation/Provider/SearchProviderInterface.php)
- [src/PrestaShopBundle/Translation/Provider/ThemeProvider.php](src/PrestaShopBundle/Translation/Provider/ThemeProvider.php)
- [src/PrestaShopBundle/Translation/Provider/UseDefaultCatalogueInterface.php](src/PrestaShopBundle/Translation/Provider/UseDefaultCatalogueInterface.php)
- [src/PrestaShopBundle/Translation/View/TreeBuilder.php](src/PrestaShopBundle/Translation/View/TreeBuilder.php)
- [src/PrestaShopBundle/Twig/TranslationsExtension.php](src/PrestaShopBundle/Twig/TranslationsExtension.php)

</details>



This document provides a technical overview of PrestaShop's translation, localization, and internationalization (i18n) system. It explains how PrestaShop manages multi-language entities, language packs, Symfony-based translation providers/extractors, translation catalogs, and the administrative interfaces (`AdminTranslationsControllerCore` and `LanguageController`).

## Overview and Architecture

PrestaShop's internationalization architecture bridges legacy PHP array-based translation files with a modern Symfony translation stack, database persistence, and API controllers.

**Translation Architecture and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserUI["Admin Translation Interface"]
        APIClient["API Translation Client"]
    end

    subgraph "Code Entity Space"
        AdminTrans["AdminTranslationsControllerCore<br/>controllers/admin/AdminTranslationsController.php"]
        ApiTrans["TranslationController<br/>src/PrestaShopBundle/Controller/Api/TranslationController.php"]
        TransService["TranslationService<br/>src/PrestaShopBundle/Service/TranslationService.php"]
        LangModel["LanguageCore<br/>classes/Language.php"]
        LocPack["LocalizationPackCore<br/>classes/LocalizationPack.php"]
    end

    subgraph "Storage & Infrastructure"
        DbLang["ps_lang table"]
        SfTransDir["translations/{locale}/"]
        LegacyPhpTrans["translations/{iso}/"]
    end

    UserUI --> AdminTrans
    APIClient --> ApiTrans
    AdminTrans --> TransService
    ApiTrans --> TransService
    TransService --> SfTransDir
    LangModel --> DbLang
    LocPack --> LangModel
```

Sources: [controllers/admin/AdminTranslationsController.php:11-75](), [src/PrestaShopBundle/Controller/Api/TranslationController.php:32-39](), [src/PrestaShopBundle/Service/TranslationService.php:19-25](), [classes/Language.php:23-100](), [classes/LocalizationPack.php:13-14]()

## Translation File Structure and Types

PrestaShop organizes translation files into distinct categories depending on whether they target the legacy core, modules, themes, emails, or Symfony XLIFF catalogs.

**Translation File Organization Map**

```mermaid
graph TD
    subgraph "Code Entity Space"
        AdminTransCtrl["AdminTranslationsControllerCore"]
        TransSvc["TranslationService"]
        ApiCtrl["TranslationController"]
    end

    subgraph "Filesystem Storage Space"
        LegacyCore["translations/{iso_code}/<br/>(Admin.php, errors.php, pdf.php)"]
        LegacyMod["modules/{module}/{iso_code}.php"]
        LegacyTheme["themes/{theme}/lang/{iso_code}.php"]
        SfXlf["translations/{locale}/*.xlf"]
        MailFiles["mails/{iso_code}/"]
    end

    AdminTransCtrl --> LegacyCore
    AdminTransCtrl --> LegacyMod
    AdminTransCtrl --> LegacyTheme
    TransSvc --> SfXlf
    ApiCtrl --> TransSvc
    AdminTransCtrl --> MailFiles
```

Sources: [controllers/admin/AdminTranslationsController.php:52-59](), [src/PrestaShopBundle/Service/TranslationService.php:70-90](), [classes/Language.php:40-44]()

### Translation File Types and Formats

| Type | Path / Location | Format | Description |
|------|-----------------|--------|-------------|
| Core Legacy | `translations/{iso_code}/` | PHP Array | Legacy back office, error, and PDF strings |
| Symfony Catalogs | `translations/{locale}/*.xlf` | XLIFF (XML) | Modern Symfony domain translation files |
| Module Legacy | `modules/{module}/{iso_code}.php` | PHP Array | Legacy module translations |
| Theme Translations | `themes/{theme}/lang/{iso_code}.php` | PHP Array | Theme specific override strings |
| Email Templates | `mails/{iso_code}/` | HTML / TXT | Multilingual transactional email templates |

Sources: [controllers/admin/AdminTranslationsController.php:52-59](), [classes/Language.php:40-44]()

## Language Management and Language Packs

Languages are managed via the `LanguageCore` model (extending `ObjectModel`) mapped to the `lang` table, and controlled via Symfony controllers like `LanguageController` [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php:40-44]().

**Language Management Data Flow**

```mermaid
graph TD
    subgraph "Code Entity Space"
        LangCtrl["LanguageController<br/>src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php"]
        LangModel["LanguageCore<br/>classes/Language.php"]
        FormHandler["language_form_handler"]
    end

    subgraph "Database & Remote"
        DbLang["ps_lang table"]
        RemoteRepo["i18n.prestashop-project.org"]
    end

    LangCtrl --> FormHandler
    FormHandler --> LangModel
    LangModel --> DbLang
    LangModel --> RemoteRepo
```

Sources: [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php:40-113](), [classes/Language.php:23-100]()

### Language Database Schema

The `lang` table structure defined in `LanguageCore::$definition` contains the following fields:

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `id_lang` | int | primary | Language identifier |
| `name` | string | `isGenericName` | Human-readable language name |
| `iso_code` | string | `isLanguageIsoCode` | 2-letter ISO code (e.g. `en`) |
| `locale` | string | `isLocale` | 5-letter locale code (e.g. `en-US`) |
| `language_code` | string | `isLanguageCode` | Language code for CLDR integration |
| `date_format_lite` | string | `isPhpDateFormat` | Short date formatting mask |
| `date_format_full` | string | `isPhpDateFormat` | Full date/time formatting mask |
| `active` | bool | `isBool` | Activation status |
| `is_rtl` | bool | `isBool` | Right-to-left layout flag |

Sources: [classes/Language.php:87-100]()

### Remote Language and Email Packs

PrestaShop downloads translation and email packs directly from the official i18n repository using URLs defined as constants in `LanguageCore`:

- Symfony Language Pack URL: `https://i18n.prestashop-project.org/translations/%version%/%locale%/%locale%.zip` [classes/Language.php:26-26]()
- Emails Language Pack URL: `https://i18n.prestashop-project.org/mails/%version%/%locale%/%locale%.zip` [classes/Language.php:27-27]()

Sources: [classes/Language.php:25-34]()

## AdminTranslationsController and Translation Service

The backend admin controller `AdminTranslationsControllerCore` manages legacy translation editing views, while `TranslationService` and `TranslationController` handle modern Symfony domain catalogs and AJAX requests.

**Translation Controller Interaction Flow**

```mermaid
graph TB
    subgraph "Code Entity Space"
        AdminTrans["AdminTranslationsControllerCore<br/>controllers/admin/AdminTranslationsController.php"]
        ApiTransCtrl["TranslationController<br/>src/PrestaShopBundle/Controller/Api/TranslationController.php"]
        TransSvc["TranslationService<br/>src/PrestaShopBundle/Service/TranslationService.php"]
    end

    AdminTrans --> InitForm["initForm() / initMain()"]
    ApiTransCtrl --> ListDomain["listDomainTranslationAction()"]
    ApiTransCtrl --> ListTree["listTreeAction()"]
    ApiTransCtrl --> TransEdit["translationEditAction()"]
    
    ListDomain --> TransSvc
    ListTree --> TransSvc
    TransEdit --> TransSvc
    
    TransSvc --> DomainCat["getDomainCatalogue()"]
    TransSvc --> SaveMsg["saveTranslationMessage()"]
```

Sources: [controllers/admin/AdminTranslationsController.php:11-144](), [src/PrestaShopBundle/Controller/Api/TranslationController.php:32-164](), [src/PrestaShopBundle/Service/TranslationService.php:182-221]()

## Localization Packs and Currency Integration

Localization packs are imported via `LocalizationPackCore`, which parses XML definitions to set up states, taxes, currencies, configurations, modules, and default languages [classes/LocalizationPack.php:13-109](). Currency formatting and conversion rates are handled by `CurrencyCore`, which integrates with CLDR locale repositories [classes/Currency.php:8-171]().

Sources: [classes/LocalizationPack.php:13-109](), [classes/Currency.php:8-171]()

Sources: [classes/Tools.php](), [classes/module/Module.php](), [controllers/admin/AdminImportController.php](), [controllers/admin/AdminTranslationsController.php](), [classes/Language.php](), [classes/Hook.php](), [classes/Currency.php](), [classes/LocalizationPack.php](), [src/PrestaShopBundle/Controller/Admin/Improve/International/LanguageController.php](), [src/PrestaShopBundle/Controller/Api/TranslationController.php](), [src/PrestaShopBundle/Service/TranslationService.php](), [admin-dev/themes/default/template/controllers/translations/helpers/view/translation_modules.tpl]()

---

# Page: Access Control and Security

# Access Control and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/access/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/access/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/list/list_header.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/list/list_header.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/options/options.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/options/options.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/message.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/message.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/modal.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/modal.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/timeline_item.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/timeline_item.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/helpers/view/view.tpl](admin-dev/themes/default/template/controllers/customer_threads/helpers/view/view.tpl)
- [admin-dev/themes/default/template/controllers/customer_threads/message.tpl](admin-dev/themes/default/template/controllers/customer_threads/message.tpl)
- [admin-dev/themes/default/template/controllers/return/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/return/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/shop/helpers/form/form.tpl](admin-dev/themes/default/template/controllers/shop/helpers/form/form.tpl)
- [admin-dev/themes/default/template/controllers/shop/helpers/list/list_action_delete.tpl](admin-dev/themes/default/template/controllers/shop/helpers/list/list_action_delete.tpl)
- [classes/Context.php](classes/Context.php)
- [classes/Cookie.php](classes/Cookie.php)
- [classes/CustomerSession.php](classes/CustomerSession.php)
- [classes/EmployeeSession.php](classes/EmployeeSession.php)
- [classes/Mail.php](classes/Mail.php)
- [classes/PrestaShopLogger.php](classes/PrestaShopLogger.php)
- [classes/Smarty/SmartyLazyRegister.php](classes/Smarty/SmartyLazyRegister.php)
- [classes/Translate.php](classes/Translate.php)
- [classes/order/OrderMessage.php](classes/order/OrderMessage.php)
- [classes/order/OrderReturn.php](classes/order/OrderReturn.php)
- [classes/order/OrderReturnState.php](classes/order/OrderReturnState.php)
- [classes/order/OrderState.php](classes/order/OrderState.php)
- [config/config.inc.php](config/config.inc.php)
- [config/defines.inc.php](config/defines.inc.php)
- [config/defines_uri.inc.php](config/defines_uri.inc.php)
- [config/smarty.config.inc.php](config/smarty.config.inc.php)
- [config/smartyadmin.config.inc.php](config/smartyadmin.config.inc.php)
- [config/smartyfront.config.inc.php](config/smartyfront.config.inc.php)
- [controllers/admin/AdminAccessController.php](controllers/admin/AdminAccessController.php)
- [controllers/admin/AdminCustomerThreadsController.php](controllers/admin/AdminCustomerThreadsController.php)
- [controllers/admin/AdminPdfController.php](controllers/admin/AdminPdfController.php)
- [controllers/admin/AdminReturnController.php](controllers/admin/AdminReturnController.php)
- [controllers/front/ContactController.php](controllers/front/ContactController.php)
- [install-dev/data/xml/configuration.xml](install-dev/data/xml/configuration.xml)
- [src/Adapter/Database.php](src/Adapter/Database.php)
- [src/Adapter/HookManager.php](src/Adapter/HookManager.php)
- [src/Adapter/LegacyLogger.php](src/Adapter/LegacyLogger.php)
- [src/Adapter/Profile/Employee/CommandHandler/AddEmployeeHandler.php](src/Adapter/Profile/Employee/CommandHandler/AddEmployeeHandler.php)
- [src/Adapter/Profile/Employee/CommandHandler/EditEmployeeHandler.php](src/Adapter/Profile/Employee/CommandHandler/EditEmployeeHandler.php)
- [src/Adapter/Profile/Employee/QueryHandler/GetEmployeeForEditingHandler.php](src/Adapter/Profile/Employee/QueryHandler/GetEmployeeForEditingHandler.php)
- [src/Core/Domain/Employee/Command/AddEmployeeCommand.php](src/Core/Domain/Employee/Command/AddEmployeeCommand.php)
- [src/Core/Domain/Employee/Command/EditEmployeeCommand.php](src/Core/Domain/Employee/Command/EditEmployeeCommand.php)
- [src/Core/Domain/Employee/CommandHandler/EditEmployeeHandlerInterface.php](src/Core/Domain/Employee/CommandHandler/EditEmployeeHandlerInterface.php)
- [src/Core/Domain/Employee/QueryResult/EditableEmployee.php](src/Core/Domain/Employee/QueryResult/EditableEmployee.php)
- [src/Core/Domain/Order/QueryResult/OrderSourceForViewing.php](src/Core/Domain/Order/QueryResult/OrderSourceForViewing.php)
- [src/Core/Domain/Order/QueryResult/OrderSourcesForViewing.php](src/Core/Domain/Order/QueryResult/OrderSourcesForViewing.php)
- [src/Core/Form/IdentifiableObject/DataHandler/EmployeeFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/EmployeeFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/EmployeeFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/EmployeeFormDataProvider.php)
- [src/Core/Grid/Data/Factory/LogDataFactory.php](src/Core/Grid/Data/Factory/LogDataFactory.php)
- [src/Core/Grid/Data/Factory/ProfileGridDataFactoryDecorator.php](src/Core/Grid/Data/Factory/ProfileGridDataFactoryDecorator.php)
- [src/Core/Grid/Definition/Factory/EmployeeGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/EmployeeGridDefinitionFactory.php)
- [src/Core/Grid/Query/LogQueryBuilder.php](src/Core/Grid/Query/LogQueryBuilder.php)
- [src/Core/Session/SessionInterface.php](src/Core/Session/SessionInterface.php)
- [src/Core/Util/DateTime/DateTime.php](src/Core/Util/DateTime/DateTime.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/EmployeeController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/EmployeeController.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Employee/EmployeeType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/Employee/EmployeeType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/employee.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/employee.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/profiles.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/advanced_parameters/profiles.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/employee.yml](src/PrestaShopBundle/Resources/config/services/adapter/employee.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/bulk_action.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/bulk_action.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/date_time.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/date_time.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/employee_name_with_avatar.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/Grid/Columns/Content/employee_name_with_avatar.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/Blocks/form.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/Blocks/form.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/create.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/create.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/edit.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/edit.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/Employee/index.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/sources.html.twig](src/PrestaShopBundle/Resources/views/Admin/Sell/Order/Order/Blocks/View/sources.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/form_div_layout.html.twig](src/PrestaShopBundle/Resources/views/Admin/TwigTemplateForm/form_div_layout.html.twig)
- [src/PrestaShopBundle/Service/Log/LogHandler.php](src/PrestaShopBundle/Service/Log/LogHandler.php)
- [tests/Unit/Classes/MailSmtpTlsTest.php](tests/Unit/Classes/MailSmtpTlsTest.php)
- [tests/Unit/Core/Util/DateTime/DateTimeTest.php](tests/Unit/Core/Util/DateTime/DateTimeTest.php)

</details>



## Purpose and Scope

This document details PrestaShop's access control and security architecture. It covers administrative user management (employees and profiles), backend permission matrices, front-office customer group restrictions, session/cookie lifecycle management, and overarching security mechanisms such as audit logging, transport encryption, and attribute-based access control.

Sources: [classes/Context.php:33-60](), [classes/Cookie.php:1-30]()

---

## Employee Access Control System

### Architecture and Data Flow

The employee security model bridges modern Symfony security attributes with legacy PrestaShop profile management and database access tables.

```mermaid
graph TB
    subgraph "Authentication & Context"
        EC["EmployeeController"]
        ALC["AdminLoginController"]
        Ctx["Context::getContext()->employee"]
    end
    
    subgraph "Permission Logic"
        AS["AdminSecurityAttribute"]
        AC["AdminAccessController"]
        EAC["EmployeeFormAccessChecker"]
    end
    
    subgraph "Data Persistence"
        DB_Emp["ps_employee"]
        DB_Prof["ps_profile"]
        DB_Acc["ps_access"]
    end
    
    EC --> AS
    AS --> Ctx
    Ctx --> DB_Emp
    DB_Emp --> DB_Prof
    DB_Prof --> DB_Acc
    AC --> DB_Acc
    EAC --> DB_Acc
```

Sources: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/EmployeeController.php:55-85](), [controllers/admin/AdminAccessController.php:14-33](), [src/Adapter/Employee/EmployeeFormAccessChecker.php:35-50]()

### Employee Management

The `Employee` entity represents administrative users. Management is handled via the `EmployeeController` using the CQRS pattern.

#### Key Operations
- **Listing**: Handled by `indexAction`, utilizing `EmployeeGridDefinitionFactory`.
- **Status Toggling**: Uses `ToggleEmployeeStatusCommand` to enable or disable accounts.
- **Persistence**: Managed by `EmployeeFormDataHandler`, which handles `AddEmployeeCommand` and `EditEmployeeCommand`.

#### Security Constraints
The `EmployeeFormAccessChecker` ensures that employees cannot modify their own profile or status if they are the last active administrator.

Sources: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/EmployeeController.php:121-135](), [src/Core/Employee/Access/EmployeeFormAccessCheckerInterface.php:25-35]()

### Profile and Permission Matrix

Permissions are stored in the `ps_access` table, mapping a `Profile` to a `Tab` (Admin Page) across four standard CRUD actions.

| Permission | Description | Code Entity |
| :--- | :--- | :--- |
| **View** | Ability to see the page/grid | `view` column in `ps_access` |
| **Add** | Ability to create new records | `add` column in `ps_access` |
| **Edit** | Ability to modify records | `edit` column in `ps_access` |
| **Delete** | Ability to remove records | `delete` column in `ps_access` |

The `AdminAccessController` provides an interface for managing these permissions.

Sources: [controllers/admin/AdminAccessController.php:81-95](), [controllers/admin/AdminAccessController.php:131-154]()

---

## Customer Group Access Control

### Group Model

The `Group` class manages sets of customers to apply global business rules.

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Price Display** | Tax Included vs. Tax Excluded | `price_display_method` [classes/Group.php:147-159]() |
| **Global Reduction** | Percentage discount for all products | `reduction` [classes/Group.php:128-138]() |
| **Visibility** | Hide/Show prices for specific groups | `show_prices` [classes/Group.php:19-20]() |

Sources: [classes/Group.php:31-45](), [controllers/admin/AdminGroupsController.php:39-70]()

### Group-Based Restrictions

Customer groups restrict access to three main areas:
1. **Categories**: Controlled via `ps_category_group`.
2. **Modules**: Managed via `ps_module_group`.
3. **Price Rules**: Specific prices can be targeted to specific groups.

The `AdminGroupsController` manages these associations. Core system groups like `PS_UNIDENTIFIED_GROUP`, `PS_GUEST_GROUP`, and `PS_CUSTOMER_GROUP` cannot be deleted.

Sources: [controllers/admin/AdminGroupsController.php:85-113](), [classes/Group.php:95-116]()

---

## Session Management and Cookie Security

### Cookie Architecture

PrestaShop utilizes a custom `CookieCore` class (`classes/Cookie.php`) to manage user states, storing encrypted data within browser cookies. 

```mermaid
graph TB
    subgraph "Request Handling"
        Req["Incoming Request"]
        CFG["config.inc.php"]
        Ctx["ContextCore"]
    end
    
    subgraph "Session & Cookie Classes"
        Cookie["CookieCore"]
        Enc["PhpEncryption"]
    end
    
    subgraph "Storage"
        Browser["Browser Cookie Storage"]
    end
    
    Req --> CFG
    CFG --> Ctx
    Ctx --> Cookie
    Cookie --> Enc
    Cookie --> Browser
```

Sources: [config/config.inc.php:156-172](), [classes/Cookie.php:26-117](), [classes/Context.php:44-48]()

### Session Lifetimes and Configuration

Cookie lifetimes are split between the back office and front office, initialized during bootstrap execution:
- **Back Office Lifetime**: Controlled by configuration parameter `PS_COOKIE_LIFETIME_BO` [config/config.inc.php:157-157]().
- **Front Office Lifetime**: Controlled by configuration parameter `PS_COOKIE_LIFETIME_FO` [config/config.inc.php:157-157]().
- **Security Flags**: Cookies enforce `Secure` flags when `PS_SSL_ENABLED` is active, and respect `SameSite` settings retrieved via `Configuration::get('PS_COOKIE_SAMESITE')` [classes/Cookie.php:102-114]().
- **Encryption**: Cookies are encrypted using `PhpEncryption` instantiated with a secure key (`_NEW_COOKIE_KEY_` or standalone cryptographic keys) [classes/Cookie.php:107-112]().

Sources: [config/config.inc.php:156-164](), [classes/Cookie.php:90-115]()

---

## Security Mechanisms

### Logging and Auditing

The `PrestaShopLogger` tracks system events, errors, and security-related actions.

```mermaid
sequenceDiagram
    participant App as ApplicationCode
    participant Log as PrestaShopLogger
    participant DB as ps_logTable
    participant Mail as MailService
    
    App->>Log: addLog(message, severity, ...)
    Log->>Log: Check PS_MIN_LOGGER_LEVEL_IN_DB
    Log->>DB: INSERT INTO ps_log
    
    alt Severity >= PS_LOGS_BY_EMAIL
        Log->>Mail: sendByMail(log_entry)
        Mail-->>Admin: AlertEmail
    end
```

Sources: [classes/PrestaShopLogger.php:129-179](), [classes/PrestaShopLogger.php:96-115]()

### Secure Communication

- **Mailing**: The `Mail` class handles secure email delivery using Symfony Mailer components. It supports SMTP with encryption options (`PS_MAIL_SMTP_ENCRYPTION`) and DKIM signing (`DkimSigner`) [classes/Mail.php:7-13](), [classes/Mail.php:199-218]().
- **Customer Threads**: Communication between employees and customers is managed via `AdminCustomerThreadsController`, which enforces administrative access validation on message threads [controllers/admin/AdminCustomerThreadsController.php:10-15]().

Sources: [classes/Mail.php:7-15](), [controllers/admin/AdminCustomerThreadsController.php:10-20]()

### Administrative Security Attributes

Modern Symfony controllers use the `#[AdminSecurity]` attribute to enforce permissions at the routing level.

```php
// Example structure from EmployeeController
#[AdminSecurity("is_granted('read', request.get('_legacy_controller'))")]
public function indexAction(...)
```

This ensures that legacy controller checks are bridged into the Symfony security voter ecosystem during backend execution.

Sources: [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/EmployeeController.php:55-60]()

---

# Page: Module Positions and Hook Management

# Module Positions and Hook Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/default/template/controllers/modules_positions/form.tpl](admin-dev/themes/default/template/controllers/modules_positions/form.tpl)
- [admin-dev/themes/default/template/controllers/modules_positions/index.php](admin-dev/themes/default/template/controllers/modules_positions/index.php)
- [admin-dev/themes/new-theme/js/components/module-card.ts](admin-dev/themes/new-theme/js/components/module-card.ts)
- [admin-dev/themes/new-theme/js/pages/module/controller.js](admin-dev/themes/new-theme/js/pages/module/controller.js)
- [admin-dev/themes/new-theme/scss/components/_modulescards.scss](admin-dev/themes/new-theme/scss/components/_modulescards.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_alert.scss](admin-dev/themes/new-theme/scss/components/_ps_alert.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_dropdown.scss](admin-dev/themes/new-theme/scss/components/_ps_dropdown.scss)
- [admin-dev/themes/new-theme/scss/components/_ps_number.scss](admin-dev/themes/new-theme/scss/components/_ps_number.scss)
- [admin-dev/themes/new-theme/scss/mixins/_cards.scss](admin-dev/themes/new-theme/scss/mixins/_cards.scss)
- [admin-dev/themes/new-theme/scss/mixins/_hover.scss](admin-dev/themes/new-theme/scss/mixins/_hover.scss)
- [admin-dev/themes/new-theme/scss/mixins/_stars.scss](admin-dev/themes/new-theme/scss/mixins/_stars.scss)
- [admin-dev/themes/new-theme/scss/pages/_modules.scss](admin-dev/themes/new-theme/scss/pages/_modules.scss)
- [controllers/admin/AdminModulesPositionsController.php](controllers/admin/AdminModulesPositionsController.php)
- [install-dev/data/xml/hook.xml](install-dev/data/xml/hook.xml)
- [install-dev/data/xml/hook_alias.xml](install-dev/data/xml/hook_alias.xml)
- [js/admin/modules-position.js](js/admin/modules-position.js)
- [src/Adapter/Module/AdminModuleDataProvider.php](src/Adapter/Module/AdminModuleDataProvider.php)
- [src/Adapter/Module/Module.php](src/Adapter/Module/Module.php)
- [src/Adapter/Module/ModuleDataProvider.php](src/Adapter/Module/ModuleDataProvider.php)
- [src/Core/Addon/Module/ModuleManagerBuilder.php](src/Core/Addon/Module/ModuleManagerBuilder.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php](src/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/ModuleController.php](src/PrestaShopBundle/Controller/Admin/Improve/ModuleController.php)
- [src/PrestaShopBundle/Controller/Api/Improve/Design/PositionsController.php](src/PrestaShopBundle/Controller/Api/Improve/Design/PositionsController.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/design/positions.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/design/positions.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/modules/_modules.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/modules/_modules.yml)
- [src/PrestaShopBundle/Resources/config/services.yml](src/PrestaShopBundle/Resources/config/services.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Common/HelpBox/helpbox.html.twig](src/PrestaShopBundle/Resources/views/Admin/Common/HelpBox/helpbox.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Improve/Design/positions.html.twig](src/PrestaShopBundle/Resources/views/Admin/Improve/Design/positions.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_button.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_button.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_menu.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/action_menu.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/card_list.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/card_list.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_bulk.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_bulk.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories_catalog.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_categories_catalog.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_status.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/dropdown_status.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_configure.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_configure.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_update.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/grid_notification_update.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/Includes/menu_top.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/Includes/menu_top.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/common.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/common.html.twig)
- [src/PrestaShopBundle/Resources/views/Admin/Module/manage.html.twig](src/PrestaShopBundle/Resources/views/Admin/Module/manage.html.twig)
- [src/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProvider.php](src/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProvider.php)
- [tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProviderTest.php](tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/CategoriesProviderTest.php)
- [tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/fixtures/categories.yml](tests/Unit/PrestaShopBundle/Service/DataProvider/Admin/fixtures/categories.yml)

</details>



## Purpose and Scope

This document describes the legacy `AdminModulesPositionsControllerCore` [controllers/admin/AdminModulesPositionsController.php:6-7](), the modern Symfony `PositionsController`, and the associated systems for managing hook-to-module assignments (transplanting), control of module execution order (positions), and exception definitions where modules should not display.

---

## Controller Architecture: Legacy and Symfony

PrestaShop handles position and hook management through both the legacy `AdminModulesPositionsController` and modern Symfony controllers (`PrestaShopBundle\Controller\Admin\Improve\Design\PositionsController` and its API counterpart `PrestaShopBundle\Controller\Api\Improve\Design\PositionsController`).

Title: Controller Architecture and Routing

```mermaid
graph TB
    subgraph "Legacy Controllers"
        AdminModulesPositionsController["AdminModulesPositionsControllerCore\ncontrollers/admin/AdminModulesPositionsController.php"]
    end

    subgraph "Symfony Controllers"
        SymfonyPositionsController["PositionsController\nsrc/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php"]
        ApiPositionsController["PositionsController\nsrc/PrestaShopBundle/Controller/Api/Improve/Design/PositionsController.php"]
    end

    subgraph "Core Adapters and Models"
        ModuleAdapter["Module\nsrc/Adapter/Module/Module.php"]
        HookModel["Hook\nclasses/Hook.php"]
    end

    AdminModulesPositionsController -->|"Calls legacy methods"| ModuleAdapter
    AdminModulesPositionsController -->|"Instantiates"| HookModel
    SymfonyPositionsController -->|"Renders UI"| ApiPositionsController
```

Sources: [controllers/admin/AdminModulesPositionsController.php:6-7](), [src/PrestaShopBundle/Controller/Admin/Improve/Design/PositionsController.php]()

---

## Hook-to-Module Assignment (Transplanting)

Transplanting registers a module to a hook so it can execute during hook triggers.

### Adding a Module to a Hook

Title: Transplanting Sequence

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant Ctrl as "AdminModulesPositionsControllerCore\ncontrollers/admin/AdminModulesPositionsController.php"
    participant Mod as "Module\nsrc/Adapter/Module/Module.php"
    participant Hook as "Hook\nclasses/Hook.php"
    participant DB as "Db\nclasses/db/Db.php"

    Admin->>Ctrl: submitAddToHook(id_module, id_hook, exceptions)
    Ctrl->>Mod: Module::getInstanceById(id_module)
    Ctrl->>Hook: new Hook(id_hook)
    Ctrl->>DB: Hook::getModulesFromHook(id_hook, id_module)
    alt Module already hooked
        Ctrl-->>Admin: Error: Already transplanted
    else Not hooked
        Ctrl->>Mod: isHookableOn(hook->name)
        Ctrl->>Mod: registerHook(hook->name, shop_list)
        Mod->>DB: INSERT INTO ps_hook_module
        Ctrl->>Mod: registerExceptions(id_hook, exceptions, shop_list)
        Mod->>DB: INSERT INTO ps_hook_module_exceptions
        Ctrl-->>Admin: Redirect with conf=16
    end
```

Sources: [controllers/admin/AdminModulesPositionsController.php:38-96]()

### Editing and Removing Hook Assignments

Administrators can update an existing graft or unhook modules:
- **Edit Graft (`submitEditGraft`)**: Updates hook registration by registering the new hook [controllers/admin/AdminModulesPositionsController.php:114-116]() and unregistering the old hook and exceptions [controllers/admin/AdminModulesPositionsController.php:118-121]().
- **Unhooking (`deleteGraft` / bulk `unhookform`)**: Removes module-to-hook linkage from `ps_hook_module`.

Sources: [controllers/admin/AdminModulesPositionsController.php:97-234]()

---

## Module Position Management

Within each hook, modules execute sequentially based on the `position` column.

Title: Position Update Flow

```mermaid
graph TB
    subgraph "Entrypoints"
        GetReq["GET changePosition\ncontrollers/admin/AdminModulesPositionsController.php"]
        AjaxReq["AJAX ajaxProcessUpdatePositions\ncontrollers/admin/AdminModulesPositionsController.php"]
    end

    subgraph "Model Execution"
        ModClass["Module\nsrc/Adapter/Module/Module.php"]
        UpdatePos["Module::updatePosition()\nclasses/Module/Module.php"]
    end

    GetReq -->|"id_module, id_hook, direction"| UpdatePos
    AjaxReq -->|"reorder payload"| UpdatePos
    UpdatePos -->|"Updates database order"| ModClass
```

Sources: [controllers/admin/AdminModulesPositionsController.php:38-45](), [controllers/admin/AdminModulesPositionsController.php:406-425]()

---

## Exception Management

Exceptions define controller names where a hooked module is suppressed.

1. Administrator enters comma-separated controller names in the form text field [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:76-94]().
2. The controller validates each exception using `Validate::isFileName()` [controllers/admin/AdminModulesPositionsController.php:82-84]().
3. `registerExceptions()` persists the exceptions to database tables.

Sources: [controllers/admin/AdminModulesPositionsController.php:74-89](), [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:76-94]()

---

## User Interface Components and JavaScript

The user interface relies on Twig templates, legacy Smarty templates, and Select2-enhanced dropdowns.

- **Form Template**: Rendered via `admin-dev/themes/default/template/controllers/modules_positions/form.tpl` containing the module select [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:37-49](), hook select [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:50-75](), and exception fields [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:76-94]().
- **JavaScript Synchronization**: `js/admin/modules-position.js` manages filtering and dynamic updates, while `position_exception_textchange` synchronizes text inputs with multi-select lists [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:111-131]().

Sources: [admin-dev/themes/default/template/controllers/modules_positions/form.tpl:28-144](), [js/admin/modules-position.js]()

---

# Page: Admin API and OAuth2

# Admin API and OAuth2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/Component/AdminAPI/CONTEXT.md](.ai/Component/AdminAPI/CONTEXT.md)
- [.ai/Component/ExtraProperty/CONTEXT.md](.ai/Component/ExtraProperty/CONTEXT.md)
- [app/config/admin-api/services.yml](app/config/admin-api/services.yml)
- [src/Core/ExtraProperty/Api/ExtraPropertyApiListRecordCollector.php](src/Core/ExtraProperty/Api/ExtraPropertyApiListRecordCollector.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyDefinition.php](src/Core/ExtraProperty/Definition/ExtraPropertyDefinition.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyDefinitionRepository.php](src/Core/ExtraProperty/Definition/ExtraPropertyDefinitionRepository.php)
- [src/Core/ExtraProperty/Definition/ExtraPropertyRegistry.php](src/Core/ExtraProperty/Definition/ExtraPropertyRegistry.php)
- [src/Core/ExtraProperty/Form/ExtraPropertiesFormBuilderModifier.php](src/Core/ExtraProperty/Form/ExtraPropertiesFormBuilderModifier.php)
- [src/Core/ExtraProperty/Form/ExtraPropertiesFormDataPersister.php](src/Core/ExtraProperty/Form/ExtraPropertiesFormDataPersister.php)
- [src/Core/ExtraProperty/Grid/ExtraPropertiesGridDefinitionModifier.php](src/Core/ExtraProperty/Grid/ExtraPropertiesGridDefinitionModifier.php)
- [src/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifier.php](src/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifier.php)
- [src/Core/ExtraProperty/Schema/ExtraPropertySchemaManager.php](src/Core/ExtraProperty/Schema/ExtraPropertySchemaManager.php)
- [src/Core/ExtraProperty/Value/ExtraPropertiesBag.php](src/Core/ExtraProperty/Value/ExtraPropertiesBag.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyReader.php](src/Core/ExtraProperty/Value/ExtraPropertyReader.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyReaderInterface.php](src/Core/ExtraProperty/Value/ExtraPropertyReaderInterface.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyWriter.php](src/Core/ExtraProperty/Value/ExtraPropertyWriter.php)
- [src/Core/ExtraProperty/Value/ExtraPropertyWriterInterface.php](src/Core/ExtraProperty/Value/ExtraPropertyWriterInterface.php)
- [src/Core/Util/DateTime/DateImmutable.php](src/Core/Util/DateTime/DateImmutable.php)
- [src/PrestaShopBundle/ApiPlatform/Exception/CQRSQueryNotFoundException.php](src/PrestaShopBundle/ApiPlatform/Exception/CQRSQueryNotFoundException.php)
- [src/PrestaShopBundle/ApiPlatform/Normalizer/CQRSApiNormalizer.php](src/PrestaShopBundle/ApiPlatform/Normalizer/CQRSApiNormalizer.php)
- [src/PrestaShopBundle/ApiPlatform/Normalizer/DateImmutableNormalizer.php](src/PrestaShopBundle/ApiPlatform/Normalizer/DateImmutableNormalizer.php)
- [src/PrestaShopBundle/ApiPlatform/Normalizer/DecimalNumberNormalizer.php](src/PrestaShopBundle/ApiPlatform/Normalizer/DecimalNumberNormalizer.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/ApiPropertyOpenApiContextAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/ApiPropertyOpenApiContextAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/CommandMappingAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/CommandMappingAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/CommandRequiredPropertiesAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/CommandRequiredPropertiesAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/DatePropertyAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/DatePropertyAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/LocalizedValueAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/LocalizedValueAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/MultiParameterSetterAdapter.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/MultiParameterSetterAdapter.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/OpenApiSchemaAdapterInterface.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/OpenApiSchemaAdapterInterface.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/SchemaAdapterChain.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/SchemaAdapterChain.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/SchemaSynchronizer.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Adapter/SchemaSynchronizer.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/Factory/CQRSOpenApiFactory.php](src/PrestaShopBundle/ApiPlatform/OpenApi/Factory/CQRSOpenApiFactory.php)
- [src/PrestaShopBundle/ApiPlatform/OpenApi/FileUploadRequestBodyBuilder.php](src/PrestaShopBundle/ApiPlatform/OpenApi/FileUploadRequestBodyBuilder.php)
- [src/PrestaShopBundle/ApiPlatform/Processor/CommandProcessor.php](src/PrestaShopBundle/ApiPlatform/Processor/CommandProcessor.php)
- [src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php](src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php)
- [src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php](src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php)
- [src/PrestaShopBundle/ApiPlatform/QueryResultSerializerTrait.php](src/PrestaShopBundle/ApiPlatform/QueryResultSerializerTrait.php)
- [src/PrestaShopBundle/ApiPlatform/Serializer/CQRSApiSerializer.php](src/PrestaShopBundle/ApiPlatform/Serializer/CQRSApiSerializer.php)
- [src/PrestaShopBundle/ApiPlatform/Serializer/DecimalNumberTypeExtractor.php](src/PrestaShopBundle/ApiPlatform/Serializer/DecimalNumberTypeExtractor.php)
- [src/PrestaShopBundle/ApiPlatform/Serializer/ScalarFirstUnionTypeExtractor.php](src/PrestaShopBundle/ApiPlatform/Serializer/ScalarFirstUnionTypeExtractor.php)
- [src/PrestaShopBundle/ApiPlatform/Validator/CQRSApiValidator.php](src/PrestaShopBundle/ApiPlatform/Validator/CQRSApiValidator.php)
- [src/PrestaShopBundle/ApiPlatform/Validator/CQRSApiValidatorInterface.php](src/PrestaShopBundle/ApiPlatform/Validator/CQRSApiValidatorInterface.php)
- [src/PrestaShopBundle/ApiPlatform/Validator/ExtraPropertyCQRSApiValidator.php](src/PrestaShopBundle/ApiPlatform/Validator/ExtraPropertyCQRSApiValidator.php)
- [src/PrestaShopBundle/Controller/Admin/CommonController.php](src/PrestaShopBundle/Controller/Admin/CommonController.php)
- [src/PrestaShopBundle/EventListener/API/ExtraPropertyApiSubscriber.php](src/PrestaShopBundle/EventListener/API/ExtraPropertyApiSubscriber.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/_common.yml](src/PrestaShopBundle/Resources/config/routing/admin/_common.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/api_platform.yml](src/PrestaShopBundle/Resources/config/services/bundle/api_platform.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/open_api.yml](src/PrestaShopBundle/Resources/config/services/bundle/open_api.yml)
- [src/PrestaShopBundle/Resources/config/services/bundle/services.yml](src/PrestaShopBundle/Resources/config/services/bundle/services.yml)
- [src/PrestaShopBundle/Resources/config/services/core/grid/grid_extra_properties.yml](src/PrestaShopBundle/Resources/config/services/core/grid/grid_extra_properties.yml)
- [src/PrestaShopBundle/Resources/config/services/extra_property/backend.yml](src/PrestaShopBundle/Resources/config/services/extra_property/backend.yml)
- [src/PrestaShopBundle/Resources/config/services/extra_property/common.yml](src/PrestaShopBundle/Resources/config/services/extra_property/common.yml)
- [tests/Integration/Adapter/Cart/CartVoucherSummaryTest.php](tests/Integration/Adapter/Cart/CartVoucherSummaryTest.php)
- [tests/Integration/ApiPlatform/EndPoint/ExtraPropertyEndpointTest.php](tests/Integration/ApiPlatform/EndPoint/ExtraPropertyEndpointTest.php)
- [tests/Integration/ApiPlatform/Serializer/CQRSApiSerializerTest.php](tests/Integration/ApiPlatform/Serializer/CQRSApiSerializerTest.php)
- [tests/Integration/Core/ExtraProperty/Definition/NonConventionalEntityNamingTest.php](tests/Integration/Core/ExtraProperty/Definition/NonConventionalEntityNamingTest.php)
- [tests/Integration/Core/ExtraProperty/ExtraPropertiesFormBuilderModifierTest.php](tests/Integration/Core/ExtraProperty/ExtraPropertiesFormBuilderModifierTest.php)
- [tests/Integration/Core/ExtraProperty/Value/ExtraPropertyReaderTest.php](tests/Integration/Core/ExtraProperty/Value/ExtraPropertyReaderTest.php)
- [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php](tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php)
- [tests/Integration/PrestaShopBundle/ApiPlatform/QueryProviderTest.php](tests/Integration/PrestaShopBundle/ApiPlatform/QueryProviderTest.php)
- [tests/Resources/ApiPlatform/Resources/FileUploadResource.php](tests/Resources/ApiPlatform/Resources/FileUploadResource.php)
- [tests/Resources/ApiPlatform/ScalarUnionResource.php](tests/Resources/ApiPlatform/ScalarUnionResource.php)
- [tests/Resources/modules_tests/extrapropertytest2/config.xml](tests/Resources/modules_tests/extrapropertytest2/config.xml)
- [tests/Resources/modules_tests/extrapropertytest2/extrapropertytest2.php](tests/Resources/modules_tests/extrapropertytest2/extrapropertytest2.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertiesBagTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertiesBagTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertiesGridCastTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertiesGridCastTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionConstructorTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionConstructorTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionFromRowTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionFromRowTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionNamingTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyDefinitionNamingTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyRegistryTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyRegistryTest.php)
- [tests/Unit/Core/ExtraProperty/ExtraPropertyWriterTest.php](tests/Unit/Core/ExtraProperty/ExtraPropertyWriterTest.php)
- [tests/Unit/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifierTest.php](tests/Unit/Core/ExtraProperty/Grid/ExtraPropertiesGridQueryBuilderModifierTest.php)
- [tests/Unit/PrestaShopBundle/ApiPlatform/Normalizer/DecimalNumberNormalizerTest.php](tests/Unit/PrestaShopBundle/ApiPlatform/Normalizer/DecimalNumberNormalizerTest.php)
- [tests/Unit/PrestaShopBundle/ApiPlatform/Serializer/ScalarFirstUnionTypeExtractorTest.php](tests/Unit/PrestaShopBundle/ApiPlatform/Serializer/ScalarFirstUnionTypeExtractorTest.php)

</details>



The PrestaShop Admin API provides a modern RESTful interface for programmatic management of the shop's back-office resources. Built on top of the **API Platform** framework and integrated with the Symfony-based `AdminAPIKernel`, it utilizes a **CQRS** (Command Query Responsibility Segregation) pattern to decouple API endpoints from the underlying business logic.

## 1. Architecture and Core Components

The Admin API transitions legacy administrative functions into a structured, service-oriented architecture. It operates independently of the traditional `AdminController` stack, leveraging Symfony's dependency injection and the Command Bus for data operations.

### Key Components

*   `AdminAPIKernel`: The specialized kernel handling API requests, ensuring a lightweight footprint compared to the full Back Office UI.
*   **API Platform Integration**: Used to define resources, operations, and metadata. It handles serialization, content negotiation, and documentation (Swagger/OpenAPI).
*   **CQRS Bridge**: Custom providers and processors bridge API Platform operations to PrestaShop's Command Bus.
    *   `QueryProvider`: Maps `GET` operations to Domain Queries [src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php:23-65]().
    *   `QueryListProvider`: Handles collection operations and grid-based data providers [src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php:36-88]().
    *   `CommandProcessor`: Maps `POST`, `PUT`, `PATCH`, and `DELETE` operations to Domain Commands [src/PrestaShopBundle/ApiPlatform/Processor/CommandProcessor.php:23-148]().

### Data Flow: API Request to CQRS
The following diagram illustrates how an incoming REST request is transformed into a CQRS object and handled by the system, bridging natural language concepts to concrete code entities.

**REST to CQRS Mapping Flow**
```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant APIP as "ApiPlatform\State\ProviderInterface"
    participant Bridge as "PrestaShopBundle\ApiPlatform\Provider\QueryProvider"
    participant Serializer as "PrestaShopBundle\ApiPlatform\Serializer\CQRSApiSerializer"
    participant Bus as "PrestaShop\PrestaShop\Core\CommandBus\CommandBusInterface"
    participant Handler as "CommandHandler"

    Client->>APIP: "HTTP GET /admin-api/v1/products/{id}"
    APIP->>Bridge: "provide($operation, $uriVariables, $context)"
    Bridge->>Serializer: "denormalize($queryParameters, $CQRSQueryClass)"
    Serializer-->>Bridge: "return CQRSQuery Object"
    Bridge->>Bus: "handle($CQRSQuery)"
    Bus->>Handler: "execute(Query)"
    Handler-->>Bus: "return QueryResult"
    Bus-->>Bridge: "return QueryResult"
    Bridge->>Client: "200 OK + JSON Response"
```
Sources: [src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php:23-65](), [src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php:36-88]()

## 2. OAuth2 Authentication

The Admin API uses the **OAuth2 Client Credentials Grant Flow** for authentication. This allows external applications to obtain an `access_token` by providing a `client_id` and `client_secret`.

### Authorization Server
PrestaShop supports both internal and external authorization servers:
*   **Internal**: Managed directly within PrestaShop via the `api-clients` resource.
*   **External**: Integration with third-party providers like Keycloak is supported via specialized connectors [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:23-36]().

### Token Lifecycle
1.  **Request**: The client sends credentials to the authorization endpoint (`/admin-api/access_token`) [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:47-47]().
2.  **Validation**: The server validates the `client_id` and `secret`.
3.  **Issuance**: A JWT (JSON Web Token) is returned, containing the authorized scopes [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:47-68]().
4.  **Access**: The client includes the token in the `Authorization: Bearer {token}` header for subsequent requests [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:150-153]().

### API Client Management
API clients are managed in the Back Office or via the CLI:
*   **CLI Command**: `prestashop:api-client create` [tests/UI/README.md:94-94]().
*   **Scopes**: Access is granular, defined by scopes such as `api_client_read`, `api_client_write`, `product_read`, and `product_write` [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:51-60]().

Sources: [tests/UI/README.md:81-95](), [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:26-61](), [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:47-72]()

## 3. Resource Implementation

Resources are defined as DTOs (Data Transfer Objects) annotated with API Platform metadata. These DTOs do not contain business logic; they define the contract between the API and the consumer.

### Mapping API to Domain
The `QueryResultSerializerTrait` and `NormalizationMapper` translate between the API resource structure and the Domain objects returned by the Command Bus [src/PrestaShopBundle/ApiPlatform/QueryResultSerializerTrait.php:1-30](), [src/PrestaShopBundle/ApiPlatform/NormalizationMapper.php:1-50]().

| Component | Responsibility |
| :--- | :--- |
| **Resource DTO** | Defines the JSON structure and API Platform metadata. |
| **QueryProvider** | Handles single-item data retrieval by dispatching a query to `CommandBusInterface` [src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php:46-65](). |
| **QueryListProvider** | Handles collection listing and pagination using grid data factories or CQRS queries [src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php:66-88](). |
| **CommandProcessor** | Handles data mutation (`POST`, `PUT`, `PATCH`, `DELETE`) by dispatching a command to `CommandBusInterface`. |

### System Entity Relationship

**API Resource to Command Bus Mapping**
```mermaid
classDiagram
    class ApiResourceDTO {
        <<DTO>>
        +int id
        +array properties
    }
    class QueryProvider {
        +provide(Operation operation, array uriVariables, array context)
    }
    class QueryListProvider {
        +provide(Operation operation, array uriVariables, array context)
    }
    class CommandProcessor {
        +process(mixed data, Operation operation, array uriVariables, array context)
    }
    class CommandBusInterface {
        +handle(object message)
    }

    ApiResourceDTO --> CommandProcessor : "mutated by"
    CommandProcessor --> CommandBusInterface : "dispatches command"
    QueryProvider --> CommandBusInterface : "dispatches query"
    QueryListProvider --> CommandBusInterface : "dispatches query/grid"
```
Sources: [src/PrestaShopBundle/ApiPlatform/Provider/QueryProvider.php:23-65](), [src/PrestaShopBundle/ApiPlatform/Provider/QueryListProvider.php:36-88]()

## 4. Feature Flags and Experimental Endpoints

Access to certain Admin API features is controlled by the **Feature Flag** system. This allows developers to toggle experimental endpoints or multi-store support.

*   `admin_api_multistore`: Enables API support when the multi-store feature is active [install-dev/data/xml/feature_flag.xml:14-14]().
*   `admin_api_experimental_endpoints`: Forcefully enables experimental endpoints in production environments [install-dev/data/xml/feature_flag.xml:15-15]().

Feature flags are managed via the `FeatureFlagController` and stored in the database or environment variables [src/Core/FeatureFlag/FeatureFlagSettings.php:31-34]().

Sources: [install-dev/data/xml/feature_flag.xml:14-15](), [src/Core/FeatureFlag/FeatureFlagSettings.php:33-34]()

## 5. Testing the API

The Admin API is covered by integration and functional tests using PHPUnit and Playwright. These tests validate the OpenAPI specification, OAuth2 flow, and endpoint availability.

### Test Environment Configuration
Test parameters are defined in the `.env` file or passed via command line [tests/UI/README.md:81-87]():
*   `URL_API`: Base URL for the Admin API.
*   `CLIENT_ID_API`: OAuth2 Client ID.
*   `CLIENT_SECRET_API`: OAuth2 Client Secret.

### Automated Checks
The test suite includes:
*   **OpenAPI & Security Scheme Verification**: Asserted via `CQRSOpenApiFactoryTest` to ensure endpoints expose correct OAuth2 security schemes and scopes [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:26-61]().
*   **Endpoint Verification**: Ensures all registered routes (e.g., `/api-clients`, `/products`) respond correctly [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:113-154]().
*   **Security Checks**: Validates that requests without valid tokens return `401 Unauthorized` [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:128-134]().

Sources: [tests/Integration/PrestaShopBundle/ApiPlatform/CQRSOpenApiFactoryTest.php:26-61](), [tests/UI/README.md:81-95](), [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts:128-158]()

---

# Page: Feature Flags and Experimental Features

# Feature Flags and Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/pages/currency/form/currency-form.ts](admin-dev/themes/new-theme/js/pages/currency/form/currency-form.ts)
- [admin-dev/themes/new-theme/js/pages/feature-flag/components-map.ts](admin-dev/themes/new-theme/js/pages/feature-flag/components-map.ts)
- [admin-dev/themes/new-theme/js/pages/feature-flag/index.ts](admin-dev/themes/new-theme/js/pages/feature-flag/index.ts)
- [classes/FeatureFlag.php](classes/FeatureFlag.php)
- [classes/lang/KeysReference/FeatureFlagLang.php](classes/lang/KeysReference/FeatureFlagLang.php)
- [install-dev/data/db_data.sql](install-dev/data/db_data.sql)
- [install-dev/data/xml/feature_flag.xml](install-dev/data/xml/feature_flag.xml)
- [src/Core/Domain/CartRule/Exception/CartRuleConstraintException.php](src/Core/Domain/CartRule/Exception/CartRuleConstraintException.php)
- [src/Core/FeatureFlag/FeatureFlagSettings.php](src/Core/FeatureFlag/FeatureFlagSettings.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php](src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php)
- [src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CartRuleController.php](src/PrestaShopBundle/Controller/Admin/Sell/Catalog/CartRuleController.php)
- [src/PrestaShopBundle/Entity/FeatureFlag.php](src/PrestaShopBundle/Entity/FeatureFlag.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagType.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagType.php)
- [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php](src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/cart_rule.yml](src/PrestaShopBundle/Resources/config/routing/admin/sell/catalog/cart_rule.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/cart_rule.yml](src/PrestaShopBundle/Resources/config/services/adapter/cart_rule.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig)
- [tests/Integration/Behaviour/Features/Context/FeatureFlagFeatureContext.php](tests/Integration/Behaviour/Features/Context/FeatureFlagFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/FeatureFlag/feature_flag.feature](tests/Integration/Behaviour/Features/Scenario/FeatureFlag/feature_flag.feature)
- [tests/UI/campaigns/functional/BO/15_header/01_leftMenu.ts](tests/UI/campaigns/functional/BO/15_header/01_leftMenu.ts)
- [tests/UI/campaigns/functional/BO/15_header/02_quickAccess.ts](tests/UI/campaigns/functional/BO/15_header/02_quickAccess.ts)
- [tests/UI/campaigns/functional/BO/15_header/03_searchBar.ts](tests/UI/campaigns/functional/BO/15_header/03_searchBar.ts)
- [tests/UI/campaigns/functional/BO/15_header/05_viewMyShop.ts](tests/UI/campaigns/functional/BO/15_header/05_viewMyShop.ts)
- [tests/Unit/PrestaShopBundle/Entity/FeatureFlagTest.php](tests/Unit/PrestaShopBundle/Entity/FeatureFlagTest.php)

</details>



This page documents PrestaShop's feature flag infrastructure, which allows developers and merchants to toggle new migrations, UI updates, and experimental subsystems safely between stable and beta states.

---

## 1. Feature Flag Entity and Database Schema

Feature flags are persisted using a Doctrine ORM entity `PrestaShopBundle\Entity\FeatureFlag` [src/PrestaShopBundle/Entity/FeatureFlag.php:23-23](). Each record corresponds to a uniquely named toggleable feature.

### Entity Properties and Lifecycle
The `FeatureFlag` entity maintains the following database columns:
- `id`: Unsigned integer primary key auto-incremented via `AUTO` strategy [src/PrestaShopBundle/Entity/FeatureFlag.php:26-32]().
- `name`: Unique string identifier (max 191 chars) [src/PrestaShopBundle/Entity/FeatureFlag.php:35-37]().
- `type`: Comma-separated evaluation layers (`env,dotenv,db`), default defined by `FeatureFlagSettings::TYPE_DEFAULT` [src/PrestaShopBundle/Entity/FeatureFlag.php:40-42]().
- `state`: Boolean status representing whether the flag is enabled (`true`) or disabled (`false`) [src/PrestaShopBundle/Entity/FeatureFlag.php:45-47]().
- `labelWording` / `labelDomain`: Translation dictionary keys for the UI label [src/PrestaShopBundle/Entity/FeatureFlag.php:50-57]().
- `descriptionWording` / `descriptionDomain`: Translation dictionary keys for help descriptions [src/PrestaShopBundle/Entity/FeatureFlag.php:60-67]().
- `stability`: Indicates maturity level, typically `'stable'` or `'beta'` [src/PrestaShopBundle/Entity/FeatureFlag.php:70-72]().

Initial feature flag configurations are seeded during installation via XML definitions located in `install-dev/data/xml/feature_flag.xml` [install-dev/data/xml/feature_flag.xml:2-38]().

```mermaid
classDiagram
    direction TB
    class FeatureFlag {
        -int id
        -string name
        -string type
        -bool state
        -string labelWording
        -string labelDomain
        -string descriptionWording
        -string descriptionDomain
        -string stability
        +__construct(string name)
        +isEnabled() bool
        +enable() static
        +disable() static
        +getOrderedTypes() array
    }
    class FeatureFlagRepository {
        <<repository>>
    }
    FeatureFlagRepository --> FeatureFlag : "queries"
```
*Sources: `[src/PrestaShopBundle/Entity/FeatureFlag.php:23-197]()`, `[install-dev/data/xml/feature_flag.xml:2-38]()`*

---

## 2. Configuration and Settings

The `PrestaShop\PrestaShop\Core\FeatureFlag\FeatureFlagSettings` class provides static definitions, stability levels, evaluation types, and environment variable prefixes [src/Core/FeatureFlag/FeatureFlagSettings.php:11-43]().

### Stability and Evaluation Types
- **Stability Constants**: 
  - `STABILITY_STABLE` = `'stable'` [src/Core/FeatureFlag/FeatureFlagSettings.php:16-16]()
  - `STABILITY_BETA` = `'beta'` [src/Core/FeatureFlag/FeatureFlagSettings.php:17-17]()
- **Evaluation Types**:
  - `TYPE_DEFAULT` = `'env,dotenv,db'` [src/Core/FeatureFlag/FeatureFlagSettings.php:22-22]()
  - `TYPE_ENV` = `'env'` [src/Core/FeatureFlag/FeatureFlagSettings.php:23-23]()
  - `TYPE_QUERY` = `'query'` [src/Core/FeatureFlag/FeatureFlagSettings.php:24-24]()
  - `TYPE_DOTENV` = `'dotenv'` [src/Core/FeatureFlag/FeatureFlagSettings.php:25-25]()
  - `TYPE_DB` = `'db'` [src/Core/FeatureFlag/FeatureFlagSettings.php:26-26]()
- **Environment Prefix**: Environment overrides use the `PS_FF_` prefix (e.g., `PS_FF_NEW_PRICING`) [src/Core/FeatureFlag/FeatureFlagSettings.php:31-31]().

*Sources: `[src/Core/FeatureFlag/FeatureFlagSettings.php:11-43]()`*

---

## 3. Admin Controller and User Interface

Management of feature flags in the Back Office is handled by `PrestaShopBundle\Controller\Admin\Configure\AdvancedParameters\FeatureFlagController` under the route `Configure > Advanced Parameters > Experimental Features` [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:22-25]().

### Controller Actions and Security
- **Shop Context Restriction**: Annotated with `#[AllShopContext]` to ensure feature flags are managed globally across all shops [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:24-24]().
- **Security Check**: Methods are guarded by the `#[AdminSecurity]` attribute checking read permissions on legacy controllers [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:27-27]().
- **Form Handling**: `indexAction` processes two distinct form handlers (`stable_form_handler` and `beta_form_handler`) injected via Symfony's `#[Autowire]` service attribute [src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:28-34]().

### Twig Presentation
The template `src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig` renders cards separating "New features" (stable) from "Experimental features" (beta), injecting custom warning modals for experimental toggles [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig:11-74](). JavaScript bundles (`feature_flag.bundle.js`) handle interactive modal confirmations [src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig:80-80]().

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant Ctrl as "FeatureFlagController"
    participant Handler as "FormHandlerInterface"
    participant Prov as "FeatureFlagsFormDataProvider"
    participant Cache as "CacheClearerInterface"

    Admin->>Ctrl: "GET /configure/advanced-parameters/feature-flag"
    Ctrl->>Prov: "getData()"
    Prov-->>Ctrl: "Return Form Data"
    Ctrl-->>Admin: "Render index.html.twig"

    Admin->>Ctrl: "POST Form Submission"
    Ctrl->>Handler: "handleRequest() & save()"
    Handler->>Prov: "setData(flagsData)"
    Prov->>Cache: "clear()"
    Cache-->>Prov: "Cache Cleared"
    Ctrl-->>Admin: "Redirect with Success Flash"
```
*Sources: `[src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:25-101]`, `[src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:25-94]`, `[src/PrestaShopBundle/Resources/views/Admin/Configure/AdvancedParameters/FeatureFlag/index.html.twig:1-81]()`*

---

## 4. Data Flow and Form Provider (`FeatureFlagsFormDataProvider`)

The `PrestaShopBundle\Form\Admin\Configure\AdvancedParameters\FeatureFlag\FeatureFlagsFormDataProvider` class bridges form data and domain persistence [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:25-25]().

### Key Methods
- `getData()`: Queries Doctrine for `FeatureFlag` entities filtered by stability, checks active runtime status via `FeatureFlagManager`, and performs conditional adjustments (such as `checkAdminAPIMultistore`) [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:37-61, 117-130]().
- `setData(array $flagsData)`: Validates submitted flag states, updates entities through `FeatureFlagManager`, and executes a full cache clear via `CacheClearerInterface` [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:63-94](). A full cache clear is mandatory because feature flags alter container compilation, routing trees, and service availability [src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:89-91]().

```mermaid
graph TD
    subgraph "Admin Domain Space"
    FC[FeatureFlagController] --> FFDP[FeatureFlagsFormDataProvider]
    FFDP --> FFM[FeatureFlagManager]
    end

    subgraph "Persistence and Cache Space"
    FFM --> DO[Doctrine ORM Entity FeatureFlag]
    FFDP --> CC[CacheClearerInterface]
    CC --> FS[(Filesystem / Symfony Container Cache)]
    end
```
*Sources: `[src/PrestaShopBundle/Controller/Admin/Configure/AdvancedParameters/FeatureFlagController.php:28-73]`, `[src/PrestaShopBundle/Form/Admin/Configure/AdvancedParameters/FeatureFlag/FeatureFlagsFormDataProvider.php:37-94]`, `[src/PrestaShopBundle/Entity/FeatureFlag.php:23-197]()`*

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Adapter/Carrier/CommandHandler/AddCarrierHandler.php](src/Adapter/Carrier/CommandHandler/AddCarrierHandler.php)
- [src/Adapter/Carrier/CommandHandler/EditCarrierHandler.php](src/Adapter/Carrier/CommandHandler/EditCarrierHandler.php)
- [src/Adapter/Carrier/QueryHandler/GetCarrierForEditingHandler.php](src/Adapter/Carrier/QueryHandler/GetCarrierForEditingHandler.php)
- [src/Adapter/Carrier/Repository/CarrierRangeRepository.php](src/Adapter/Carrier/Repository/CarrierRangeRepository.php)
- [src/Adapter/Carrier/Repository/CarrierRepository.php](src/Adapter/Carrier/Repository/CarrierRepository.php)
- [src/Adapter/Carrier/Update/CarrierPositionUpdater.php](src/Adapter/Carrier/Update/CarrierPositionUpdater.php)
- [src/Adapter/Carrier/Validate/CarrierValidator.php](src/Adapter/Carrier/Validate/CarrierValidator.php)
- [src/Adapter/File/Uploader/CarrierLogoFileUploader.php](src/Adapter/File/Uploader/CarrierLogoFileUploader.php)
- [src/Core/Domain/Carrier/Command/AddCarrierCommand.php](src/Core/Domain/Carrier/Command/AddCarrierCommand.php)
- [src/Core/Domain/Carrier/Command/EditCarrierCommand.php](src/Core/Domain/Carrier/Command/EditCarrierCommand.php)
- [src/Core/Domain/Carrier/QueryResult/EditableCarrier.php](src/Core/Domain/Carrier/QueryResult/EditableCarrier.php)
- [src/Core/Domain/Carrier/ValueObject/ShippingMethod.php](src/Core/Domain/Carrier/ValueObject/ShippingMethod.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CarrierFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CarrierFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProvider.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Shipping/Carrier/ShippingLocationsAndCostsType.php](src/PrestaShopBundle/Form/Admin/Improve/Shipping/Carrier/ShippingLocationsAndCostsType.php)
- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeSelectorType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeSelectorType.php)
- [src/PrestaShopBundle/Resources/config/services/adapter/carrier.yml](src/PrestaShopBundle/Resources/config/services/adapter/carrier.yml)
- [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/Ranges/carrier_ranges.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/Ranges/carrier_ranges.feature)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_position.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_position.feature)
- [tests/Integration/Behaviour/behat.yml](tests/Integration/Behaviour/behat.yml)
- [tests/UI/.env.ci](tests/UI/.env.ci)
- [tests/UI/.env.local](tests/UI/.env.local)
- [tests/UI/.eslintrc.js](tests/UI/.eslintrc.js)
- [tests/UI/.mocharc.json](tests/UI/.mocharc.json)
- [tests/UI/README.md](tests/UI/README.md)
- [tests/UI/campaigns/functional/API/01_basicTest.ts](tests/UI/campaigns/functional/API/01_basicTest.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/01_authorizationEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/01_authorizationEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts)
- [tests/UI/campaigns/functional/API/02_checkEndpoints.ts](tests/UI/campaigns/functional/API/02_checkEndpoints.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/01_getDiscountTypes.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/01_getDiscountTypes.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/02_deleteDiscountsDiscountsId.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/02_deleteDiscountsDiscountsId.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/03_getDiscounts.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/03_getDiscounts.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/04_postDiscounts.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/04_postDiscounts.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/searchEngine/05_getSearchEngines.ts](tests/UI/campaigns/functional/API/02_endpoints/searchEngine/05_getSearchEngines.ts)
- [tests/UI/campaigns/functional/BO/02_orders/01_orders/createOrders/11_multiCarrier.ts](tests/UI/campaigns/functional/BO/02_orders/01_orders/createOrders/11_multiCarrier.ts)
- [tests/UI/campaigns/functional/FO/classic/12_orderConfirmation/06_multicarrier.ts](tests/UI/campaigns/functional/FO/classic/12_orderConfirmation/06_multicarrier.ts)
- [tests/UI/campaigns/functional/FO/hummingbird/12_orderConfirmation/06_multicarrier.ts](tests/UI/campaigns/functional/FO/hummingbird/12_orderConfirmation/06_multicarrier.ts)
- [tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/01_configureSettingsProductsToDisplay.ts](tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/01_configureSettingsProductsToDisplay.ts)
- [tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/03_configureSettingsNumberOfDays.ts](tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/03_configureSettingsNumberOfDays.ts)
- [tests/UI/campaigns/sanity/01_installShop/01_installShop.ts](tests/UI/campaigns/sanity/01_installShop/01_installShop.ts)
- [tests/UI/campaigns/sanity/02_ordersBO/01_filterOrders.ts](tests/UI/campaigns/sanity/02_ordersBO/01_filterOrders.ts)
- [tests/UI/campaigns/sanity/02_ordersBO/02_editOrder.ts](tests/UI/campaigns/sanity/02_ordersBO/02_editOrder.ts)
- [tests/UI/commonTests/BO/advancedParameters/authServer.ts](tests/UI/commonTests/BO/advancedParameters/authServer.ts)
- [tests/UI/commonTests/BO/advancedParameters/newFeatures.ts](tests/UI/commonTests/BO/advancedParameters/newFeatures.ts)
- [tests/UI/commonTests/BO/modules/moduleManager.ts](tests/UI/commonTests/BO/modules/moduleManager.ts)
- [tests/UI/package-lock.json](tests/UI/package-lock.json)
- [tests/UI/package.json](tests/UI/package.json)
- [tests/UI/tools/linkchecker.ts](tests/UI/tools/linkchecker.ts)
- [tests/UI/tools/suites.ts](tests/UI/tools/suites.ts)
- [tests/UI/tools/urls.ts](tests/UI/tools/urls.ts)
- [tests/UI/tsconfig.json](tests/UI/tsconfig.json)
- [tests/UI/types/global.d.ts](tests/UI/types/global.d.ts)
- [tests/UI/utils/setup.ts](tests/UI/utils/setup.ts)
- [tests/UI/utils/testContext.ts](tests/UI/utils/testContext.ts)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProviderTest.php)

</details>



This page documents the testing frameworks, automated test suites, and continuous integration methodologies utilized within PrestaShop to maintain application stability, verify business logic, and prevent regressions. PrestaShop implements a multi-layered testing strategy encompassing end-to-end browser automation, behavior-driven integration tests, isolated unit testing, and rigorous code quality analysis.

As a parent page, this document provides a high-level architectural overview of the testing infrastructure. For detailed setup instructions, campaign breakdowns, test writing guidelines, and CI pipeline configurations, refer to the respective child pages.

---

## Testing Frameworks Overview

PrestaShop combines multiple testing tools across its architecture to test different components:

| Testing Layer | Framework / Tool | Scope & Purpose |
|---------------|------------------|-----------------|
| **UI & Functional** | Playwright, Mocha, TypeScript | End-to-end user journey validation across Front Office (FO), Back Office (BO), and Admin API endpoints [tests/UI/package.json:8-38]() |
| **Integration & BDD** | Behat, Gherkin | Behavior-driven development verifying domain logic, command handlers, and database interactions [tests/Integration/Behaviour/behat.yml:1-125]() |
| **Unit Testing** | PHPUnit | Isolated verification of utility classes, form data providers, and business models [src/Adapter/Carrier/Repository/CarrierRepository.php:34-41]() |

Sources: [tests/UI/package.json:8-38](), [tests/Integration/Behaviour/behat.yml:1-125](), [src/Adapter/Carrier/Repository/CarrierRepository.php:34-41]()

---

## 8.1. UI Testing Framework

The UI testing suite relies on Playwright as the browser automation engine and Mocha as the test runner, configured via TypeScript [tests/UI/package.json:8-40](). Tests are organized into distinct campaigns covering sanity checks, Back Office workflows, Front Office themes (Classic and Hummingbird), and API endpoints [tests/UI/package.json:28-82](). 

Environment variables handle configuration for target URLs, headless execution modes, and database parameters [tests/UI/README.md:52-115](). Additionally, dedicated test suites validate REST API resource endpoints and OAuth authentication flows [tests/UI/campaigns/functional/API/02_checkEndpoints.ts:19-54]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        Campaign["sanity/01_installShop<br/>functional/BO/02_orders<br/>functional/API/02_checkEndpoints.ts"]
    end

    subgraph "Execution & Runner Layer"
        MochaRunner["ts-mocha Runner<br/>tests/UI/package.json"]
        PlaywrightEngine["Playwright Automation<br/>utils/setup.ts"]
    end

    subgraph "Code Entity Space"
        UILib["@prestashop-core/ui-testing<br/>Page Objects"]
        ApiTest["checkEndpoints.ts<br/>tests/UI/campaigns/functional/API/02_checkEndpoints.ts"]
    end

    Campaign --> MochaRunner
    MochaRunner --> PlaywrightEngine
    PlaywrightEngine --> UILib
    PlaywrightEngine --> ApiTest

    style Campaign fill:#ffffff
    style MochaRunner fill:#ffffff
    style PlaywrightEngine fill:#ffffff
    style UILib fill:#ffffff
    style ApiTest fill:#ffffff
```

**Analysis**: UI testing bridges high-level test scenarios with concrete browser interactions defined in the `@prestashop-core/ui-testing` library and custom TypeScript test files [tests/UI/campaigns/functional/API/02_checkEndpoints.ts:1-15]() [tests/UI/README.md:1-29]().

For detailed setup instructions, test organization, and execution parameters, see [UI Testing Framework](#8.1).

Sources: [tests/UI/package.json:8-40](), [tests/UI/README.md:20-115](), [tests/UI/campaigns/functional/API/02_checkEndpoints.ts:1-54]()

---

## 8.2. Unit and Integration Testing

Integration and domain behavior tests are implemented using Behat and Gherkin features [tests/Integration/Behaviour/behat.yml:1-30](). These tests execute functional scenarios against a live database instance using specific feature contexts (e.g., `CarrierFeatureContext`) that translate natural language steps into domain command invocations and repository calls [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:37-60]() [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature:1-12]().

Complementing Behat, unit tests isolate specific business services, form data providers, and Doctrine repositories using PHPUnit, ensuring high test coverage across domain handlers and adapters [src/Adapter/Carrier/Repository/CarrierRepository.php:34-41]().

```mermaid
graph LR
    subgraph "Natural Language Space (Gherkin)"
        FeatureFile["carrier_management.feature<br/>tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature"]
        Scenario["Scenario: Adding new Carrier"]
    end

    subgraph "Code Entity Space (Contexts)"
        ContextClass["CarrierFeatureContext.php<br/>Tests\Integration\Behaviour\Features\Context\Domain\Carrier\CarrierFeatureContext"]
    end

    subgraph "Domain & Persistence Layer"
        Repository["CarrierRepository.php<br/>PrestaShop\PrestaShop\Adapter\Carrier\Repository\CarrierRepository"]
        ServiceConfig["carrier.yml<br/>src/PrestaShopBundle/Resources/config/services/adapter/carrier.yml"]
    end

    FeatureFile --> ContextClass
    Scenario --> ContextClass
    ContextClass --> Repository
    Repository --> ServiceConfig

    style FeatureFile fill:#ffffff
    style Scenario fill:#ffffff
    style ContextClass fill:#ffffff
    style Repository fill:#ffffff
    style ServiceConfig fill:#ffffff
```

**Analysis**: This diagram illustrates how Gherkin business specifications map directly to PHP feature context classes, which invoke adapter repositories wired via Symfony service definitions [tests/Integration/Behaviour/behat.yml:1-10]() [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:37-46]() [src/Adapter/Carrier/Repository/CarrierRepository.php:34-41]().

For detailed information on writing Behat feature contexts, test fixtures, and running unit test suites, see [Unit and Integration Testing](#8.2).

Sources: [tests/Integration/Behaviour/behat.yml:1-30](), [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature:1-12](), [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:37-46](), [src/Adapter/Carrier/Repository/CarrierRepository.php:34-41]()

---

## 8.3. CI/CD Workflows and Code Quality

PrestaShop utilizes GitHub Actions to automate continuous integration checks, static analysis, linting, and nightly test executions. Automated workflows ensure that code quality standards (such as PHPStan rules and TypeScript linting) are enforced on every pull request, while scheduled nightly crons execute comprehensive functional test matrices across different environments and PHP versions.

Release automation and build toolings inside `tools/` and workflow files coordinate package compilation, asset bundling, and installer verification before deployment pipelines trigger.

For detailed documentation on GitHub Actions pipelines, static analysis configurations, and release automation scripts, see [CI/CD Workflows and Code Quality](#8.3).

Sources: [tests/UI/package.json:8-20](), [tests/UI/README.md:1-44]()

---

# Page: UI Testing Framework

# UI Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeSelectorType.php](src/PrestaShopBundle/Form/Admin/Sell/Discount/DiscountTypeSelectorType.php)
- [tests/UI/.env.ci](tests/UI/.env.ci)
- [tests/UI/.env.local](tests/UI/.env.local)
- [tests/UI/.eslintrc.js](tests/UI/.eslintrc.js)
- [tests/UI/.mocharc.json](tests/UI/.mocharc.json)
- [tests/UI/README.md](tests/UI/README.md)
- [tests/UI/campaigns/functional/API/01_basicTest.ts](tests/UI/campaigns/functional/API/01_basicTest.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/01_authorizationEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/01_authorizationEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts)
- [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts](tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/02_resourceEndpoint.ts)
- [tests/UI/campaigns/functional/API/02_checkEndpoints.ts](tests/UI/campaigns/functional/API/02_checkEndpoints.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/01_getDiscountTypes.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/01_getDiscountTypes.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/02_deleteDiscountsDiscountsId.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/02_deleteDiscountsDiscountsId.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/03_getDiscounts.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/03_getDiscounts.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/discount/04_postDiscounts.ts](tests/UI/campaigns/functional/API/02_endpoints/discount/04_postDiscounts.ts)
- [tests/UI/campaigns/functional/API/02_endpoints/searchEngine/05_getSearchEngines.ts](tests/UI/campaigns/functional/API/02_endpoints/searchEngine/05_getSearchEngines.ts)
- [tests/UI/campaigns/functional/BO/02_orders/01_orders/createOrders/11_multiCarrier.ts](tests/UI/campaigns/functional/BO/02_orders/01_orders/createOrders/11_multiCarrier.ts)
- [tests/UI/campaigns/functional/FO/classic/12_orderConfirmation/06_multicarrier.ts](tests/UI/campaigns/functional/FO/classic/12_orderConfirmation/06_multicarrier.ts)
- [tests/UI/campaigns/functional/FO/hummingbird/12_orderConfirmation/06_multicarrier.ts](tests/UI/campaigns/functional/FO/hummingbird/12_orderConfirmation/06_multicarrier.ts)
- [tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/01_configureSettingsProductsToDisplay.ts](tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/01_configureSettingsProductsToDisplay.ts)
- [tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/03_configureSettingsNumberOfDays.ts](tests/UI/campaigns/modules/29_ps_newproducts/02_configuration/03_configureSettingsNumberOfDays.ts)
- [tests/UI/campaigns/sanity/01_installShop/01_installShop.ts](tests/UI/campaigns/sanity/01_installShop/01_installShop.ts)
- [tests/UI/campaigns/sanity/02_ordersBO/01_filterOrders.ts](tests/UI/campaigns/sanity/02_ordersBO/01_filterOrders.ts)
- [tests/UI/campaigns/sanity/02_ordersBO/02_editOrder.ts](tests/UI/campaigns/sanity/02_ordersBO/02_editOrder.ts)
- [tests/UI/commonTests/BO/advancedParameters/authServer.ts](tests/UI/commonTests/BO/advancedParameters/authServer.ts)
- [tests/UI/commonTests/BO/advancedParameters/newFeatures.ts](tests/UI/commonTests/BO/advancedParameters/newFeatures.ts)
- [tests/UI/commonTests/BO/modules/moduleManager.ts](tests/UI/commonTests/BO/modules/moduleManager.ts)
- [tests/UI/package-lock.json](tests/UI/package-lock.json)
- [tests/UI/package.json](tests/UI/package.json)
- [tests/UI/tools/linkchecker.ts](tests/UI/tools/linkchecker.ts)
- [tests/UI/tools/suites.ts](tests/UI/tools/suites.ts)
- [tests/UI/tools/urls.ts](tests/UI/tools/urls.ts)
- [tests/UI/tsconfig.json](tests/UI/tsconfig.json)
- [tests/UI/types/global.d.ts](tests/UI/types/global.d.ts)
- [tests/UI/utils/setup.ts](tests/UI/utils/setup.ts)
- [tests/UI/utils/testContext.ts](tests/UI/utils/testContext.ts)

</details>



## Purpose and Scope

This document describes the UI testing infrastructure in PrestaShop located at `tests/UI/`. The framework enables automated end-to-end testing of both the Front Office (customer-facing storefront), Back Office (administration panel), and API endpoints using Playwright for browser automation, Mocha as the test runner, and TypeScript for test implementation. Tests are organized into campaigns covering sanity checks, functional tests, API tests, and module-specific tests.

Sources: [tests/UI/README.md:1-4](), [tests/UI/package.json:1-8]()

## Architecture Overview

The UI Testing system uses a layered architecture that separates test logic from page interactions and API request contexts.

### Component Architecture & Code Entities

```mermaid
graph TB
    subgraph "Test Layer"
        TC["Test Campaigns<br/>tests/UI/campaigns/"] --> MH["Mocha Setup<br/>tests/UI/utils/setup.ts"]
        TC --> TU["Test Context<br/>tests/UI/utils/testContext.ts"]
    end
    
    subgraph "Library Layer"
        UITL["@prestashop-core/ui-testing<br/>Page Objects & Utils"] --> PW["Playwright Automation<br/>BrowserContext / Page / APIRequestContext"]
    end
    
    subgraph "Assertion Layer"
        Chai["Chai Assertion Library<br/>expect()"] --> CS["Chai String Matchers<br/>chai-string"]
    end
    
    subgraph "Test Runner"
        Mocha["Mocha Test Runner<br/>describe() / it() / before()"] --> MR["Mochawesome Reporter<br/>HTML/JSON Reports"]
        TS["ts-mocha<br/>TypeScript Execution"] --> Mocha
    end
    
    subgraph "Test Environment"
        ENV[".env / .env.ci<br/>Configuration"] --> GV["Global Types<br/>tests/UI/types/global.d.ts"]
        Docker["Docker Containers<br/>PrestaShop / MySQL / MailDev"] --> PS["PrestaShop Instance"]
    end
    
    TC --> UITL
    TC --> Chai
    MH --> Mocha
    UITL --> PW
    PW --> PS
    GV --> TC
    ENV --> GV
```

Sources: [tests/UI/package.json:11-40](), [tests/UI/types/global.d.ts:1-32](), [tests/UI/utils/setup.ts:1-30]()

### Technology Stack

The framework uses the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| @prestashop-core/ui-testing | git/main | Page objects and UI utilities library |
| mocha | ^11.8.0 | Test runner and framework |
| ts-mocha | ^11.1.0 | TypeScript integration for Mocha |
| chai | ^6.2.2 | Assertion library |
| chai-string | ^2.0.0 | String-specific assertions |
| mochawesome | ^7.1.4 | HTML/JSON test reporting |
| @faker-js/faker | ^10.6.0 | Test data generation |
| mysql2 | ^3.24.4 | Database connectivity |
| dotenv | ^17.4.1 | Environment variable management |

Sources: [tests/UI/package-lock.json:11-21]()

## Environment Setup

### Requirements

The framework requires Node.js (v10+ or newer) and npm. To install and configure the local environment:

```bash
# Clone PrestaShop repository
git clone https://github.com/PrestaShop/PrestaShop/

# Install dependencies in UI folder
cd tests/UI/
npm ci
npx playwright install --with-deps

# Copy environment configuration template
cp .env.ci .env
```

Sources: [tests/UI/README.md:3-38]()

### Environment Configuration & Global Types

```mermaid
graph TD
    subgraph "Configuration Flow"
        ENVCI[".env.ci<br/>Template File"] --> ENVFILE[".env<br/>Local Configuration"]
        CMD["Command Line Parameters"] --> ENVFILE
    end
    
    subgraph "Type Definitions"
        ENVFILE --> GlobalD["Global Declarations<br/>tests/UI/types/global.d.ts"]
    end
    
    subgraph "Global Variables"
        GlobalD --> GV["global.INSTALL<br/>global.FO<br/>global.BO<br/>global.API<br/>global.PSConfig<br/>global.keycloakConfig"]
    end
    
    subgraph "Test Execution"
        GV --> TestFiles["Test Cases<br/>tests/UI/campaigns/**/*"]
    end
```

Sources: [tests/UI/README.md:31-38](), [tests/UI/types/global.d.ts:1-30]()

The global types declared in [tests/UI/types/global.d.ts:16-30]() expose variables such as `var INSTALL: GlobalInstall;`, `var FO: GlobalFO;`, `var BO: GlobalBO;`, `var API: GlobalAPI;`, and `var keycloakConfig: GlobalKeycloakConfig;`.

Sources: [tests/UI/types/global.d.ts:16-30]()

## Campaign Organization

Tests are organized into campaigns under `tests/UI/campaigns/` and invoked via npm scripts defined in [tests/UI/package.json:8-85]().

### Campaign Directory Structure

```mermaid
graph TD
    subgraph "Campaign Organization"
        Root["tests/UI/campaigns/"] --> Sanity["sanity/<br/>01_installShop/"]
        Root --> Functional["functional/<br/>API/<br/>BO/<br/>FO/"]
    end
    
    subgraph "API Test Subsystem"
        API["functional/API/"] --> Basic["01_basicTest.ts"]
        API --> ClientCred["01_clientCredentialGrantFlow/<br/>01_internalAuthServer/<br/>02_externalAuthServer/"]
        API --> Endpoints["02_checkEndpoints.ts"]
    end
    
    subgraph "Sanity Subsystem"
        Sanity --> Install["01_installShop.ts"]
    end
```

Sources: [tests/UI/package.json:25-82](), [tests/UI/campaigns/functional/API/01_basicTest.ts:1-34]()

## API Endpoint Tests and Authentication Flows

The UI testing framework includes a comprehensive suite of API tests under `tests/UI/campaigns/functional/API/`. These tests validate HTTP response codes, endpoint availability, and OAuth2/OpenID Connect authentication flows using both internal and external authorization servers (such as Keycloak).

### Basic API and Endpoint Verification

Basic endpoint availability and method constraints are tested in `tests/UI/campaigns/functional/API/01_basicTest.ts`, which verifies expected status codes (e.g., `404` for unhandled routes and `405` for unsupported HTTP methods):

```typescript
// Sources: tests/UI/campaigns/functional/API/01_basicTest.ts:20-32
```
[tests/UI/campaigns/functional/API/01_basicTest.ts:20-32]()

Comprehensive endpoint coverage is cataloged in `tests/UI/campaigns/functional/API/02_checkEndpoints.ts`, which defines subset endpoints for addresses, api-clients, attributes, categories, contacts, and countries:

```typescript
// Sources: tests/UI/campaigns/functional/API/02_checkEndpoints.ts:20-54
```
[tests/UI/campaigns/functional/API/02_checkEndpoints.ts:20-54]()

### Client Credential Grant Flow & Auth Servers

The framework tests OAuth2 client credential grant flows with both internal authentication servers and external providers (Keycloak). 

1. **Internal Auth Server**: Tested in `tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts`, where an API client is created via Back Office interactions, token exchange is performed at `access_token`, and resource endpoints like `/hooks/1` are validated against valid, invalid, expired, or missing tokens.
2. **External Auth Server (Keycloak)**: Tested in `tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts` and `02_resourceEndpoint.ts`, verifying token generation against Keycloak realms (`/realms/prestashop/protocol/openid-connect/token`) and validating secured resource access.

Sources: [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/01_internalAuthServer/02_resourceEndpoint.ts:30-175](), [tests/UI/campaigns/functional/API/01_clientCredentialGrantFlow/02_externalAuthServer/01_authorizationEndpoint.ts:15-50]()

## Sanity Tests and Shop Installation

Sanity test campaigns ensure critical bootstrapping steps work correctly. The shop installation test sequence is implemented in `tests/UI/campaigns/sanity/01_installShop/01_installShop.ts`. It automates the installer flow across multiple steps:

```mermaid
graph TD
    subgraph "Install Shop Sanity Workflow"
        Start["installPage.goTo()<br/>Choose language"] --> License["License agreement<br/>installPage.agreeToTermsAndConditions()"]
        License --> System["System compatibility check"]
        System --> StoreInfo["Store information<br/>installPage.fillInformationForm()"]
        StoreInfo --> Content["Content configuration"]
        Content --> DB["System configuration<br/>installPage.fillDatabaseForm()"]
        DB --> RunInstall["Execute Installation Steps<br/>Generate files / Populate DB / Install modules"]
    end
```

Sources: [tests/UI/campaigns/sanity/01_installShop/01_installShop.ts:29-213]()

## Page Object Model and Common Test Helpers

Test cases interact with the application using high-level helper functions and page objects. Common administrative workflows are encapsulated in helper modules such as `tests/UI/commonTests/BO/advancedParameters/authServer.ts` (for creating and deleting API clients) and `tests/UI/commonTests/BO/advancedParameters/newFeatures.ts` (for toggling feature flags).

```typescript
// Sources: tests/UI/commonTests/BO/advancedParameters/newFeatures.ts:16-81
```
[tests/UI/commonTests/BO/advancedParameters/newFeatures.ts:16-81]()

Sources: [tests/UI/commonTests/BO/advancedParameters/authServer.ts:20-158](), [tests/UI/commonTests/BO/advancedParameters/newFeatures.ts:16-81]()

## CI/CD Integration and Execution

UI tests are run via npm scripts configured in `tests/UI/package.json`. For instance:
- `npm run test:sanity` executes sanity checks [tests/UI/package.json:28]()
- `npm run test:functional:API` executes API endpoint tests [tests/UI/package.json:33]()
- `npm run test:specific` executes specific test suites by path [tests/UI/package.json:22]()

Tests integrate with environment parameters such as `URL_FO`, `URL_BO`, `URL_API`, `SMTP_SERVER`, and `KEYCLOAK_URL_EXTERNAL` as documented in `tests/UI/README.md`.

Sources: [tests/UI/package.json:22-33](), [tests/UI/README.md:52-115]()

---

# Page: Unit and Integration Testing

# Unit and Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin-dev/themes/new-theme/js/pages/customer-groups/index.ts](admin-dev/themes/new-theme/js/pages/customer-groups/index.ts)
- [admin-dev/themes/new-theme/js/pages/store/index.ts](admin-dev/themes/new-theme/js/pages/store/index.ts)
- [classes/GroupReduction.php](classes/GroupReduction.php)
- [src/Adapter/Carrier/CommandHandler/AddCarrierHandler.php](src/Adapter/Carrier/CommandHandler/AddCarrierHandler.php)
- [src/Adapter/Carrier/CommandHandler/EditCarrierHandler.php](src/Adapter/Carrier/CommandHandler/EditCarrierHandler.php)
- [src/Adapter/Carrier/QueryHandler/GetCarrierForEditingHandler.php](src/Adapter/Carrier/QueryHandler/GetCarrierForEditingHandler.php)
- [src/Adapter/Carrier/Repository/CarrierRangeRepository.php](src/Adapter/Carrier/Repository/CarrierRangeRepository.php)
- [src/Adapter/Carrier/Repository/CarrierRepository.php](src/Adapter/Carrier/Repository/CarrierRepository.php)
- [src/Adapter/Carrier/Update/CarrierPositionUpdater.php](src/Adapter/Carrier/Update/CarrierPositionUpdater.php)
- [src/Adapter/Carrier/Validate/CarrierValidator.php](src/Adapter/Carrier/Validate/CarrierValidator.php)
- [src/Adapter/Category/CommandHandler/AbstractDeleteCategoryHandler.php](src/Adapter/Category/CommandHandler/AbstractDeleteCategoryHandler.php)
- [src/Adapter/Category/CommandHandler/BulkDeleteCategoriesHandler.php](src/Adapter/Category/CommandHandler/BulkDeleteCategoriesHandler.php)
- [src/Adapter/Category/CommandHandler/DeleteCategoryHandler.php](src/Adapter/Category/CommandHandler/DeleteCategoryHandler.php)
- [src/Adapter/Category/QueryHandler/GetCategoriesTreeHandler.php](src/Adapter/Category/QueryHandler/GetCategoriesTreeHandler.php)
- [src/Adapter/File/Uploader/CarrierLogoFileUploader.php](src/Adapter/File/Uploader/CarrierLogoFileUploader.php)
- [src/Core/Category/NameBuilder/CategoryDisplayNameBuilder.php](src/Core/Category/NameBuilder/CategoryDisplayNameBuilder.php)
- [src/Core/Domain/Carrier/Command/AddCarrierCommand.php](src/Core/Domain/Carrier/Command/AddCarrierCommand.php)
- [src/Core/Domain/Carrier/Command/EditCarrierCommand.php](src/Core/Domain/Carrier/Command/EditCarrierCommand.php)
- [src/Core/Domain/Carrier/QueryResult/EditableCarrier.php](src/Core/Domain/Carrier/QueryResult/EditableCarrier.php)
- [src/Core/Domain/Carrier/ValueObject/ShippingMethod.php](src/Core/Domain/Carrier/ValueObject/ShippingMethod.php)
- [src/Core/Domain/Category/Command/BulkDeleteCategoriesCommand.php](src/Core/Domain/Category/Command/BulkDeleteCategoriesCommand.php)
- [src/Core/Domain/Category/Command/DeleteCategoryCommand.php](src/Core/Domain/Category/Command/DeleteCategoryCommand.php)
- [src/Core/Domain/Category/CommandHandler/BulkDeleteCategoriesHandlerInterface.php](src/Core/Domain/Category/CommandHandler/BulkDeleteCategoriesHandlerInterface.php)
- [src/Core/Domain/Category/CommandHandler/DeleteCategoryHandlerInterface.php](src/Core/Domain/Category/CommandHandler/DeleteCategoryHandlerInterface.php)
- [src/Core/Domain/Category/Exception/CannotDeleteRootCategoryForShopException.php](src/Core/Domain/Category/Exception/CannotDeleteRootCategoryForShopException.php)
- [src/Core/Domain/Category/Exception/FailedToDeleteCategoryException.php](src/Core/Domain/Category/Exception/FailedToDeleteCategoryException.php)
- [src/Core/Domain/Category/Query/GetCategoriesTree.php](src/Core/Domain/Category/Query/GetCategoriesTree.php)
- [src/Core/Domain/Category/QueryHandler/GetCategoriesTreeHandlerInterface.php](src/Core/Domain/Category/QueryHandler/GetCategoriesTreeHandlerInterface.php)
- [src/Core/Domain/Category/QueryResult/CategoryForTree.php](src/Core/Domain/Category/QueryResult/CategoryForTree.php)
- [src/Core/Form/IdentifiableObject/DataHandler/CarrierFormDataHandler.php](src/Core/Form/IdentifiableObject/DataHandler/CarrierFormDataHandler.php)
- [src/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProvider.php](src/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProvider.php)
- [src/Core/Grid/Data/Factory/StoreGridDataFactory.php](src/Core/Grid/Data/Factory/StoreGridDataFactory.php)
- [src/Core/Grid/Definition/Factory/CustomerGroupsGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/CustomerGroupsGridDefinitionFactory.php)
- [src/Core/Grid/Definition/Factory/StoreGridDefinitionFactory.php](src/Core/Grid/Definition/Factory/StoreGridDefinitionFactory.php)
- [src/Core/Grid/Query/CustomerGroupsQueryBuilder.php](src/Core/Grid/Query/CustomerGroupsQueryBuilder.php)
- [src/Core/Grid/Query/StoreQueryBuilder.php](src/Core/Grid/Query/StoreQueryBuilder.php)
- [src/Core/Search/Filters/StoreFilters.php](src/Core/Search/Filters/StoreFilters.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/CustomerGroupsController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/CustomerGroupsController.php)
- [src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/StoreController.php](src/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/StoreController.php)
- [src/PrestaShopBundle/Controller/Admin/Improve/Shipping/CarrierController.php](src/PrestaShopBundle/Controller/Admin/Improve/Shipping/CarrierController.php)
- [src/PrestaShopBundle/Form/Admin/Improve/Shipping/Carrier/ShippingLocationsAndCostsType.php](src/PrestaShopBundle/Form/Admin/Improve/Shipping/Carrier/ShippingLocationsAndCostsType.php)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/customer_groups.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/customer_groups.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/customer_preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/customer_preferences.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/maintenance.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/maintenance.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/order_preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/order_preferences.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/preferences.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/preferences.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/stores.yml](src/PrestaShopBundle/Resources/config/routing/admin/configure/shop_parameters/stores.yml)
- [src/PrestaShopBundle/Resources/config/routing/admin/improve/shipping/carriers.yml](src/PrestaShopBundle/Resources/config/routing/admin/improve/shipping/carriers.yml)
- [src/PrestaShopBundle/Resources/config/services/adapter/carrier.yml](src/PrestaShopBundle/Resources/config/services/adapter/carrier.yml)
- [src/PrestaShopBundle/Resources/config/services/core/category.yml](src/PrestaShopBundle/Resources/config/services/core/category.yml)
- [src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/CustomerSettings/Groups/index.html.twig](src/PrestaShopBundle/Resources/views/Admin/Configure/ShopParameters/CustomerSettings/Groups/index.html.twig)
- [tests/Integration/Behaviour/Features/Context/AbstractPrestaShopFeatureContext.php](tests/Integration/Behaviour/Features/Context/AbstractPrestaShopFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/CartAwareTrait.php](tests/Integration/Behaviour/Features/Context/CartAwareTrait.php)
- [tests/Integration/Behaviour/Features/Context/CategoryFeatureContext.php](tests/Integration/Behaviour/Features/Context/CategoryFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php](tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/AbstractConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/AbstractConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/PackConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/PackConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/RoundingModeConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/RoundingModeConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Configuration/RoundingTypeConfigurationFeatureContext.php](tests/Integration/Behaviour/Features/Context/Configuration/RoundingTypeConfigurationFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/ContextFeatureContext.php](tests/Integration/Behaviour/Features/Context/ContextFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Domain/CategoryFeatureContext.php](tests/Integration/Behaviour/Features/Context/Domain/CategoryFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/SharedStorage.php](tests/Integration/Behaviour/Features/Context/SharedStorage.php)
- [tests/Integration/Behaviour/Features/Context/SpecificPriceRuleFeatureContext.php](tests/Integration/Behaviour/Features/Context/SpecificPriceRuleFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/SqlManagerFeatureContext.php](tests/Integration/Behaviour/Features/Context/SqlManagerFeatureContext.php)
- [tests/Integration/Behaviour/Features/Context/Util/CategoryTreeIterator.php](tests/Integration/Behaviour/Features/Context/Util/CategoryTreeIterator.php)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/Ranges/carrier_ranges.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/Ranges/carrier_ranges.feature)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_position.feature](tests/Integration/Behaviour/Features/Scenario/Carrier/carrier_position.feature)
- [tests/Integration/Behaviour/Features/Scenario/Category/category_management.feature](tests/Integration/Behaviour/Features/Scenario/Category/category_management.feature)
- [tests/Integration/Behaviour/Features/Scenario/Database/sql_manager.feature](tests/Integration/Behaviour/Features/Scenario/Database/sql_manager.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_add_payment.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_add_payment.feature)
- [tests/Integration/Behaviour/Features/Scenario/Order/order_currency.feature](tests/Integration/Behaviour/Features/Scenario/Order/order_currency.feature)
- [tests/Integration/Behaviour/Features/Scenario/Product/category_tree.feature](tests/Integration/Behaviour/Features/Scenario/Product/category_tree.feature)
- [tests/Integration/Behaviour/behat.yml](tests/Integration/Behaviour/behat.yml)
- [tests/Integration/Behaviour/bootstrap.php](tests/Integration/Behaviour/bootstrap.php)
- [tests/Integration/Core/Form/IdentifiableObject/Handler/FormHandlerChecker.php](tests/Integration/Core/Form/IdentifiableObject/Handler/FormHandlerChecker.php)
- [tests/Integration/Core/Form/IdentifiableObject/Handler/FormHandlerFactory.php](tests/Integration/Core/Form/IdentifiableObject/Handler/FormHandlerFactory.php)
- [tests/Integration/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/StoreControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Admin/Configure/ShopParameters/StoreControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Exception/VariableNotFoundException.php](tests/Integration/PrestaShopBundle/Controller/Exception/VariableNotFoundException.php)
- [tests/Integration/PrestaShopBundle/Controller/FormFiller/FormChecker.php](tests/Integration/PrestaShopBundle/Controller/FormFiller/FormChecker.php)
- [tests/Integration/PrestaShopBundle/Controller/FormFiller/FormFiller.php](tests/Integration/PrestaShopBundle/Controller/FormFiller/FormFiller.php)
- [tests/Integration/PrestaShopBundle/Controller/FormGridControllerTestCase.php](tests/Integration/PrestaShopBundle/Controller/FormGridControllerTestCase.php)
- [tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php](tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/CombinationControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/CombinationControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/FeatureControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/FeatureControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/MultiShopProductControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/MultiShopProductControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/ProductControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/ProductControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/Sell/Customer/Address/AddressControllerTest.php](tests/Integration/PrestaShopBundle/Controller/Sell/Customer/Address/AddressControllerTest.php)
- [tests/Integration/PrestaShopBundle/Controller/TestEntityDTO.php](tests/Integration/PrestaShopBundle/Controller/TestEntityDTO.php)
- [tests/Integration/PrestaShopBundle/Controller/TestEntityDTOCollection.php](tests/Integration/PrestaShopBundle/Controller/TestEntityDTOCollection.php)
- [tests/Resources/Resetter/StoreResetter.php](tests/Resources/Resetter/StoreResetter.php)
- [tests/TestCase/SymfonyIntegrationTestCase.php](tests/TestCase/SymfonyIntegrationTestCase.php)
- [tests/Unit/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProviderTest.php](tests/Unit/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProviderTest.php)

</details>



## Purpose and Scope

This document covers the unit and integration testing infrastructure for PrestaShop's backend PHP code, focusing on testing business logic, data providers, command handlers, and controller/grid integration suites. It details the methodologies used to verify the Domain and Adapter layers, including PHPUnit for unit/integration tests and Behat for Behavior-Driven Development (BDD).

Sources: `[tests/Integration/Behaviour/behat.yml:1-50]()`, `[tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php:1-50]()`

---

## Testing Frameworks and Stack

PrestaShop utilizes two primary frameworks for backend testing:

| Framework | Type | Primary Use Case |
|-----------|------|------------------|
| **PHPUnit** | Unit / Integration | Testing individual classes, CQRS handlers, form data providers, and Symfony controllers (`FormGridControllerTestCase`). |
| **Behat** | Integration (BDD) | Testing complex business flows and domain behavior across multiple suites via feature scenarios. |

### Key Testing Components

*   **Command/Query Bus:** Central to testing the CQRS architecture. Tests often mock the bus to isolate handlers or use a real bus in integration scenarios.
*   **Shared Storage:** A mechanism used in Behat tests to pass entity IDs (like `$productReference` or `$orderReference`) between steps (`Tests\Integration\Behaviour\Features\Context\SharedStorage`). `[tests/Integration/Behaviour/Features/Context/SharedStorage.php:1-30]()`
*   **Context State Manager:** Used in handlers and tests to simulate specific shop, language, or employee contexts without leaking state. `[tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php:144-164]()`

Sources: `[tests/Integration/Behaviour/behat.yml:1-127]()`, `[tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php:144-164]()`

---

## Integration Testing with Behat and Domain Contexts

Behat executes integration suites defined in `tests/Integration/Behaviour/behat.yml`. Each suite targets specific domain behaviors (e.g., `category`, `carrier`, `order`, `customer`) by combining common and domain-specific context classes.

### Natural Language Space to Code Entity Space: Behat Execution Flow

The following diagram bridges natural language feature specifications (`.feature` files) to concrete PHP test context classes and domain query/command handlers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FeatureFile["category_management.feature"]
        Scenario["Scenario: Add new category"]
    end

    subgraph "Behat Configuration Space"
        BehatYaml["behat.yml [suite: category]"]
    end

    subgraph "Code Entity Space"
        CommonCtx["CommonFeatureContext.php"]
        CatCtx["CategoryFeatureContext.php"]
        GetTree["GetCategoriesTree.php"]
        AddCmd["AddCategoryCommand.php"]
    end

    FeatureFile -->|Loaded by| BehatYaml
    Scenario -->|Interpreted by| CatCtx
    CatCtx -->|Extends| CommonCtx
    CatCtx -->|Dispatches| GetTree
    CatCtx -->|Dispatches| AddCmd
```

Sources: `[tests/Integration/Behaviour/behat.yml:99-113]`, `[tests/Integration/Behaviour/Features/Context/Domain/CategoryFeatureContext.php:41-69]()`, `[tests/Integration/Behaviour/Features/Scenario/Category/category_management.feature:1-46]()`

### Scenario Structure and Contexts

Scenarios leverage Behat `TableNode` structures to populate commands. For instance, `CategoryFeatureContext` maps Gherkin table rows to properties for `AddCategoryCommand` or `EditCategoryCommand`.

```php
// Mapping table inputs in CategoryFeatureContext
public function editCategory(string $categoryReference, TableNode $table)
{
    $command = new EditCategoryCommand(SharedStorage::getStorage()->get($categoryReference));
    $this->fillEditCommandWithData($command, $table);
    $this->getCommandBus()->handle($command);
}
```

Sources: `[tests/Integration/Behaviour/Features/Context/Domain/CategoryFeatureContext.php:93-125]()`, `[tests/Integration/Behaviour/Features/Scenario/Category/category_management.feature:26-65]()`

---

## Controller and Grid Integration Testing

Integration tests for back-office controllers inherit from `Tests\Integration\PrestaShopBundle\Controller\FormGridControllerTestCase` and use Symfony's `KernelBrowser` to test HTTP request lifecycles, form submissions, and data grids.

### Natural Language Space to Code Entity Space: Grid Controller Test Architecture

```mermaid
graph TD
    subgraph "Test Execution Space"
        TestCase["ProductControllerTest.php"]
        BaseTestCase["GridControllerTestCase.php"]
        SymfonyTestCase["SymfonyIntegrationTestCase.php"]
    end

    subgraph "Symfony Components Space"
        Client["KernelBrowser $client"]
        Router["RouterInterface $router"]
        Crawler["Symfony\Component\DomCrawler\Crawler"]
    end

    subgraph "PrestaShop Entities & UI"
        GridFactory["CustomerGroupsGridDefinitionFactory.php"]
        Resetter["ProductResetter.php"]
        DatabaseDump["DatabaseDump::restoreTables()"]
    end

    TestCase -->|Extends| BaseTestCase
    BaseTestCase -->|Extends| SymfonyTestCase
    BaseTestCase -->|Uses| Client
    BaseTestCase -->|Uses| Router
    BaseTestCase -->|Parses HTML| Crawler
    BaseTestCase -->|Restores state via| DatabaseDump
    TestCase -->|Resets via| Resetter
```

Sources: `[tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/ProductControllerTest.php:23-40]()`, `[tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php:21-58]()`

### Lifecycle of Grid Controller Tests

1.  **Setup & Tear Down:** `GridControllerTestCase::setUpBeforeClass()` restores required tables like `admin_filter` using `DatabaseDump::restoreTables()` [tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php:40-50]().
2.  **Authentication:** `setUp()` authenticates the test employee user via `LoginTrait` [tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php:52-58]().
3.  **Entity Verification:** Methods like `testIndex()`, `testCreate()`, and `testEdit()` fetch grid HTML elements, assert row counts, and submit form payloads directly through the `KernelBrowser` `[tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/ProductControllerTest.php:42-143]()`.

Sources: `[tests/Integration/PrestaShopBundle/Controller/GridControllerTestCase.php:21-171]()`, `[tests/Integration/PrestaShopBundle/Controller/Sell/Catalog/ProductControllerTest.php:23-143]()`

---

## Testing Repositories and Data Persistence

Data persistence and multi-shop integrity are verified via integration tests that interact with Doctrine `Connection` instances and ObjectModel repositories such as `PrestaShop\PrestaShop\Adapter\Carrier\Repository\CarrierRepository`.

### Carrier Repository Operations

The `CarrierRepository` manages multi-shop object models, enforcing database constraints and handling duplications when orders are linked to carriers.

```php
// Duplicate check and versioning inside CarrierRepository
public function getEditableOrNewVersion(CarrierId $carrierId): Carrier
{
    if ($this->getOrdersCount($carrierId) === 0) {
        return $this->get($carrierId);
    }
    $carrier = $this->get($carrierId);
    /** @var Carrier $newCarrier */
    $newCarrier = $carrier->duplicateObject();
    $carrier->deleted = true;
    $this->partiallyUpdateObjectModel($carrier, ['deleted'], CannotUpdateCarrierException::class);
    return $newCarrier;
}
```

Sources: `[src/Adapter/Carrier/Repository/CarrierRepository.php:34-182]()`, `[tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:37-146]()`

---

## Unit Testing Data Providers and Form Handlers

Unit tests isolate Symfony form data providers and domain command handlers by mocking dependencies like repositories, command buses, and configuration interfaces.

### Key Unit Testing Targets

*   **Form Data Providers:** Verify that domain query results (e.g., `EditableCarrier`, `EditableCategory`) correctly hydrate flat form arrays.
*   **Command Handlers:** Ensure proper orchestration between legacy `ObjectModel` instances and modern CQRS handlers without requiring full HTTP roundtrips.

Sources: `[tests/Unit/Core/Form/IdentifiableObject/DataProvider/CarrierFormDataProviderTest.php:1-1()]`, `[src/Adapter/Carrier/CommandHandler/EditCarrierHandler.php:1-1()]`

---

## Testing Utilities and State Management

### Shared Storage (Behat)

In Behat scenarios, test references (e.g., `carrier1`, `category1`) are mapped to real database integer IDs using `Tests\Integration\Behaviour\Features\Context\SharedStorage`.

```php
// Storing a reference in CarrierFeatureContext
$this->getSharedStorage()->set($reference, $carrierId->getValue());
```

Sources: `[tests/Integration/Behaviour/Features/Context/SharedStorage.php:1-35]()`, `[tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:114-114]()`

### Database Dumps and Resettable Resources

To prevent state leakage between feature runs or integration test classes, PrestaShop utilizes cleanup helpers and database dump restoration hooks (`Tests\Resources\DatabaseDump`, `CarrierResetter`, `ProductResetter`) [tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php:169-188]().

Sources: `[tests/Integration/Behaviour/Features/Context/CommonFeatureContext.php:169-258]()`, `[tests/Integration/Behaviour/Features/Context/Domain/Carrier/CarrierFeatureContext.php:40-46]()`

---

## Summary of Test Suites

| Suite Name | Feature Path | Primary Context Classes |
|------------|--------------|-------------------------|
| `category` | `Features/Scenario/Category` | `CategoryFeatureContext`, `CommonFeatureContext`, `LanguageFeatureContext` [tests/Integration/Behaviour/behat.yml:99-113]() |
| `carrier` | `Features/Scenario/Carrier` | `CarrierFeatureContext`, `CommonFeatureContext` [tests/Integration/Behaviour/behat.yml:1-10]() |
| `order` | `Features/Scenario/Order` | `OrderFeatureContext`, `CartFeatureContext`, `CustomerFeatureContext` [tests/Integration/Behaviour/behat.yml:68-127]() |
| `customer` | `Features/Scenario/Customer` | `CustomerFeatureContext`, `RiskFeatureContext` [tests/Integration/Behaviour/behat.yml:68-78]() |

Sources: `[tests/Integration/Behaviour/behat.yml:1-127]()`

---

# Page: CI/CD Workflows and Code Quality

# CI/CD Workflows and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.docker/Dockerfile](.docker/Dockerfile)
- [.docker/docker_run_git.sh](.docker/docker_run_git.sh)
- [.docker/install/database.sh](.docker/install/database.sh)
- [.docker/wait-for-it.sh](.docker/wait-for-it.sh)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup-env-export-logs/action.yml](.github/actions/setup-env-export-logs/action.yml)
- [.github/actions/setup-env/action.yml](.github/actions/setup-env/action.yml)
- [.github/release-bootstrap/transform-core.sh](.github/release-bootstrap/transform-core.sh)
- [.github/workflows/api-module.yml](.github/workflows/api-module.yml)
- [.github/workflows/behaviour.yml](.github/workflows/behaviour.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/create_diff_for_autoupgrade_pr_label.yml](.github/workflows/create_diff_for_autoupgrade_pr_label.yml)
- [.github/workflows/cron_create_merge_prs.yml](.github/workflows/cron_create_merge_prs.yml)
- [.github/workflows/cron_docker_build.yml](.github/workflows/cron_docker_build.yml)
- [.github/workflows/cron_js_routing.yml](.github/workflows/cron_js_routing.yml)
- [.github/workflows/cron_nightly_build.yml](.github/workflows/cron_nightly_build.yml)
- [.github/workflows/cron_nightly_tests_reusable.yml](.github/workflows/cron_nightly_tests_reusable.yml)
- [.github/workflows/cron_php_update_modules.yml](.github/workflows/cron_php_update_modules.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly_tests_follow_up.yml](.github/workflows/nightly_tests_follow_up.yml)
- [.github/workflows/notify_for_autoupgrade_pr_label.yml](.github/workflows/notify_for_autoupgrade_pr_label.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release-workflow.yml](.github/workflows/release-workflow.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/symfony-console.yml](.github/workflows/symfony-console.yml)
- [.github/workflows/ui_tests_code_checks.yml](.github/workflows/ui_tests_code_checks.yml)
- [.github/workflows/validate-pr-metadata.yml](.github/workflows/validate-pr-metadata.yml)
- [.github/workflows/verify_autoupgrade_label_and_approvals.yml](.github/workflows/verify_autoupgrade_label_and_approvals.yml)
- [.github/workflows/verify_diff_for_autoupgrade_pr_label.yml](.github/workflows/verify_diff_for_autoupgrade_pr_label.yml)
- [.github/workflows/workflow-matrix-generator.yml](.github/workflows/workflow-matrix-generator.yml)
- [.github/workflows/workflow-matrix/complete-php-versions.json](.github/workflows/workflow-matrix/complete-php-versions.json)
- [.github/workflows/workflow-matrix/complete-sanity-matrix.json](.github/workflows/workflow-matrix/complete-sanity-matrix.json)
- [.github/workflows/workflow-matrix/default-php-versions.json](.github/workflows/workflow-matrix/default-php-versions.json)
- [.github/workflows/workflow-matrix/default-sanity-matrix.json](.github/workflows/workflow-matrix/default-sanity-matrix.json)
- [.gitignore](.gitignore)
- [.header-stamp-config.yml](.header-stamp-config.yml)
- [.header-stamp-osl3-license.txt](.header-stamp-osl3-license.txt)
- [Makefile](Makefile)
- [admin-dev/themes/new-theme/js/vue/components/grouped-item-collection/types.d.ts](admin-dev/themes/new-theme/js/vue/components/grouped-item-collection/types.d.ts)
- [classes/ConfigurationTest.php](classes/ConfigurationTest.php)
- [docker-compose.mariadb.yml](docker-compose.mariadb.yml)
- [docker-compose.override.yml.dist](docker-compose.override.yml.dist)
- [docker-compose.yml](docker-compose.yml)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [install-dev/controllers/http/system.php](install-dev/controllers/http/system.php)
- [src/Core/Foundation/Exception/InvalidVersionException.php](src/Core/Foundation/Exception/InvalidVersionException.php)
- [src/Core/Foundation/Version.php](src/Core/Foundation/Version.php)
- [src/PrestaShopBundle/Resources/views/base.html.twig](src/PrestaShopBundle/Resources/views/base.html.twig)
- [tests/Unit/Core/Foundation/VersionTest.php](tests/Unit/Core/Foundation/VersionTest.php)
- [themes/webpack.config.js](themes/webpack.config.js)
- [tools/assets/build.sh](tools/assets/build.sh)
- [tools/assets/wait-build.sh](tools/assets/wait-build.sh)
- [tools/build/.gitignore](tools/build/.gitignore)
- [tools/build/CreateRelease.php](tools/build/CreateRelease.php)
- [tools/build/Exception/BuildException.php](tools/build/Exception/BuildException.php)
- [tools/build/Library/ConsoleWriter.php](tools/build/Library/ConsoleWriter.php)
- [tools/build/Library/InstallUnpacker/classes/BasicFileCache.php](tools/build/Library/InstallUnpacker/classes/BasicFileCache.php)
- [tools/build/Library/InstallUnpacker/classes/ConfigurationValidator.php](tools/build/Library/InstallUnpacker/classes/ConfigurationValidator.php)
- [tools/build/Library/InstallUnpacker/classes/Download.php](tools/build/Library/InstallUnpacker/classes/Download.php)
- [tools/build/Library/InstallUnpacker/classes/InstallManager.php](tools/build/Library/InstallUnpacker/classes/InstallManager.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotDownloadLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotDownloadLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotInstallLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotInstallLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotUnzipLatestVersionException.php](tools/build/Library/InstallUnpacker/classes/PrestashopCouldNotUnzipLatestVersionException.php)
- [tools/build/Library/InstallUnpacker/classes/Unzip.php](tools/build/Library/InstallUnpacker/classes/Unzip.php)
- [tools/build/Library/InstallUnpacker/classes/VersionNumber.php](tools/build/Library/InstallUnpacker/classes/VersionNumber.php)
- [tools/build/Library/InstallUnpacker/compile.php](tools/build/Library/InstallUnpacker/compile.php)
- [tools/build/Library/InstallUnpacker/content/IBMPlexSans-Regular.ttf](tools/build/Library/InstallUnpacker/content/IBMPlexSans-Regular.ttf)
- [tools/build/Library/InstallUnpacker/content/installer-static.png](tools/build/Library/InstallUnpacker/content/installer-static.png)
- [tools/build/Library/InstallUnpacker/content/installer.gif](tools/build/Library/InstallUnpacker/content/installer.gif)
- [tools/build/Library/InstallUnpacker/content/jquery-2.2.3.min.js](tools/build/Library/InstallUnpacker/content/jquery-2.2.3.min.js)
- [tools/build/Library/InstallUnpacker/content/js-runner.js](tools/build/Library/InstallUnpacker/content/js-runner.js)
- [tools/build/Library/InstallUnpacker/content/style.css](tools/build/Library/InstallUnpacker/content/style.css)
- [tools/build/Library/InstallUnpacker/index_template.php](tools/build/Library/InstallUnpacker/index_template.php)
- [tools/build/Library/ReleaseCreator.php](tools/build/Library/ReleaseCreator.php)
- [tools/build/Library/Version.php](tools/build/Library/Version.php)
- [tools/build/README.md](tools/build/README.md)
- [tools/build/composer.json](tools/build/composer.json)
- [tools/build/composer.lock](tools/build/composer.lock)
- [tools/build/phpunit.xml](tools/build/phpunit.xml)
- [tools/build/pre-installer-diagram-src.xml](tools/build/pre-installer-diagram-src.xml)
- [tools/build/pre-installer-diagram.jpg](tools/build/pre-installer-diagram.jpg)
- [tools/build/tests/Unit/Library/InstallUnpacker/classes/VersionNumberTest.php](tools/build/tests/Unit/Library/InstallUnpacker/classes/VersionNumberTest.php)
- [tools/build/tests/Unit/Library/ReleaseCreatorTest.php](tools/build/tests/Unit/Library/ReleaseCreatorTest.php)
- [webservice/index.php](webservice/index.php)

</details>



## Purpose and Scope
This document outlines the Continuous Integration and Continuous Delivery (CI/CD) pipelines, static code analysis tools, linting workflows, nightly test schedules, and release automation machinery used within the PrestaShop repository. It provides technical details on how GitHub Actions orchestrates code validation, how PHPStan and PHP-CS-Fixer enforce code standards, how nightly test campaigns execute via reusable workflows, and how release packages are generated via build scripts.

---

## 1. GitHub Actions Workflows & Pipeline Architecture
PrestaShop relies extensively on GitHub Actions for validating pull requests, pushes, and scheduled cron jobs. The primary workflow definitions reside in `.github/workflows/`. 

The PHP validation workflow (`.github/workflows/php.yml`) executes three main jobs in parallel or sequence:
1. **`php-cs-fixer`**: Runs code style formatting checks and composer normalization (`.github/workflows/php.yml:12-49`).
2. **`workflow_matrix_generator`**: Dynamically generates PHP and database version matrices (`.github/workflows/php.yml:51-55`).
3. **`phpstan`**: Executes static analysis across matrix PHP versions (`.github/workflows/php.yml:56-96`).
4. **`phpunit`**: Executes unit test suites (`.github/workflows/php.yml:97-143`).

Similarly, integration tests are managed by `.github/workflows/integration.yml` [ .github/workflows/integration.yml:1-28 ], and UI sanity checks are governed by `.github/workflows/sanity.yml` [ .github/workflows/sanity.yml:1-30 ].

```mermaid
graph TD
    PR["Pull Request / Push event"] --> PHP_Workflow[".github/workflows/php.yml"]
    PR --> Sanity_Workflow[".github/workflows/sanity.yml"]
    PR --> Integration_Workflow[".github/workflows/integration.yml"]

    PHP_Workflow --> CSFixer["php-cs-fixer job"]
    PHP_Workflow --> MatrixGen["workflow_matrix_generator job"]
    MatrixGen --> PHPStan["phpstan job"]
    MatrixGen --> PHPUnit["phpunit job"]

    Sanity_Workflow --> SanityJob["Sanity Matrix Job"]
    Integration_Workflow --> IntegrationJob["Integration Tests Job"]

    subCode1[".github/workflows/php.yml"]
    subCode2[".github/workflows/sanity.yml"]
    subCode3[".github/workflows/workflow-matrix-generator.yml"]
```
*Figure 1: GitHub Actions validation pipeline architecture mapping event triggers to workflow jobs.*

Sources: `[.github/workflows/php.yml:1-143]`, `[.github/workflows/sanity.yml:1-30]`, `[.github/workflows/integration.yml:1-28]`

---

## 2. Code Quality & Static Analysis Configuration
Code quality enforcement relies heavily on `php-cs-fixer`, `ergebnis/composer-normalize`, and `phpstan`. 

In `.github/workflows/php.yml`, code style verification runs via:
```yaml
- name: Run PHPCSFixer
  run: ./vendor/bin/php-cs-fixer fix --dry-run --diff

- name: Run ergebnis/composer-normalize
  run: composer normalize --dry-run --no-check-lock
```
*(Source: `[.github/workflows/php.yml:44-48]()`)*

Static analysis via PHPStan runs against a specific configuration file `phpstan.neon.dist`:
```yaml
- name: Run phpstan
  run: ./vendor/bin/phpstan analyse -c phpstan.neon.dist
```
*(Source: `[.github/workflows/php.yml:95-96]()`)*

```mermaid
graph TD
    CodeCommit["Code Commit"] --> ValidateComposer["composer validate --strict"]
    ValidateComposer --> RunCSFixer["vendor/bin/php-cs-fixer fix --dry-run"]
    ValidateComposer --> RunNormalize["composer normalize --dry-run"]
    ValidateComposer --> RunPHPStan["vendor/bin/phpstan analyse -c phpstan.neon.dist"]

    RunCSFixer --> StyleCheck["Style Compliance"]
    RunNormalize --> ComposerCheck["Composer.json Normalization"]
    RunPHPStan --> StaticAnalysis["Type & Static Consistency"]

    subEntity1[".github/workflows/php.yml"]
    subEntity2["phpstan.neon.dist"]
```
*Figure 2: Code quality check execution flow.*

Sources: `[.github/workflows/php.yml:38-96]`, `[classes/ConfigurationTest.php:120-160]()`

---

## 3. Nightly Test Cron Workflows
Nightly operations and scheduled UI test campaigns are managed by reusable workflows such as `.github/workflows/cron_nightly_tests_reusable.yml` [ .github/workflows/cron_nightly_tests_reusable.yml:1-43 ]. 

The workflow splits execution into two core stages:
1. **`campaigns`**: Checks out the target branch sparse-checkout of `tests/UI/package.json` [ .github/workflows/cron_nightly_tests_reusable.yml:50-62 ], evaluates candidate test suites against available npm scripts [ .github/workflows/cron_nightly_tests_reusable.yml:79-150 ], and exports a dynamic JSON matrix array of valid campaigns [ .github/workflows/cron_nightly_tests_reusable.yml:164-165 ].
2. **`test`**: Runs each resolved campaign concurrently using a matrix strategy [ .github/workflows/cron_nightly_tests_reusable.yml:168-176 ].

Additionally, automated maintenance crons like package updates run daily via `.github/workflows/cron_php_update_modules.yml` [ .github/workflows/cron_php_update_modules.yml:1-22 ].

```mermaid
graph TD
    CronTrigger["Schedule / Workflow Call"] --> CampaignJob["campaigns job"]
    CampaignJob --> CheckoutPackage["Checkout tests/UI/package.json"]
    CheckoutPackage --> EvaluateScripts["Parse CANDIDATES vs package.json scripts"]
    EvaluateScripts --> OutputMatrix["Output JSON campaigns array"]
    OutputMatrix --> TestJob["test job (matrix strategy)"]
    TestJob --> RunPlaywright["Execute Playwright UI Test Campaign"]

    subEntity1[".github/workflows/cron_nightly_tests_reusable.yml"]
    subEntity2[".github/workflows/cron_php_update_modules.yml"]
```
*Figure 3: Nightly test campaign resolution and parallel execution flow.*

Sources: `[.github/workflows/cron_nightly_tests_reusable.yml:1-196]`, `[.github/workflows/cron_php_update_modules.yml:1-42]`

---

## 4. Release Automation & Build Tooling
Release packages are constructed using PHP-based automation scripts located under `tools/build/`. The central class responsible for orchestrating package creation is `ReleaseCreator` (`tools/build/Library/ReleaseCreator.php`) [ tools/build/Library/ReleaseCreator.php:12-20 ].

The `ReleaseCreator` defines strict exclusion lists for files, folders, and patterns to strip development dependencies, test folders, and IDE configurations from official distribution zips:
* **`filesRemoveList`**: Removes development files like `.php-cs-fixer.dist.php`, `.gitignore`, and builder configs [ tools/build/Library/ReleaseCreator.php:55-64 ].
* **`patternsRemoveList`**: Regular expression filters removing unit test suites, VCS directories (`.git`), markdown documents, and source-level AI assistant configuration files [ tools/build/Library/ReleaseCreator.php:78-164 ].

```mermaid
graph TD
    StartBuild["CreateRelease.php entry point"] --> InitCreator["Instantiate ReleaseCreator"]
    InitCreator --> CopyFiles["Copy project files to temp directory"]
    CopyFiles --> FilterFiles["Apply filesRemoveList & patternsRemoveList"]
    FilterFiles --> RemoveDev["Strip tests/, .git, dev assets, vendor tests"]
    RemoveDev --> CompileInstaller["Package into prestashop.zip"]
    CompileInstaller --> OutputRelease["Store in tools/build/releases/"]

    subEntity1["tools/build/Library/ReleaseCreator.php"]
    subEntity2["tools/build/CreateRelease.php"]
```
*Figure 4: Release creation and asset pruning workflow.*

Sources: `[tools/build/Library/ReleaseCreator.php:1-164]`

---

## 5. Local Development & Docker Integration
Local validation and development environments are containerized via `docker-compose.yml` and `.docker/docker_run_git.sh`. 

The `prestashop-git` service coordinates database waiting logic, NVM/Node.js provisioning, Composer dependency installation, asset compilation via `tools/assets/build.sh`, and optional automatic PrestaShop CLI installation [ docker-compose.yml:18-60, .docker/docker_run_git.sh:37-148 ].

```mermaid
graph TD
    DockerUp["docker compose up"] --> StartMySQL["Start mysql:8.4 container"]
    DockerUp --> StartPS["Start prestashop-git container"]
    StartPS --> WaitForMySQL["Wait for mysql via wait-for-it.sh"]
    WaitForMySQL --> RunScript[".docker/docker_run_git.sh"]
    RunScript --> InstallNode["Install Node via NVM"]
    RunScript --> RunComposer["Run composer install"]
    RunScript --> BuildAssets["Build frontend assets tools/assets/build.sh"]
    BuildAssets --> CheckInstall{"PS_INSTALL_AUTO == 1?"}
    CheckInstall -->|Yes| CLIInstall["Run install-dev/index_cli.php"]
    CheckInstall -->|No| Ready["Environment Ready"]

    subEntity1["docker-compose.yml"]
    subEntity2[".docker/docker_run_git.sh"]
    subEntity3["install-dev/index_cli.php"]
```
*Figure 5: Local container initialization and automated installation data flow.*

Sources: `[docker-compose.yml:1-60]`, `[.docker/docker_run_git.sh:37-152]`, `[install-dev/controllers/http/system.php:1-43]`

---

# Page: Glossary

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