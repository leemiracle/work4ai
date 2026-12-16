<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 9 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Caching/CacheKey.cs](src/Libraries/Nop.Core/Caching/CacheKey.cs)
- [src/Libraries/Nop.Core/Caching/CacheKeyManager.cs](src/Libraries/Nop.Core/Caching/CacheKeyManager.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs](src/Libraries/Nop.Core/Caching/DistributedCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs](src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs](src/Libraries/Nop.Core/Caching/IStaticCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs](src/Libraries/Nop.Core/Caching/MemoryCacheLocker.cs)
- [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs](src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs)
- [src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs](src/Libraries/Nop.Core/Caching/PerRequestCacheManager.cs)
- [src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs](src/Libraries/Nop.Core/ComponentModel/ReaderWriteLockDisposable.cs)
- [src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs](src/Libraries/Nop.Core/Configuration/AppSettingsSavingEvent.cs)
- [src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs](src/Libraries/Nop.Services/Caching/MemoryDistributedCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs](src/Libraries/Nop.Services/Caching/MsSqlServerCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisCacheManager.cs](src/Libraries/Nop.Services/Caching/RedisCacheManager.cs)
- [src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs](src/Libraries/Nop.Services/Caching/RedisConnectionWrapper.cs)
- [src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs](src/Libraries/Nop.Services/Caching/RedisSynchronizedMemoryCache.cs)
- [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs](src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs)
- [src/Presentation/Nop.Web/Factories/CountryModelFactory.cs](src/Presentation/Nop.Web/Factories/CountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/ICatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs](src/Presentation/Nop.Web/Factories/ICountryModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/IProductModelFactory.cs](src/Presentation/Nop.Web/Factories/IProductModelFactory.cs)
- [src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs](src/Presentation/Nop.Web/Models/Directory/StateProvinceModel.cs)
- [src/Tests/Nop.Tests/BaseNopTest.cs](src/Tests/Nop.Tests/BaseNopTest.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs](src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Affiliates/AffiliateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Blogs/BlogServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Common/NopLinksDefaultsTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Configuration/SettingServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/CurrencyServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Directory/MeasureServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/DiscountServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Discounts/TestDiscountRequirementRule.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Helpers/DateTimeHelperTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Localization/LocalizationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/CampaignServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/EmailSenderTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/MessageTemplateServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/NewsLetterSubscriptionServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/QueuedEmailServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Messages/WorkflowMessageServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/ScheduleTaskTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/ScheduleTasks/TaskSchedulerTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Stores/StoreServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Tax/TaxServiceTests.cs)
- [src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs](src/Tests/Nop.Tests/Nop.Services.Tests/Themes/ThemeProviderTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/AddressModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/BlogModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactoryBaseTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CatalogModelFactorySpecialTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CheckoutModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CountryModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/CustomerModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs)
- [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs](src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ShoppingCartModelFactoryTests.cs)

</details>



The nopCommerce testing infrastructure is designed to provide comprehensive coverage across the entire stack, from core logic to complex public-facing factories. It utilizes a robust base class system that handles dependency injection, database initialization, and state management, allowing developers to write tests that closely mimic real-world application execution environments.

### Test Architecture Overview

The testing framework is built upon `NUnit` and `Moq`, with `AwesomeAssertions` used for fluent verification. The infrastructure is categorized into three main levels:
1.  **Core Tests**: Validating fundamental utilities like caching, file systems, and configuration.
2.  **Service Tests**: Focused on business logic, data persistence, and service-layer interactions.
3.  **Web/Factory Tests**: High-level tests that verify the logic within model factories used by the public store and admin panel.

### Test Infrastructure & BaseNopTest

The `BaseNopTest` class serves as the foundational root for all tests in the system. It manages the lifecycle of the `ServiceProvider` and ensures that every test runs against a fresh, predictable environment.

