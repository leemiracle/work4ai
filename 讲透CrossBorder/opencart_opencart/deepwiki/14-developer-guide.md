<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 14 Developer Guide · fetched 2026-11-17 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Lint.yml](.github/workflows/Lint.yml)
- [.php-cs-fixer.php](.php-cs-fixer.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [phpstan.neon](phpstan.neon)
- [tools/php-cs-fixer.phar](tools/php-cs-fixer.phar)
- [tools/phpstan.phar](tools/phpstan.phar)
- [tools/phpstan/LoadedProperty.php](tools/phpstan/LoadedProperty.php)
- [tools/phpstan/RegistryPropertyReflectionExtension.php](tools/phpstan/RegistryPropertyReflectionExtension.php)
- [upload/assets/framework/component/currency.js](upload/assets/framework/component/currency.js)
- [upload/assets/framework/component/modal.js](upload/assets/framework/component/modal.js)
- [upload/assets/framework/component/pagination.js](upload/assets/framework/component/pagination.js)
- [upload/assets/framework/library/cart.js](upload/assets/framework/library/cart.js)
- [upload/assets/framework/library/config.js](upload/assets/framework/library/config.js)
- [upload/assets/framework/library/currency.js](upload/assets/framework/library/currency.js)
- [upload/assets/framework/library/language.js](upload/assets/framework/library/language.js)
- [upload/assets/framework/library/loader.js](upload/assets/framework/library/loader.js)
- [upload/assets/framework/library/local.js](upload/assets/framework/library/local.js)
- [upload/assets/framework/library/session.js](upload/assets/framework/library/session.js)
- [upload/assets/framework/library/storage.js](upload/assets/framework/library/storage.js)
- [upload/assets/framework/library/tax.js](upload/assets/framework/library/tax.js)
- [upload/assets/framework/library/template.js](upload/assets/framework/library/template.js)
- [upload/assets/framework/library/webcomponent.js](upload/assets/framework/library/webcomponent.js)
- [upload/system/library/session/redis.php](upload/system/library/session/redis.php)
- [upload/system/storage/vendor/autoload.php](upload/system/storage/vendor/autoload.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/Connect/ConnectClient.php](upload/system/storage/vendor/aws/aws-sdk-php/src/Connect/ConnectClient.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/SageMaker/SageMakerClient.php](upload/system/storage/vendor/aws/aws-sdk-php/src/SageMaker/SageMakerClient.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/Sdk.php](upload/system/storage/vendor/aws/aws-sdk-php/src/Sdk.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/bedrock-runtime/2023-09-30/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/bedrock-runtime/2023-09-30/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/codebuild/2016-10-06/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/codebuild/2016-10-06/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/cognito-idp/2016-04-18/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/cognito-idp/2016-04-18/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/paginators-1.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/connect/2017-08-08/paginators-1.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/ec2/2016-11-15/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/ec2/2016-11-15/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/endpoints.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/endpoints.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/fms/2018-01-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/fms/2018-01-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/fsx/2018-03-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/fsx/2018-03-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/glue/2017-03-31/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/glue/2017-03-31/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/opensearch/2021-01-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/opensearch/2021-01-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/s3/2006-03-01/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/s3/2006-03-01/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/api-2.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/paginators-1.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/sagemaker/2017-07-24/paginators-1.json.php)
- [upload/system/storage/vendor/aws/aws-sdk-php/src/data/securityhub/2018-10-26/api-2.json.php](upload/system/storage/vendor/aws/aws-sdk-php/src/data/securityhub/2018-10-26/api-2.json.php)
- [upload/system/storage/vendor/bin/pscss](upload/system/storage/vendor/bin/pscss)
- [upload/system/storage/vendor/composer/autoload_static.php](upload/system/storage/vendor/composer/autoload_static.php)
- [upload/system/storage/vendor/composer/installed.json](upload/system/storage/vendor/composer/installed.json)
- [upload/system/storage/vendor/composer/installed.php](upload/system/storage/vendor/composer/installed.php)

</details>



This section provides an overview of key developer-facing aspects of the OpenCart platform. It covers the client-side JavaScript framework, the REST API for headless integrations, the reporting extension system, and integrations with the OpenBay marketplace. Each topic is introduced at a high level, with links to dedicated child pages for in-depth technical details.

## JavaScript Framework and Web Components

OpenCart utilizes a client-side JavaScript framework located in `upload/assets/framework/` to manage various frontend functionalities. This framework includes several core libraries that handle common tasks such as templating, data loading, and state management.

The `Loader` class (`upload/assets/framework/library/loader.js` [7-84]()) acts as a central point for asynchronously loading other framework libraries and resources like configurations, languages, and templates. For instance, it can fetch configuration files using the `config()` method [upload/assets/framework/library/loader.js:87-95]() or render templates via the `template()` method [upload/assets/framework/library/loader.js:59-67]().

The `template` library, which uses `curlytag` [upload/assets/framework/library/template.js:1](), provides a Twig-like templating engine for client-side rendering, supporting various control structures like `if`, `for`, and `switch`, as well as filters for data manipulation.

Other essential libraries within this framework include:
- `Config`: Manages configuration data, allowing for dynamic loading of JSON configuration files [upload/assets/framework/library/config.js:1-65]().
- `Language`: Handles language string loading from JSON files [upload/assets/framework/library/language.js:1-65]().
- `Storage`: Provides a mechanism for fetching and caching data, often used for localization data like currencies and tax rates [upload/assets/framework/library/storage.js:1-65]().
- `Cart`: Manages shopping cart logic, including adding and removing items [upload/assets/framework/library/cart.js:12-20](). It interacts with other libraries like `session` and `tax` [upload/assets/framework/library/cart.js:3-5]().
- `Currency`: Provides functionality for formatting and converting currency values [upload/assets/framework/library/currency.js:5-61]().
- `Tax`: Handles tax calculations based on geo-zones and tax classes [upload/assets/framework/library/tax.js:11-109]().
- `Session`: Manages client-side session data [upload/assets/framework/library/session.js]().

Additionally, the admin interface uses `common.js` for AJAX patterns and custom HTML elements like `<x-switch>`, `<x-currency>`, and `<x-country>` to enhance user interaction. These custom elements extend the `WebComponent` class [upload/assets/framework/library/webcomponent.js:1](), providing reactive behavior.

For details, see [JavaScript Framework and Web Components](#14.1).

### JavaScript Framework Core Libraries
```mermaid
graph TD
    Loader["Loader (loader.js)"] --> Config["Config (config.js)"]
    Loader --> Event["Event (event.js)"]
    Loader --> Language["Language (language.js)"]
    Loader --> Storage["Storage (storage.js)"]
    Loader --> Template["Template (template.js)"]
    Loader --> Session["Session (session.js)"]
    Loader --> Cart["Cart (cart.js)"]
    Loader --> Tax["Tax (tax.js)"]

    Template -- "Uses" --> Curlytag["curlytag (curlytag.js)"]
    Cart -- "Uses" --> Session
    Cart -- "Uses" --> Tax
    Tax -- "Loads data from" --> Storage
    Currency["Currency (currency.js)"] -- "Loads data from" --> Storage
    WebComponent["WebComponent (webcomponent.js)"] -- "Extended by" --> XSwitch["x-switch"]
    WebComponent -- "Extended by" --> XCurrency["x-currency (component/currency.js)"]
    WebComponent -- "Extended by" --> XCountry["x-country"]
```
Sources:
- `upload/assets/framework/library/loader.js`
- `upload/assets/framework/library/config.js`
- `upload/assets/framework/library/language.js`
- `upload/assets/framework/library/storage.js`
- `upload/assets/framework/library/template.js`
- `upload/assets/framework/library/cart.js`
- `upload/assets/framework/library/currency.js`
- `upload/assets/framework/library/tax.js`
- `upload/assets/framework/library/session.js`
- `upload/assets/framework/library/webcomponent.js`
- `upload/assets/framework/component/currency.js`

## REST API

OpenCart provides a RESTful API primarily for headless e-commerce integrations and for the admin order editor. This API allows external applications to interact with the OpenCart catalog data programmatically.

Key aspects of the REST API include:
- **API Authentication**: Secure access to API endpoints.
- **`sale/order`**: Endpoints for managing orders, including creation, retrieval, and updates.
- **`sale/cart`**: Endpoints for managing the shopping cart, allowing additions, removals, and updates to cart contents.
- **`sale/customer`**: Endpoints for customer management, such as registration, login, and retrieving customer details.
- **`sale/shipping`**: Endpoints related to shipping methods and calculations.
- **`sale/payment`**: Endpoints for processing payments and managing payment methods.

This API facilitates building custom storefronts, mobile applications, or integrating OpenCart with other business systems.

For details, see [REST API](#14.2).

## Reporting and Analytics Extensions

OpenCart includes a robust reporting extension system that allows administrators to gain insights into various aspects of their store's performance. The system is designed to be extensible, enabling developers to create custom reports.

Reports are typically implemented as extensions, with dedicated controllers and models. For example, the `ProductViewed` report is handled by `upload/extension/opencart/admin/controller/report/product_viewed.php` [1-229]() and its corresponding model. Similarly, `SaleOrder` report is managed by `upload/extension/opencart/admin/controller/report/sale_order.php` [1-219]().

The core reporting areas include:
- **Sales Reports**: Such as `SaleOrder` [upload/extension/opencart/admin/controller/report/sale_order.php](), `SaleTax` [upload/extension/opencart/admin/controller/report/sale_tax.php](), `SaleShipping` [upload/extension/opencart/admin/controller/report/sale_shipping.php](), and `SaleCoupon` [upload/extension/opencart/admin/controller/report/sale_coupon.php]().
- **Customer Reports**: Including `CustomerOrder` [upload/extension/opencart/admin/controller/report/customer_order.php](), `CustomerActivity` [upload/extension/opencart/admin/controller/report/customer_activity.php](), `CustomerSearch` [upload/extension/opencart/admin/controller/report/customer_search.php](), and `CustomerTransaction` [upload/extension/opencart/admin/controller/report/customer_transaction.php]().
- **Product Reports**: Such as `ProductViewed` [upload/extension/opencart/admin/controller/report/product_viewed.php]() and `ProductPurchased` [upload/extension/opencart/admin/controller/report/product_purchased.php]().
- **Marketing Reports**: For tracking marketing campaign effectiveness, like the `Marketing` report [upload/extension/opencart/admin/controller/report/marketing.php]().
- **Subscription Reports**: For recurring payment and subscription analytics.

Developers can create new report extensions by following the existing structure of controllers and models, registering them within the OpenCart extension system.

For details, see [Reporting and Analytics Extensions](#14.3).

### Reporting Extension Structure
```mermaid
graph TD
    A[Admin Panel] --> B{Report Extension Controller}
    B --> C[Model (e.g., model_extension_opencart_report_product_viewed)]
    C --> D[Database]
    B --> E[View (e.g., product_viewed_form.twig)]

    subgraph "Example: Product Viewed Report"
        B_PV["Controller: ProductViewed (extension/opencart/admin/controller/report/product_viewed.php)"]
        C_PV["Model: model_extension_opencart_report_product_viewed"]
        E_PV["View: product_viewed_form.twig"]
    end

    B_PV -- "Loads language, sets title, breadcrumbs" --> A
    B_PV -- "Calls model methods (e.g., getTotal(), getViewed())" --> C_PV
    C_PV -- "Queries product data" --> D
    B_PV -- "Renders report data" --> E_PV
```
Sources:
- `upload/extension/opencart/admin/controller/report/product_viewed.php`
- `upload/extension/opencart/admin/controller/report/sale_order.php`
- `upload/extension/opencart/admin/controller/report/sale_coupon.php`
- `upload/extension/opencart/admin/controller/report/sale_return.php`
- `upload/extension/opencart/admin/controller/report/customer_order.php`
- `upload/extension/opencart/admin/controller/report/product_purchased.php`
- `upload/extension/opencart/admin/controller/report/sale_shipping.php`
- `upload/extension/opencart/admin/controller/report/sale_tax.php`
- `upload/extension/opencart/admin/controller/report/marketing.php`
- `upload/extension/opencart/admin/controller/report/customer_transaction.php`
- `upload/extension/opencart/admin/controller/report/customer_search.php`
- `upload/extension/opencart/admin/controller/report/customer_activity.php`

---

