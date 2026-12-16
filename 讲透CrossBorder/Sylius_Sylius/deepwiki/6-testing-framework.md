<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature](features/admin/order/managing_orders/assigning_customer_ip_address_to_placed_order.feature)
- [features/admin/user/managing_users/changing_shop_user_password.feature](features/admin/user/managing_users/changing_shop_user_password.feature)
- [src/Sylius/Behat/Client/ApiClientInterface.php](src/Sylius/Behat/Client/ApiClientInterface.php)
- [src/Sylius/Behat/Client/ApiPlatformClient.php](src/Sylius/Behat/Client/ApiPlatformClient.php)
- [src/Sylius/Behat/Client/Request.php](src/Sylius/Behat/Client/Request.php)
- [src/Sylius/Behat/Client/RequestInterface.php](src/Sylius/Behat/Client/RequestInterface.php)
- [src/Sylius/Behat/Client/ResponseChecker.php](src/Sylius/Behat/Client/ResponseChecker.php)
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php](src/Sylius/Behat/Client/ResponseCheckerInterface.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCurrenciesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingCustomerGroupsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingExchangeRatesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingPaymentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductImagesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductOptionsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductReviewsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShipmentsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingShippingMethodsContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxCategoriesContext.php)
- [src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php](src/Sylius/Behat/Context/Api/Admin/ManagingTaxonImagesContext.php)
- [src/Sylius/Behat/Context/Setup/AdminSecurityContext.php](src/Sylius/Behat/Context/Setup/AdminSecurityContext.php)
- [src/Sylius/Behat/Context/Setup/ShopSecurityContext.php](src/Sylius/Behat/Context/Setup/ShopSecurityContext.php)
- [src/Sylius/Behat/Resources/config/services.xml](src/Sylius/Behat/Resources/config/services.xml)
- [src/Sylius/Behat/Service/ApiSecurityService.php](src/Sylius/Behat/Service/ApiSecurityService.php)
- [src/Sylius/Behat/Service/SecurityService.php](src/Sylius/Behat/Service/SecurityService.php)
- [src/Sylius/Behat/Service/SecurityServiceInterface.php](src/Sylius/Behat/Service/SecurityServiceInterface.php)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/properties/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml](src/Sylius/Bundle/ApiBundle/Resources/config/api_platform/resources/admin/Customer.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/Taxon.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonImage.xml)
- [src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml](src/Sylius/Bundle/ApiBundle/Resources/config/serialization/TaxonTranslation.xml)
- [src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php](src/Sylius/Bundle/ApiBundle/StateProcessor/Admin/Customer/PersistProcessor.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php](src/Sylius/Bundle/PromotionBundle/Criteria/CriteriaInterface.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php](src/Sylius/Bundle/PromotionBundle/Criteria/DateRange.php)
- [src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php](src/Sylius/Bundle/PromotionBundle/Criteria/Enabled.php)
- [src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php](src/Sylius/Bundle/PromotionBundle/Doctrine/ORM/CatalogPromotionRepository.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProvider.php)
- [src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php](src/Sylius/Bundle/PromotionBundle/Provider/EligibleCatalogPromotionsProviderInterface.php)
- [src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php](src/Sylius/Component/Promotion/Repository/CatalogPromotionRepositoryInterface.php)
- [tests/Api/Admin/TaxonImagesTest.php](tests/Api/Admin/TaxonImagesTest.php)
- [tests/Api/Admin/TaxonsTest.php](tests/Api/Admin/TaxonsTest.php)
- [tests/Api/DataFixtures/ORM/taxonomy.yaml](tests/Api/DataFixtures/ORM/taxonomy.yaml)
- [tests/Api/Responses/admin/taxon/post_taxon_response.json](tests/Api/Responses/admin/taxon/post_taxon_response.json)
- [tests/Api/Responses/admin/taxon/put_taxon_response.json](tests/Api/Responses/admin/taxon/put_taxon_response.json)

</details>



This document provides a comprehensive overview of the testing infrastructure used in Sylius. The testing framework is built around behavior-driven development (BDD) principles using Behat and includes specialized components for API, UI, and domain testing.

## Testing Architecture Overview

The Sylius testing framework follows a layered architecture that enables comprehensive coverage of different application aspects, from API endpoints to UI interactions. It's primarily built around Behat with custom extensions and abstractions to simplify test authoring. For details, see [Behat Testing Architecture](#6.1).

### High-Level Testing Architecture

