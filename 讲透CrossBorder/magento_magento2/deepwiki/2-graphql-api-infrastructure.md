<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 2 GraphQL API Infrastructure · fetched 2026-11-17 -->

# GraphQL API Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/code/Magento/ApplicationPerformanceMonitor/LICENSE.txt](app/code/Magento/ApplicationPerformanceMonitor/LICENSE.txt)
- [app/code/Magento/ApplicationPerformanceMonitor/LICENSE_AFL.txt](app/code/Magento/ApplicationPerformanceMonitor/LICENSE_AFL.txt)
- [app/code/Magento/ApplicationPerformanceMonitor/Plugin/ApplicationPerformanceMonitor.php](app/code/Magento/ApplicationPerformanceMonitor/Plugin/ApplicationPerformanceMonitor.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/Input/GeneralInput.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/Input/GeneralInput.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/InputInterface.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/InputInterface.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/Metric.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/Metric.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricType.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricType.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/Metrics.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/Metrics.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricsComparator.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricsComparator.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricsGatherer.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/MetricsGatherer.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/Output/LoggerOutput.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/Output/LoggerOutput.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/OutputInterface.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/OutputInterface.php)
- [app/code/Magento/ApplicationPerformanceMonitor/Profiler/Profiler.php](app/code/Magento/ApplicationPerformanceMonitor/Profiler/Profiler.php)
- [app/code/Magento/ApplicationPerformanceMonitor/registration.php](app/code/Magento/ApplicationPerformanceMonitor/registration.php)
- [app/code/Magento/ApplicationPerformanceMonitorNewRelic/Profiler/Output/NewRelicOutput.php](app/code/Magento/ApplicationPerformanceMonitorNewRelic/Profiler/Output/NewRelicOutput.php)
- [app/code/Magento/CustomerGraphQl/Controller/HttpRequestValidator/AuthorizationRequestValidator.php](app/code/Magento/CustomerGraphQl/Controller/HttpRequestValidator/AuthorizationRequestValidator.php)
- [app/code/Magento/CustomerGraphQl/etc/graphql/di.xml](app/code/Magento/CustomerGraphQl/etc/graphql/di.xml)
- [app/code/Magento/Deploy/Console/ConsoleLogger.php](app/code/Magento/Deploy/Console/ConsoleLogger.php)
- [app/code/Magento/GraphQl/Controller/GraphQl.php](app/code/Magento/GraphQl/Controller/GraphQl.php)
- [app/code/Magento/GraphQl/Helper/Query/Logger/LogData.php](app/code/Magento/GraphQl/Helper/Query/Logger/LogData.php)
- [app/code/Magento/GraphQl/Model/Query/Logger/LoggerInterface.php](app/code/Magento/GraphQl/Model/Query/Logger/LoggerInterface.php)
- [app/code/Magento/GraphQl/Model/Query/Logger/LoggerPool.php](app/code/Magento/GraphQl/Model/Query/Logger/LoggerPool.php)
- [app/code/Magento/GraphQlCache/Model/CacheId/CacheIdFactorProviderInterface.php](app/code/Magento/GraphQlCache/Model/CacheId/CacheIdFactorProviderInterface.php)
- [app/code/Magento/GraphQlCache/etc/module.xml](app/code/Magento/GraphQlCache/etc/module.xml)
- [app/code/Magento/GraphQlCache/registration.php](app/code/Magento/GraphQlCache/registration.php)
- [app/code/Magento/Indexer/Console/Command/IndexerSetDimensionsModeCommand/ModeInputArgument.php](app/code/Magento/Indexer/Console/Command/IndexerSetDimensionsModeCommand/ModeInputArgument.php)
- [app/code/Magento/MessageQueue/Console/ConsumerListCommand.php](app/code/Magento/MessageQueue/Console/ConsumerListCommand.php)
- [app/code/Magento/MessageQueue/Console/StartConsumerCommand.php](app/code/Magento/MessageQueue/Console/StartConsumerCommand.php)
- [app/code/Magento/MessageQueue/Model/ConsumerRunner.php](app/code/Magento/MessageQueue/Model/ConsumerRunner.php)
- [app/code/Magento/MessageQueue/Model/Cron/ConsumersRunner.php](app/code/Magento/MessageQueue/Model/Cron/ConsumersRunner.php)
- [app/code/Magento/MessageQueue/Test/Unit/Console/StartConsumerCommandTest.php](app/code/Magento/MessageQueue/Test/Unit/Console/StartConsumerCommandTest.php)
- [app/code/Magento/MessageQueue/Test/Unit/Model/ConsumerRunnerTest.php](app/code/Magento/MessageQueue/Test/Unit/Model/ConsumerRunnerTest.php)
- [app/code/Magento/MessageQueue/Test/Unit/Model/Cron/ConsumersRunnerTest.php](app/code/Magento/MessageQueue/Test/Unit/Model/Cron/ConsumersRunnerTest.php)
- [app/code/Magento/MessageQueue/Test/Unit/Model/ResourceModel/LockTest.php](app/code/Magento/MessageQueue/Test/Unit/Model/ResourceModel/LockTest.php)
- [app/code/Magento/MessageQueue/Test/Unit/_files/consumers_runner_functions_mocks.php](app/code/Magento/MessageQueue/Test/Unit/_files/consumers_runner_functions_mocks.php)
- [app/code/Magento/MessageQueue/Test/Unit/_files/pid_consumer_functions_mocks.php](app/code/Magento/MessageQueue/Test/Unit/_files/pid_consumer_functions_mocks.php)
- [app/code/Magento/Quote/Test/Mftf/Metadata/CustomerCartItemMeta.xml](app/code/Magento/Quote/Test/Mftf/Metadata/CustomerCartItemMeta.xml)
- [app/code/Magento/Store/Console/Command/StoreListCommand.php](app/code/Magento/Store/Console/Command/StoreListCommand.php)
- [app/code/Magento/Store/Console/Command/WebsiteListCommand.php](app/code/Magento/Store/Console/Command/WebsiteListCommand.php)
- [app/code/Magento/Theme/Console/Command/ThemeUninstallCommand.php](app/code/Magento/Theme/Console/Command/ThemeUninstallCommand.php)
- [app/code/Magento/Webapi/Model/Authorization/OauthUserContext.php](app/code/Magento/Webapi/Model/Authorization/OauthUserContext.php)
- [dev/tests/api-functional/_files/Magento/TestModule1/etc/webapi.xml](dev/tests/api-functional/_files/Magento/TestModule1/etc/webapi.xml)
- [dev/tests/api-functional/_files/Magento/TestModule4/Service/V1/Entity/NestedDataObjectRequest.php](dev/tests/api-functional/_files/Magento/TestModule4/Service/V1/Entity/NestedDataObjectRequest.php)
- [dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/Model/Resolver/TestUnion.php](dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/Model/Resolver/TestUnion.php)
- [dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/Model/Resolver/UnionTypeResolver.php](dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/Model/Resolver/UnionTypeResolver.php)
- [dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/etc/schema.graphqls](dev/tests/api-functional/_files/Magento/TestModuleGraphQlQuery/etc/schema.graphqls)
- [dev/tests/api-functional/_files/Magento/TestModuleGraphQlQueryExtension/etc/schema.graphqls](dev/tests/api-functional/_files/Magento/TestModuleGraphQlQueryExtension/etc/schema.graphqls)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/Client.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/Client.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/ResolverCacheAbstract.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/ResolverCacheAbstract.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/ResponseContainsErrorsException.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/ResponseContainsErrorsException.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQlAbstract.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQlAbstract.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/HttpClient/CurlClient.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/HttpClient/CurlClient.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/Webapi/Adapter/Rest.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/Webapi/Adapter/Rest.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/Webapi/Adapter/Rest/RestClient.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/Webapi/Adapter/Rest/RestClient.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/WebapiAbstract.php](dev/tests/api-functional/framework/Magento/TestFramework/TestCase/WebapiAbstract.php)
- [dev/tests/api-functional/framework/Magento/TestFramework/WebApiApplication.php](dev/tests/api-functional/framework/Magento/TestFramework/WebApiApplication.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/CmsGraphQl/Model/Resolver/BlockTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/CmsGraphQl/Model/Resolver/BlockTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/CmsGraphQl/Model/Resolver/PageTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/CmsGraphQl/Model/Resolver/PageTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/Customer/AuthenticationTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/Customer/AuthenticationTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/CustomerGraphQl/Model/Resolver/CustomerTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/CustomerGraphQl/Model/Resolver/CustomerTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQl/DisableSessionSetCookieTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQl/DisableSessionSetCookieTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQlCache/CacheIdFactorProviders/Store/CurrencyProviderTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQlCache/CacheIdFactorProviders/Store/CurrencyProviderTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQlCache/CacheIdFactorProviders/Store/StoreProviderTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/GraphQlCache/CacheIdFactorProviders/Store/StoreProviderTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/Quote/Customer/GetCustomerCartTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/Quote/Customer/GetCustomerCartTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/TestModule/GraphQlMutationTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/TestModule/GraphQlMutationTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/TestModule/GraphQlQueryTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/TestModule/GraphQlQueryTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/Wishlist/AddWishlistItemsToCartTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/Wishlist/AddWishlistItemsToCartTest.php)
- [dev/tests/api-functional/testsuite/Magento/Webapi/Routing/CoreRoutingTest.php](dev/tests/api-functional/testsuite/Magento/Webapi/Routing/CoreRoutingTest.php)
- [dev/tests/integration/testsuite/Magento/Checkout/_files/quote_with_address_another_customer.php](dev/tests/integration/testsuite/Magento/Checkout/_files/quote_with_address_another_customer.php)
- [dev/tests/integration/testsuite/Magento/Checkout/_files/quote_with_address_another_customer_rollback.php](dev/tests/integration/testsuite/Magento/Checkout/_files/quote_with_address_another_customer_rollback.php)
- [dev/tests/integration/testsuite/Magento/Cms/_files/blocks.php](dev/tests/integration/testsuite/Magento/Cms/_files/blocks.php)
- [dev/tests/integration/testsuite/Magento/Cms/_files/blocks_rollback.php](dev/tests/integration/testsuite/Magento/Cms/_files/blocks_rollback.php)
- [dev/tests/integration/testsuite/Magento/Framework/Console/CliStateTest.php](dev/tests/integration/testsuite/Magento/Framework/Console/CliStateTest.php)
- [dev/tests/integration/testsuite/Magento/Framework/GraphQl/Config/GraphQlReaderTest.php](dev/tests/integration/testsuite/Magento/Framework/GraphQl/Config/GraphQlReaderTest.php)
- [dev/tests/integration/testsuite/Magento/Framework/ObjectManager/ResetAfterRequestTest.php](dev/tests/integration/testsuite/Magento/Framework/ObjectManager/ResetAfterRequestTest.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlCheckoutMutationsStateTest.php](dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlCheckoutMutationsStateTest.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlCustomerMutationsTest.php](dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlCustomerMutationsTest.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlStateTest.php](dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlStateTest.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/App/State/GraphQlStateDiff.php](dev/tests/integration/testsuite/Magento/GraphQl/App/State/GraphQlStateDiff.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php](dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php)
- [dev/tests/integration/testsuite/Magento/GraphQl/Helper/Query/Logger/LogDataTest.php](dev/tests/integration/testsuite/Magento/GraphQl/Helper/Query/Logger/LogDataTest.php)
- [dev/tests/integration/testsuite/Magento/MessageQueue/Model/Cron/ConsumersRunnerTest.php](dev/tests/integration/testsuite/Magento/MessageQueue/Model/Cron/ConsumersRunnerTest.php)
- [dev/tests/integration/testsuite/Magento/MessageQueue/Model/Plugin/ResourceModel/LockTest.php](dev/tests/integration/testsuite/Magento/MessageQueue/Model/Plugin/ResourceModel/LockTest.php)
- [lib/internal/Magento/Framework/App/Bootstrap.php](lib/internal/Magento/Framework/App/Bootstrap.php)
- [lib/internal/Magento/Framework/App/Cache/State.php](lib/internal/Magento/Framework/App/Cache/State.php)
- [lib/internal/Magento/Framework/App/PageCache/Version.php](lib/internal/Magento/Framework/App/PageCache/Version.php)
- [lib/internal/Magento/Framework/Code/Reader/ArgumentsReader.php](lib/internal/Magento/Framework/Code/Reader/ArgumentsReader.php)
- [lib/internal/Magento/Framework/Console/Cli.php](lib/internal/Magento/Framework/Console/Cli.php)
- [lib/internal/Magento/Framework/DB/Logger/LoggerProxy.php](lib/internal/Magento/Framework/DB/Logger/LoggerProxy.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CollectedObject.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CollectedObject.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CollectedObjectConstructedAndCurrent.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CollectedObjectConstructedAndCurrent.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/Collector.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/Collector.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/Comparator.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/Comparator.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CompareType.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/CompareType.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/DynamicFactoryDecorator.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/DynamicFactoryDecorator.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ObjectManager.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ObjectManager.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ObjectManagerInterface.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ObjectManagerInterface.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ShouldResetState.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/ShouldResetState.php)
- [lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/SkipListAndFilterList.php](lib/internal/Magento/Framework/TestFramework/ApplicationStateComparator/SkipListAndFilterList.php)
- [setup/src/Magento/Setup/Console/InputValidationException.php](setup/src/Magento/Setup/Console/InputValidationException.php)
- [setup/src/Magento/Setup/Console/Style/MagentoStyle.php](setup/src/Magento/Setup/Console/Style/MagentoStyle.php)
- [setup/src/Magento/Setup/Console/Style/MagentoStyleInterface.php](setup/src/Magento/Setup/Console/Style/MagentoStyleInterface.php)
- [setup/src/Magento/Setup/Test/Unit/Console/Style/MagentoStyleTest.php](setup/src/Magento/Setup/Test/Unit/Console/Style/MagentoStyleTest.php)
- [setup/src/Magento/Setup/Test/Unit/Console/Style/TestOutput.php](setup/src/Magento/Setup/Test/Unit/Console/Style/TestOutput.php)

