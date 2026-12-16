<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 8 Testing Infrastructure · fetched 2026-11-17 -->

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

