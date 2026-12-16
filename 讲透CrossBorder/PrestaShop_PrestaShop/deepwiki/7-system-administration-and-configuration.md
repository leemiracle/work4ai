<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 7 System Administration and Configuration · fetched 2026-11-17 -->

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