</details>



Magento 2's GraphQL API provides a modern, flexible query language interface for frontend applications and third-party integrations. Introduced as the primary API approach for headless commerce, GraphQL replaces REST for most client-facing operations, offering significant advantages in query flexibility, response size optimization, and development velocity.

The GraphQL layer exposes Magento's e-commerce functionality through a single `/graphql` endpoint, with a unified schema that combines contributions from all installed modules. This infrastructure supports PWAs (Progressive Web Apps), mobile applications, and custom storefronts built on modern JavaScript frameworks.

## Related Pages

- **[GraphQL Architecture and Type Resolution](#2.1)** - Detailed architecture including schema stitching, polymorphic types, resolvers, and caching strategies.
- **[Product Catalog GraphQL API](#2.2)** - Product queries, filtering, price calculations, and wishlist operations.
- **[Shopping Cart GraphQL API](#2.3)** - Cart management, merge strategies, and checkout operations.
- **[Sales and Order GraphQL API](#2.4)** - Order queries, filtering, cancellation, and guest confirmation flows.

## Why GraphQL?

GraphQL addresses key limitations of REST APIs in modern e-commerce applications:

| Advantage | Description | Example |
|-----------|-------------|---------|
| **Client-specified queries** | Clients request exactly the fields they need | Request only `sku`, `name`, `price` instead of full product object |
| **Single request for complex data** | Fetch related data in one query instead of multiple REST calls | Get product, variants, reviews, and related products in one query |
| **Strongly typed schema** | Self-documenting API with introspection | IDE autocomplete for available fields and types |
| **Backward compatibility** | Add fields without breaking existing clients | Deprecated fields remain functional while new fields are added |
| **Reduced over-fetching** | Smaller response payloads | Mobile apps fetch minimal data for list views |

For PWA storefronts and mobile applications, GraphQL dramatically reduces the number of HTTP requests and total data transferred compared to REST endpoints.

## Entry Point and Request Flow

The `Magento\GraphQl\Controller\GraphQl` class serves as the front controller for all GraphQL requests [app/code/Magento/GraphQl/Controller/GraphQl.php:48-49](). It handles both GET and POST requests [app/code/Magento/GraphQl/Controller/GraphQl.php:217](), delegating the heavy lifting to the `QueryProcessor` [app/code/Magento/GraphQl/Controller/GraphQl.php:177]().

**GraphQL Request Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Endpoint as "Magento\GraphQl\Controller\GraphQl"
    participant Processor as "QueryProcessor"
    participant Schema as "SchemaGenerator"
    participant Resolver as "Field Resolver"
    
    Client->>Endpoint: POST /graphql<br/>{query, variables, operationName}
    Endpoint->>Endpoint: validateRequest()
    Endpoint->>Schema: generate() unified schema
    Endpoint->>Processor: process(schema, query, context, variables)
    Processor->>Resolver: resolve() specific fields
    Resolver-->>Processor: data entities
    Processor-->>Endpoint: JSON result
    Endpoint-->>Client: HTTP Response
```

**Sources:** [app/code/Magento/GraphQl/Controller/GraphQl.php:201-240](), [dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php:78-121]()

## Modular Schema Composition

Magento's GraphQL implementation uses schema stitching to combine type definitions from multiple modules into a single unified schema. Each module contributes its own `.graphqls` file and resolver implementations through dependency injection.

**Key GraphQL Modules**

| Module | Purpose |
|--------|---------|
| `Magento_CatalogGraphQl` | Product and category queries. |
| `Magento_QuoteGraphQl` | Shopping cart management and mutations. |
| `Magento_CustomerGraphQl` | Customer account data and authentication. |
| `Magento_StoreGraphQl` | Store configuration and metadata. |
| `Magento_EavGraphQl` | EAV attribute metadata exposure. |

**Sources:** [app/code/Magento/CustomerGraphQl/etc/graphql/di.xml:45-52](), [dev/tests/integration/testsuite/Magento/Framework/GraphQl/Config/GraphQlReaderTest.php:50-60]()

## Resolver Architecture

Resolvers are PHP classes that fetch data for GraphQL fields. They are configured in schema definitions and implement the logic required to bridge the GraphQL layer with Magento's internal business logic and repositories.

**Resolver Execution Flow**

```mermaid
graph TD
    subgraph "GraphQL Request"
        Controller["Magento\GraphQl\Controller\GraphQl"]
        Processor["Magento\Framework\GraphQl\Query\QueryProcessor"]
    end

    subgraph "Field Resolution"
        Resolver["Field Resolver (implements ResolverInterface)"]
        Context["ContextFactory (adds User/Store info)"]
    end

    subgraph "Domain Logic"
        Repo["Repositories / Service Layer"]
        DB[("MySQL Database")]
    end

    Controller --> Processor
    Processor --> Resolver
    Processor --> Context
    Resolver --> Repo
    Repo --> DB
```

Resolvers often use a `Context` object, created by the `ContextFactory`, which includes information about the current store, currency, and customer session [app/code/Magento/GraphQl/Controller/GraphQl.php:184]().

**Sources:** [app/code/Magento/GraphQl/Controller/GraphQl.php:156-192](), [app/code/Magento/CustomerGraphQl/etc/graphql/di.xml:16-23]()

## Query Logging and Monitoring

GraphQL requests are monitored through a logger pool system. The `LogData` helper extracts metadata from the query, such as field counts and operation names, to provide visibility into API usage and performance [app/code/Magento/GraphQl/Controller/GraphQl.php:185]().

**Sources:** [app/code/Magento/GraphQl/Controller/GraphQl.php:112-119](), [app/code/Magento/GraphQl/Helper/Query/Logger/LogData.php:25-194]()

## Error Handling and HTTP Status Codes

The controller handles various exception types, mapping them to appropriate GraphQL error responses and HTTP status codes:
- **400 Bad Request**: For `SyntaxError` or `GraphQlInputException` [app/code/Magento/GraphQl/Controller/GraphQl.php:246-261]().
- **401 Unauthorized**: For `GraphQlAuthenticationException` [app/code/Magento/GraphQl/Controller/GraphQl.php:24-25]().
- **200 OK**: Most GraphQL errors (like resolver failures) still return a 200 status with an `errors` array in the JSON body, per GraphQL specification [dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php:115-116]().

**Sources:** [app/code/Magento/GraphQl/Controller/GraphQl.php:246-282](), [dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php:111-121]()

## Testing Infrastructure

GraphQL functionality is validated through several testing layers:
1. **Integration Tests**: Use `GraphQlControllerTest` to verify the full request/response cycle within the Magento environment [dev/tests/integration/testsuite/Magento/GraphQl/Controller/GraphQlControllerTest.php:34-40]().
2. **API Functional Tests**: Use `GraphQlAbstract` and a `CurlClient` to perform real HTTP requests against a running instance [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQlAbstract.php:15-22]().
3. **State Tests**: `GraphQlStateTest` ensures that executing GraphQL queries does not leave shared objects in an inconsistent state [dev/tests/integration/testsuite/Magento/GraphQl/App/GraphQlStateTest.php:22-23]().

**Sources:** [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQlAbstract.php:40-77](), [dev/tests/api-functional/framework/Magento/TestFramework/TestCase/GraphQl/Client.php:17-44](), [dev/tests/integration/testsuite/Magento/GraphQl/App/State/GraphQlStateDiff.php:35-85]()

---

