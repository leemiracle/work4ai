<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 2 Core System · fetched 2026-11-17 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/2021_05_06_command_bus_unification.md](adr/2021_05_06_command_bus_unification.md)
- [config/bundles.php](config/bundles.php)
- [src/Sylius/Bundle/AdminBundle/test/config/bundles.php](src/Sylius/Bundle/AdminBundle/test/config/bundles.php)
- [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php](src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php)
- [src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php](src/Sylius/Bundle/ApiBundle/tests/Application/config/bundles.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionApplicatorCriteria.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsCatalogPromotionPriceCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsEntityObserver.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemUnitsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php](src/Sylius/Bundle/CoreBundle/Attribute/AsOrderItemsTaxesApplicator.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php](src/Sylius/Bundle/CoreBundle/Attribute/AsProductVariantMapProvider.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php](src/Sylius/Bundle/CoreBundle/Attribute/AsTaxCalculationStrategy.php)
- [src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php](src/Sylius/Bundle/CoreBundle/Attribute/AsUriBasedSectionResolver.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculator.php)
- [src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php](src/Sylius/Bundle/CoreBundle/Calculator/DelayStampCalculatorInterface.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Compiler/CheckStatisticsOrdersTotalsProviderTypePass.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php](src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/CatalogPromotionFixture.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionActionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php](src/Sylius/Bundle/CoreBundle/Fixture/Factory/CatalogPromotionScopeExampleFactory.php)
- [src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php](src/Sylius/Bundle/CoreBundle/Fixture/ProductAssociationFixture.php)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml](src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/fixtures/promotion.yaml)
- [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml)
- [src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php](src/Sylius/Bundle/CoreBundle/Validator/Constraints/AllowedImageMimeTypesValidator.php)
- [src/Sylius/Bundle/CoreBundle/test/config/bundles.php](src/Sylius/Bundle/CoreBundle/test/config/bundles.php)
- [src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml](src/Sylius/Bundle/PaymentBundle/Resources/config/app/messenger.yaml)
- [symfony.lock](symfony.lock)

</details>



The **Core System** is the central integration layer of Sylius, orchestrating over 20 specialized bundles and components to create a unified e-commerce platform. It serves as the "glue" that connects domain-specific logic (like Orders or Products) with cross-cutting infrastructure concerns such as the service container, async processing, and state machines.

## Purpose and Integration

The Core System bridges the gap between pure business logic and the Symfony framework. It is primarily represented by the `SyliusCoreBundle` and the `Sylius\Component\Core` namespace.

*   **Orchestration**: It manages the dependencies between specialized bundles (e.g., ensuring `TaxationBundle` and `ShippingBundle` work together during checkout).
*   **Infrastructure**: It provides the base configuration for persistence (Doctrine), messaging (Messenger), and file storage (Flysystem).
*   **Cross-cutting Concerns**: It handles platform-wide features like multi-channel support, currency switching, and image uploading.

### System Orchestration Map
The following diagram associates high-level system responsibilities with their corresponding code entities within the Core System.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Integration["Bundle Orchestration"]
        Config["Service Configuration"]
        Async["Async Processing"]
        Flow["Business Workflows"]
    end

    subgraph "Code Entity Space"
        CB["SyliusCoreBundle"]
        CE["SyliusCoreExtension"]
        MB["messenger.yaml"]
        SM["winzou_state_machine.php"]
    end

    Integration -.-> CB
    Config -.-> CE
    Async -.-> MB
    Flow -.-> SM

    CB --> CE
    CE -- "loads" --> [src/Sylius/Bundle/CoreBundle/Resources/config/services.php]
    MB -- "defines" --> CommandBus["sylius.command_bus"]
```
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:58-67](), [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:38-41]()

## Core Bundle Infrastructure

The `SyliusCoreBundle` is the primary integration point. Its extension class, `SyliusCoreExtension`, dynamically configures the system based on the provided `driver` (defaulting to Doctrine ORM) and manages the registration of core resources.

### Key Infrastructure Components
*   **Resource Registration**: Automatically registers models like `ChannelPricing`, `ProductImage`, and `TaxonImage` [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:28-40]().
*   **Persistence**: Configures Doctrine DQL functions for date handling (e.g., `DATE_FORMAT`, `MONTH`, `WEEK`) [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:49-56]().
*   **File Storage**: Integrates `Flysystem` for media management, defaulting to a local adapter pointing to `%sylius_core.images_dir%` [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:58-64]().
*   **Image Processing**: Configures `LiipImagineBundle` filters (small, medium, large) for generating product thumbnails [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:66-94]().

Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:65-67](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/Configuration.php:57-60]()

## Sub-System Overviews

The Core System delegates specific responsibilities to the following sub-systems. Detailed documentation is available in their respective child pages.

### [Bundle System](#2.1)
Sylius is composed of 20+ specialized bundles. The `SyliusCoreBundle` prepends configuration to these bundles (e.g., `sylius_addressing`, `sylius_order`, `sylius_payment`) to ensure they share the same database driver and underlying settings.
*   **For details, see [Bundle System](#2.1)**.
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:38-56]()

### [Service Configuration](#2.2)
The system relies heavily on the Symfony Service Container. Core services are defined primarily in PHP and XML files. The system uses **Attributes** for autoconfiguration of specialized services like `AsCatalogPromotionPriceCalculator` or `AsTaxCalculationStrategy`.
*   **For details, see [Service Configuration](#2.2)**.
Sources: [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:157-166]()

### [Event System and Listeners](#2.3)
Sylius uses an event-driven architecture. The Core System listens for domain events to trigger side effects, such as updating image files when a product is saved or recalculating order totals when the cart changes.
*   **For details, see [Event System and Listeners](#2.3)**.
Sources: [src/Sylius/Bundle/ApiBundle/EventSubscriber/CatalogPromotionEventSubscriber.php:30-35]()

### [Async Processing with Messenger](#2.4)
Async tasks are handled via Symfony Messenger. The Core System defines three primary buses: `sylius.command_bus`, `sylius.query_bus`, and `sylius.event_bus`. It routes heavy operations like catalog promotion application or removal to background transports.
*   **For details, see [Async Processing with Messenger](#2.4)**.
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/messenger.yaml:16-47]()

### [State Machine System](#2.5)
Business logic flows (Checkout, Payment, Shipping) are governed by state machines. The Core System abstracts these transitions, allowing the application to enforce rules (e.g., an order cannot be shipped until it is paid).
*   **For details, see [State Machine System](#2.5)**.
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:14-15]()

## Data Orchestration
The Core System manages the lifecycle of complex e-commerce entities by combining multiple components.

```mermaid
graph LR
    subgraph "Core Entity Orchestration"
        Order["Sylius\Component\Core\Model\Order"]
        Channel["Sylius\Component\Core\Model\Channel"]
        Promotion["Sylius\Component\Core\Model\Promotion"]
    end

    subgraph "Supporting Components"
        Addressing["Addressing (Zones/Provinces)"]
        Taxation["Taxation (Rates/Categories)"]
        Shipping["Shipping (Methods)"]
    end

    Order --> Channel
    Order --> Promotion
    Order -- "uses" --> Addressing
    Order -- "triggers" --> Taxation
    Order -- "requires" --> Shipping
```
Sources: [src/Sylius/Bundle/CoreBundle/Resources/config/app/config.yml:5-10](), [src/Sylius/Bundle/CoreBundle/DependencyInjection/SyliusCoreExtension.php:38-56]()

---