```mermaid
graph TD
    subgraph "Test Suites"
        UI["UI Tests"]
        API["API Tests"]
        CLI["CLI Tests"]
        DOMAIN["Domain Tests"]
        HYBRID["Hybrid Tests"]
    end
    
    subgraph "Testing Infrastructure"
        BEHAT["Behat Framework"]
        CONTEXTS["Context Classes"]
        TRANSFORMERS["Data Transformers"]
        SETUP["Setup Helpers"]
    end
    
    subgraph "UI Testing Components"
        PAGES["Page Objects"]
        ELEMENTS["UI Elements"]
        MINK["Mink Session"]
    end
    
    subgraph "API Testing Components"
        CLIENTS["API Clients"]
        REQUESTS["Request Objects"]
        CHECKERS["Response Checkers"]
    end
    
    subgraph "Shared Services"
        STORAGE["Shared Storage"]
        SECURITY["Security Service"]
    end
    
    UI --> BEHAT
    API --> BEHAT
    CLI --> BEHAT
    DOMAIN --> BEHAT
    HYBRID --> BEHAT
    
    BEHAT --> CONTEXTS
    CONTEXTS --> TRANSFORMERS
    CONTEXTS --> SETUP
    
    UI --> PAGES
    PAGES --> ELEMENTS
    PAGES --> MINK
    
    API --> CLIENTS
    CLIENTS --> REQUESTS
    CLIENTS --> CHECKERS
    
    CONTEXTS --> STORAGE
    CONTEXTS --> SECURITY
```

Sources:
- [src/Sylius/Behat/Resources/config/suites.yml]()
- [src/Sylius/Behat/Resources/config/suites/api.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui.yml]()

## BDD Testing with Behat

Sylius uses Behat as its primary testing framework, employing a behavior-driven development approach. Tests are written in Gherkin syntax and implemented using context classes that provide step definitions. For details, see [Test Context System](#6.2).

### Context Organization

```mermaid
graph TD
    subgraph "Context Types"
        direction LR
        
        API_CTX["API Contexts"]
        UI_CTX["UI Contexts"]
        SETUP_CTX["Setup Contexts"]
        TRANSFORM_CTX["Transform Contexts"]
        HOOK_CTX["Hook Contexts"]
    end
    
    subgraph "API Contexts"
        SHOP_API["Shop API Contexts"]
        ADMIN_API["Admin API Contexts"]
    end
    
    subgraph "UI Contexts"
        SHOP_UI["Shop UI Contexts"]
        ADMIN_UI["Admin UI Contexts"]
    end
    
    subgraph "Shared Infrastructure"
        STORAGE["SharedStorage"]
        CLIENT["ApiClientInterface"]
        CHECKER["ResponseCheckerInterface"]
    end
    
    API_CTX --> SHOP_API
    API_CTX --> ADMIN_API
    
    UI_CTX --> SHOP_UI
    UI_CTX --> ADMIN_UI
    
    SHOP_API --> CLIENT
    ADMIN_API --> CLIENT
    CLIENT --> CHECKER
    
    SHOP_API --> STORAGE
    ADMIN_API --> STORAGE
    SHOP_UI --> STORAGE
    ADMIN_UI --> STORAGE
    SETUP_CTX --> STORAGE
```

Sources:
- [src/Sylius/Behat/Resources/config/services/contexts/api.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/api/admin.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/api/shop.xml]()
- [src/Sylius/Behat/Resources/config/services/contexts/ui.xml]()

## API Testing Infrastructure

The API testing infrastructure in Sylius provides a comprehensive way to test both Admin API and Shop API endpoints using a custom client abstraction built on top of Symfony's HTTP client. For details, see [API Testing Infrastructure](#6.3).

### API Testing Components

```mermaid
classDiagram
    class ApiClientInterface {
        +index(resource, queryParameters): Response
        +show(resource, id): Response
        +create(): Response
        +update(): Response
        +delete(resource, id): Response
        +applyTransition(resource, id, transition): Response
        +buildCreateRequest(url): self
        +buildUpdateRequest(uri, id): self
        +addRequestData(key, value): self
        +filter(): Response
        +getLastResponse(): Response
    }
    
    class ApiPlatformClient {
        -client: AbstractBrowser
        -sharedStorage: SharedStorageInterface
        -requestFactory: RequestFactoryInterface
        -authorizationHeader: string
        -section: string
        -request: RequestInterface
        -lastResponse: Response
        +request(RequestInterface): Response
    }
    
    class RequestInterface {
        +url(): string
        +method(): string
        +headers(): array
        +content(): string
        +getContent(): array
        +parameters(): array
        +files(): array
        +authorize(token, headerName): void
    }
    
    class Request {
        -url: string
        -method: string
        -parameters: array
        -headers: array
        -content: array
        -files: array
    }
    
    class ResponseCheckerInterface {
        +getCollection(response): array
        +getValue(response, key)
        +hasValue(response, key, value): bool
        +isCreationSuccessful(response): bool
        +isUpdateSuccessful(response): bool
        +isDeletionSuccessful(response): bool
        +hasViolations(response): bool
        +getError(response): string
    }
    
    ApiClientInterface <|.. ApiPlatformClient
    RequestInterface <|.. Request
    ApiPlatformClient --> RequestInterface
    ApiPlatformClient --> ResponseCheckerInterface
```

Sources:
- [src/Sylius/Behat/Client/ApiClientInterface.php:19-113]()
- [src/Sylius/Behat/Client/ApiPlatformClient.php:22-34]()
- [src/Sylius/Behat/Client/RequestInterface.php:16-59]()
- [src/Sylius/Behat/Client/Request.php:16-25]()
- [src/Sylius/Behat/Client/ResponseCheckerInterface.php:20-105]()
- [src/Sylius/Behat/Client/ResponseChecker.php:21-28]()

### API Testing Workflow

The API testing flow follows a request-response pattern that allows for testing API endpoints:

1. Create an API client for the relevant section (admin or shop) using `Sylius\Behat\Client\ApiPlatformClient` [src/Sylius/Behat/Client/ApiPlatformClient.php:29-34]().
2. Build a request with the necessary data using methods like `buildCreateRequest()` or `buildUpdateRequest()` [src/Sylius/Behat/Client/ApiPlatformClient.php:157-201]().
3. Send the request to the appropriate endpoint using `create()`, `update()`, or `index()` [src/Sylius/Behat/Client/ApiPlatformClient.php:38-80]().
4. Validate the response using the `Sylius\Behat\Client\ResponseCheckerInterface` [src/Sylius/Behat/Client/ResponseCheckerInterface:20-105]().

Example API context classes implement business-specific test steps such as "When I add a product to cart" or "Then I should see my order history". For example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:44-55]() uses the API client to manage products.

