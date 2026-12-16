<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 6 User Interface Systems · fetched 2026-11-17 -->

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