For details, see [Test Setup and Base Infrastructure](#9.1).

*   **Service Registration**: The infrastructure mirrors the production `NopStartup` logic to register services, ensuring that dependency injection in tests behaves identically to the web application [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:72-128]().
*   **Database Isolation**: Tests utilize an in-memory SQLite provider via `SqLiteNopDataProvider`. This allows for rapid database creation and initialization without requiring a persistent SQL Server instance [src/Tests/Nop.Tests/BaseNopTest.cs:108-114]().
*   **Initialization**: The `Init()` method handles the installation of sample data, permission records, and theme providers to prepare the system state [src/Tests/Nop.Tests/BaseNopTest.cs:115-135]().

#### System Testing Flow
The following diagram illustrates how a test class interacts with the base infrastructure to resolve services and verify behavior.

**Test Execution Pipeline**
```mermaid
graph TD
    subgraph "Test Execution"
        A["Test Method"] --> B["GetService&lt;T&gt;"]
        B --> C["BaseNopTest._serviceProvider"]
    end

    subgraph "Infrastructure Setup"
        C --> D["SqLiteNopDataProvider"]
        D --> E["In-Memory SQLite DB"]
        C --> F["IInstallationService"]
        F --> G["Install Sample Data"]
    end

    subgraph "Verification"
        A --> H["PropertiesShouldEqual"]
        H --> I["AwesomeAssertions"]
    end
```
Sources: [src/Tests/Nop.Tests/BaseNopTest.cs:97-135](), [src/Presentation/Nop.Web.Framework/Infrastructure/NopStartup.cs:65-128]()

### Service and Factory Tests

Service tests validate the core business rules of the platform, while Factory tests ensure that the data transformation logic for the UI is correct.

For details, see [Service and Factory Tests](#9.2).

*   **Calculation Services**: Critical suites like `OrderTotalCalculationServiceTests` verify complex tax, discount, and shipping logic [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:24-30]().
*   **Catalog & Pricing**: `PriceFormatterTests` and `PriceCalculationServiceTests` ensure that currency formatting and product pricing (including rentals and tier prices) are handled accurately [src/Tests/Nop.Tests/Nop.Services.Tests/Catalog/PriceFormatterTests.cs:14-18]().
*   **Model Factories**: Tests like `ProductModelFactoryTests` verify that the public store models are correctly populated from domain entities, checking SEO slugs, price displays, and specification groups [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:33-51]().
*   **Data Management**: `ExportManagerTests` validate the integrity of data when moving between the database and external formats like Excel [src/Tests/Nop.Tests/Nop.Services.Tests/ExportImport/ExportManagerTests.cs:30-51]().

#### Service to Code Entity Mapping
This diagram bridges the conceptual test suites to their specific implementation classes and the services they validate.

**Service Testing Relationships**
```mermaid
classDiagram
    class ServiceTest {
        <<Abstract>>
        +GetService()
    }
    class OrderTotalCalculationServiceTests {
        -IOrderTotalCalculationService _orderTotalCalcService
        +CanGetShoppingCartSubTotalExcludingTax()
    }
    class ProductModelFactoryTests {
        -IProductModelFactory _productModelFactory
        +CanPreparePriceModel()
    }
    class MemoryCacheManagerTests {
        -MemoryCacheManager _staticCacheManager
        +CanSetAndGetObjectFromCache()
    }

    ServiceTest <|-- OrderTotalCalculationServiceTests
    ServiceTest <|-- ProductModelFactoryTests
    BaseNopTest <|-- MemoryCacheManagerTests
    
    OrderTotalCalculationServiceTests ..> IOrderTotalCalculationService : "tests"
    ProductModelFactoryTests ..> IProductModelFactory : "tests"
    MemoryCacheManagerTests ..> IStaticCacheManager : "tests"
```
Sources: [src/Tests/Nop.Tests/Nop.Services.Tests/Orders/OrderTotalCalculationServiceTests.cs:24-30](), [src/Tests/Nop.Tests/Nop.Web.Tests/Public/Factories/ProductModelFactoryTests.cs:33-41](), [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:8-16]()

### Caching Infrastructure Tests

Given the platform's heavy reliance on performance optimization, the caching system has dedicated test suites to ensure data consistency across different providers.

*   **Memory Cache**: `MemoryCacheManagerTests` verify standard in-memory operations, including key-case sensitivity and prefix-based removal [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:24-97]().
*   **Distributed Cache**: `DistributedCacheManagerTests` validate that the `IDistributedCache` (used for Redis or SQL Server backends) correctly tracks removed items and handles concurrent updates [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/DistributedCacheManagerTests.cs:12-40]().
*   **Consistency**: Tests ensure that if an item is removed from the manager, it is also purged from the underlying provider (e.g., `_distributedCache.RemoveAsync`) [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:125-134]().

Sources: [src/Libraries/Nop.Core/Caching/MemoryCacheManager.cs:13-38](), [src/Libraries/Nop.Core/Caching/DistributedCacheManager.cs:12-41](), [src/Tests/Nop.Tests/Nop.Core.Tests/Caching/MemoryCacheManagerTests.cs:8-16]()

---