Sources:
- [src/Sylius/Behat/Context/Api/Shop/CartContext.php]()
- [src/Sylius/Behat/Context/Api/Shop/CheckoutContext.php]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:44-55]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingOrdersContext.php]()
- [src/Sylius/Behat/Resources/config/services/api.xml]()

## UI Testing Infrastructure

The UI testing infrastructure is built around the Page Object pattern and uses Mink for browser interaction. It provides abstractions for pages and page elements to help write maintainable UI tests. For details, see [UI Testing with Page Objects](#6.4).

### UI Testing Components

```mermaid
classDiagram
    class PageInterface {
        +open(array parameters): void
        +tryToOpen(array parameters): bool
        +verify(array urlParameters): bool
        +getElement(string name, array parameters): NodeElement
        +hasElement(string name, array parameters): bool
        +getRouteName(): string
    }
    
    class Page {
        #getUrl(array parameters): string
        #getDefinedElements(): array
    }
    
    class ShopPageInterface {
        +getRouteName(): string
    }
    
    class ElementInterface {
        +getElement(string name): NodeElement
        +hasElement(string name): bool
        +getDefinedElements(): array
    }
    
    class SummaryPageInterface {
        +getGrandTotal(): string
        +getIncludedTaxTotal(): string
        +getItemsTotal(): string
        +removeProduct(string productName): void
        +changeQuantity(string productName, string quantity): void
        +hasItemNamed(string name): bool
        +clearCart(): void
    }
    
    class SummaryPage {
        -getDefinedElements(): array
        +countOrderItems(): int
        +checkout(): void
        +waitForRedirect(int timeout): void
    }
    
    PageInterface <|-- Page
    PageInterface <|.. ShopPageInterface
    ShopPageInterface <|.. SummaryPageInterface
    SummaryPageInterface <|.. SummaryPage
    ElementInterface <|-- Element
```

Sources:
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPageInterface.php]()
- [src/Sylius/Behat/Page/Shop/Cart/SummaryPage.php]()
- [src/Sylius/Behat/Resources/config/services/elements/admin.xml]()

### UI Testing Workflow

The UI testing flow typically follows these steps:

1. Open a specific page using the page object (e.g., `Sylius\Behat\Page\Shop\Cart\SummaryPage::open()`).
2. Interact with page elements (filling forms, clicking buttons).
3. Assert the expected state of the page.
4. Navigate to the next page in the workflow.

UI context classes provide step definitions that use page objects to implement business-specific test steps.

Sources:
- [src/Sylius/Behat/Context/Ui/Shop/CartContext.php]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/checkout.yml]()

## Test Suite Organization

Sylius organizes test suites by functionality and testing approach. There are separate suites for UI testing, API testing, domain testing, and hybrid approaches. For details, see [Behat Testing Architecture](#6.1).

### Test Suite Structure

| Suite Type | Purpose | Example Suites |
|------------|---------|----------------|
| UI Suites | Test the application through the browser interface | `ui_checkout`, `ui_managing_orders` |
| API Suites | Test the REST API endpoints | `api_checkout`, `api_managing_orders` |
| CLI Suites | Test console commands | `cli_installer`, `cli_managing_resources` |
| Domain Suites | Test business logic directly | `domain_cart`, `domain_promotion` |
| Hybrid Suites | Combine multiple testing approaches | `hybrid_addressing`, `hybrid_user` |

Sources:
- [src/Sylius/Behat/Resources/config/suites.yml]()
- [src/Sylius/Behat/Resources/config/suites/api/checkout/checkout.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/checkout.yml]()
- [src/Sylius/Behat/Resources/config/suites/ui/checkout/paying_for_order.yml]()

## Shared Infrastructure Services

### Shared Storage

The `Sylius\Behat\Service\SharedStorageInterface` service provides a way to share state between different contexts and steps during a test scenario. It acts as a key-value store that persists throughout a scenario's execution. For details, see [Test Data Management](#6.5).

Sources:
- [src/Sylius/Behat/Service/SharedStorageInterface.php]()

### Data Transformers

Transformer contexts convert string representations in Gherkin steps to PHP objects, such as transforming product names to `ProductInterface` instances. For details, see [Test Context System](#6.2).

### Setup Contexts

Setup contexts are used to prepare the application state before test execution, such as creating products, customers, or orders. For details, see [Test Data Management](#6.5).

Sources:
- [src/Sylius/Behat/Context/Setup/CartContext.php]()

## Writing Effective Tests

### API Test Example

A typical API test involves:

1. Setting up test data using setup contexts.
2. Executing API actions using API contexts, for example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext::iAddIt()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:144-148]().
3. Asserting the expected results using `Sylius\Behat\Client\ResponseCheckerInterface`, for example, `Sylius\Behat\Context\Api\Admin\ManagingProductsContext::theProductShouldBeInTheRegistry()` [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:240-249]().

Example feature file structure:

```gherkin
Feature: Adding items to the cart
  In order to select items for purchase
  As a Visitor
  I want to be able to add products to my cart

  Background:
    Given the store has a product "Sylius T-Shirt" priced at "$19.99"
    And the store has a product "Sylius Mug" priced at "$5.99"

  Scenario: Adding a simple product to the cart
    When I add "Sylius T-Shirt" product to the cart
    Then I should be notified that the product has been successfully added
    And I should see "Sylius T-Shirt" with quantity 1 in my cart
    And my cart total should be "$19.99"
```
Sources:
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:144-148]()
- [src/Sylius/Behat/Context/Api/Admin/ManagingProductsContext.php:240-249]()

### UI Test Example

A typical UI test involves:

1. Setting up test data using setup contexts.
2. Navigating through pages using UI contexts.
3. Interacting with UI elements.
4. Asserting the expected page state.

Example UI test structure follows a similar Gherkin format but uses UI-specific step definitions.

## Test Environment Configuration

The testing infrastructure uses a dedicated Docker environment for test execution, ensuring consistent test results across different environments.

Sources:
- [docker-compose.test.yml]()

## Conclusion

The Sylius testing framework provides a comprehensive solution for testing e-commerce functionality at different levels - from UI interactions to API endpoints and domain logic. By leveraging Behat and custom abstractions, it enables readable, maintainable tests that verify business requirements.

For specific information on Behat testing architecture, see [Behat Testing Architecture](#6.1).
For details about the test context system, see [Test Context System](#6.2).
For details about API testing, see [API Testing Infrastructure](#6.3).
For details about UI testing, see [UI Testing with Page Objects](#6.4).
For details about test data management, see [Test Data Management](#6.5).

---

