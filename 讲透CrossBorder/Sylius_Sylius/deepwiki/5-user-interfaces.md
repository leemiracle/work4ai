<!-- source: DeepWiki mcp.deepwiki.com · repo Sylius/Sylius · page 5 User Interfaces · fetched 2026-11-17 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Sylius/Behat/Behaviour/Toggles.php](src/Sylius/Behat/Behaviour/Toggles.php)
- [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php](src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPage.php](src/Sylius/Behat/Page/Admin/Locale/IndexPage.php)
- [src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php](src/Sylius/Behat/Page/Admin/Locale/IndexPageInterface.php)
- [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php](src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php)
- [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml](src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml](src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml](src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml)
- [src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml](src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml)
- [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml](src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml)
- [src/Sylius/Bundle/UiBundle/.gitignore](src/Sylius/Bundle/UiBundle/.gitignore)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php](src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php)
- [src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php](src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services.php](src/Sylius/Bundle/UiBundle/Resources/config/services.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php](src/Sylius/Bundle/UiBundle/Resources/config/services/controller.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php](src/Sylius/Bundle/UiBundle/Resources/config/services/form.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/error_renderer.php)
- [src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php](src/Sylius/Bundle/UiBundle/Resources/config/services/twig/ux.php)
- [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml](src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml)

</details>



Sylius provides two distinct user interfaces: the **Shop Interface** for customers to browse products and make purchases, and the **Admin Interface** for store administrators to manage products, orders, and other aspects of the e-commerce platform. This document explains the architecture, components, and customization points of these interfaces.

For information about the core architecture that powers these interfaces, see [Architecture Overview](#1.1).

## UI Architecture

Sylius implements a clear separation between its two main interfaces while sharing common UI components through the `SyliusUiBundle`. This architecture enables specialized experiences for different user types while maintaining consistency and code reuse.

```mermaid
graph TD
    UiBundle["SyliusUiBundle<br>(Core UI Components)"]
    AdminBundle["SyliusAdminBundle<br>(Admin Interface)"]
    ShopBundle["SyliusShopBundle<br>(Shop Interface)"]

    UiBundle --> AdminBundle
    UiBundle --> ShopBundle

    AdminBundle --> AdminTemplates["Admin Templates"]
    AdminBundle --> AdminAssets["Admin Assets"]
    AdminBundle --> AdminRoutes["Admin Routes"]

    ShopBundle --> ShopTemplates["Shop Templates"]
    ShopBundle --> ShopAssets["Shop Assets"]
    ShopBundle --> ShopRoutes["Shop Routes"]

    AdminBundle --> GridSystem["Grid System"]
    ShopBundle --> ProductDisplay["Product Display"]

    GridSystem --> ResourceManagement["Resource Management"]
    ProductDisplay --> ShoppingExperience["Shopping Experience"]
```

The UiBundle serves as the foundation providing shared translations, base templates, and UI components. The Admin and Shop bundles extend this foundation with interface-specific implementations.

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml
- src/Sylius/Bundle/ShopBundle/Resources/config/app/config.yml

## UI Bundle Foundation

The `SyliusUiBundle` serves as the foundational layer for all user interfaces in Sylius. It provides shared components, translation infrastructure, and common templates that are utilized by both the Admin and Shop bundles. This approach ensures consistency and reusability across the platform's UIs.

The bundle defines common UI elements and translations, such as general labels, form elements, and action buttons, which are then inherited and potentially overridden by specific interface bundles. For example, the `sylius.ui` translation domain contains many generic labels like `sylius.ui.add` or `sylius.ui.edit` [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:28-29]().

It also integrates with Symfony UX components, allowing for dynamic and interactive UI elements. The configuration for these components, including live component tags and anonymous component template prefixes, is managed within the `SyliusUiBundle` [src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php:30-48]().

For details, see [UI Bundle Foundation](#5.1).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Bundle/UiBundle/DependencyInjection/Configuration.php
- src/Sylius/Bundle/UiBundle/DependencyInjection/SyliusUiExtension.php

## Admin Interface

The Admin Interface provides a comprehensive system for managing all aspects of a Sylius e-commerce store. It's organized into logical sections for catalog management, sales, customer management, marketing, and configuration.

### Navigation Structure

The Admin menu is built by the `MainMenuBuilder` [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:22]() and organized into hierarchical sections. Each menu item is defined with a label (often a translation key like `sylius.ui.dashboard` [src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php:56]()) and a route.

```mermaid
graph TD
    Dashboard["Dashboard"]

    Dashboard --> Catalog["Catalog"]
    Dashboard --> Sales["Sales"]
    Dashboard --> Customers["Customers"]
    Dashboard --> Marketing["Marketing"]
    Dashboard --> Configuration["Configuration"]
    Dashboard --> OfficialSupport["Official Support"]
    Dashboard --> Administration["Administration"]

    Catalog --> Products["Products"]
    Catalog --> Taxons["Taxons"]
    Catalog --> Inventory["Inventory"]
    Catalog --> Attributes["Attributes"]
    Catalog --> Options["Options"]
    Catalog --> AssociationTypes["Association Types"]

    Sales --> Orders["Orders"]
    Sales --> Payments["Payments"]
    Sales --> Shipments["Shipments"]

    Customers --> CustomersList["Customers List"]
    Customers --> Groups["Customer Groups"]

    Marketing --> CartPromotions["Cart Promotions"]
    Marketing --> CatalogPromotions["Catalog Promotions"]
    Marketing --> ProductReviews["Product Reviews"]

    Configuration --> Channels["Channels"]
    Configuration --> Countries["Countries"]
    Configuration --> Currencies["Currencies"]
    Configuration --> PaymentMethods["Payment Methods"]
    Configuration --> ShippingMethods["Shipping Methods"]
    Configuration --> Locales["Locales"]
    Configuration --> AdminUsers["Administrators"]
```

Sources:
- src/Sylius/Bundle/AdminBundle/Menu/MainMenuBuilder.php
- src/Sylius/Bundle/AdminBundle/Resources/translations/messages.en.yml

### Admin Routes

The admin routes are prefixed with `/admin` by default (configurable via `SYLIUS_ADMIN_ROUTING_PATH_NAME` environment variable) [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:8-9]() and organized by resource type. The main routing file `src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml` imports specific routes for each resource type, such as `sylius_admin_product` for product management [src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml:66]().

For details, see [Admin Interface](#5.2).

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/routing.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml

## Shop Interface

The Shop Interface is the customer-facing storefront that allows users to browse products, make purchases, and manage their accounts.

### Product Browsing Flow

The product browsing experience is central to the shop interface:

```mermaid
graph TD
    HomePage["Homepage"] --> TaxonPage["Taxon/Category Page"]
    TaxonPage --> ProductIndex["Product Listing Page"]
    ProductIndex --> ProductShow["Product Detail Page"]
    ProductShow --> Cart["Shopping Cart"]

    ProductIndex -- "Filter/Sort" --> ProductIndex
    ProductShow -- "Select Variant" --> ProductShow
    ProductShow -- "Add to Cart" --> Cart

    subgraph "Product Repository"
        findLatestByChannel["findLatestByChannel()"]
        createShopListQueryBuilder["createShopListQueryBuilder()"]
        findOneByChannelAndSlug["findOneByChannelAndSlug()"]
    end

    TaxonPage -- "Query Products" --> createShopListQueryBuilder
    HomePage -- "Featured Products" --> findLatestByChannel
    ProductShow -- "Find Product" --> findOneByChannelAndSlug
```

The product show page is a complex component that displays product details, variants, options, images, pricing, and add-to-cart functionality.

### Shop Grid System

The shop also uses grids, particularly for customer account areas like order history. The `sylius_shop_account_order` grid [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:6]() defines how customer orders are displayed, including fields for order number, date, shipping address, total, and state. It also includes actions like `shop_show` to view order details and `shop_pay` to proceed with payment [src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml:53-69]().

```mermaid
graph LR
    ShopAccount["Shop Account"] --> OrderGrid["Order History Grid"]
    OrderGrid --> OrderShow["Order Details"]

    OrderGrid -- "Lists Orders" --> CustomerOrders["Customer Orders"]
    OrderShow -- "Shows Details" --> OrderDetails["Order Details"]
```

For details, see [Shop Interface](#5.3).

Sources:
- src/Sylius/Bundle/ShopBundle/Resources/config/grids/account/order.yml

## Forms and Validation

Sylius leverages Symfony's Form component for building forms across both Admin and Shop interfaces. This includes a robust system for defining form types, extending existing forms, transforming data, and applying validation constraints.

Form types are defined as services and tagged with `form.type`. For example, the `SecurityLoginType` is defined as `sylius.form.type.security_login` and tagged as `form.type` [src/Sylius/Bundle/UiBundle/Resources/config/services/form.php:21](). Validation rules are typically defined using Symfony's Validator component, allowing for flexible validation logic and error message localization.

For details, see [Forms and Validation](#5.4).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/config/services/form.php

## Grid System

The grid system is a core component in Sylius user interfaces, primarily used in the admin interface but also in some parts of the shop. It provides a flexible way to display tabular data with features like filtering, sorting, and bulk actions.

### Grid Definition Structure

A grid definition typically includes:

1.  **Driver**: Specifies the data source (usually Doctrine ORM)
2.  **Fields**: Defines what columns to display, often using Twig templates for custom rendering [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:20-27]()
3.  **Filters**: Specifies available filters, which can be of various types like `string`, `date`, `entity`, or `select` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:39-50]()
4.  **Actions**: Defines item and bulk actions, such as `create`, `update`, `delete`, or `apply_transition` [src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml:21-27]()
5.  **Sorting**: Default and available sorting options

Example grid configuration for products:

```yaml
sylius_grid:
    grids:
        sylius_admin_product:
            driver:
                name: doctrine/orm
                options:
                    class: "%sylius.model.product.class%"
                    repository:
                        method: createListQueryBuilder
                        arguments: ["expr:service('sylius.context.locale').getLocaleCode()"]
            sorting:
                code: asc
            fields:
                image:
                    type: twig
                    label: sylius.ui.image
                    path: .
                    options:
                        template: "@SyliusAdmin/product/grid/field/product_image.html.twig"
                # more fields...
            filters:
                search:
                    type: string
                    label: sylius.ui.search
                    options:
                        fields: [code, translation.name]
                # more filters...
            actions:
                # various actions...
```

For details, see [Grid System](#5.5).

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/grids/taxon.yml
- src/Sylius/Bundle/AdminBundle/Resources/config/app/config.yml

## Internationalization and Localization

Sylius provides comprehensive support for internationalization (i18n) and localization (l10n), allowing stores to operate in multiple languages and currencies across different channels.

Locale management is handled through the Admin interface, where administrators can add or remove available locales [src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php:44-48](). The system uses Symfony's Translation component, with translation messages stored in YAML files, such as `messages.en.yml` for English translations [src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml:1](). This allows for easy customization and extension of all UI texts.

Currency handling and channel-specific locale configurations are also integral parts of the localization system, ensuring that product prices and content are displayed correctly based on the customer's context.

For details, see [Internationalization and Localization](#5.6).

Sources:
- src/Sylius/Bundle/UiBundle/Resources/translations/messages.en.yml
- src/Sylius/Behat/Context/Ui/Admin/ManagingLocalesContext.php

## UI Components

Sylius provides several UI components used across both interfaces:

### Modals and Confirmations

Modals are used for confirmations (e.g., deletion) and additional information. The shop interface uses components like:

```html
{% component 'sylius_shop:delete_modal', {
    id: id,
    path: path,
    label: action.label,
    icon: action.icon
} %}
```

Sources:
- src/Sylius/Bundle/ShopBundle/templates/shared/components/delete_modal.html.twig
- src/Sylius/Bundle/ShopBundle/templates/shared/components/confirmation_modal.html.twig

### Grid Actions

Grid actions provide consistent buttons for CRUD operations:

```html
{% import '@SyliusShop/shared/buttons.html.twig' as buttons %}

{{ buttons.default(path, label, 'update', null, 'btn-sm btn-outline-gray') }}
```

Sources:
- src/Sylius/Bundle/ShopBundle/templates/grid/action/update.html.twig
- src/Sylius/Bundle/ShopBundle/templates/grid/action/delete.html.twig
- src/Sylius/Bundle/ShopBundle/templates/grid/action/list.html.twig

## Customization Points

Sylius provides several ways to customize the user interfaces:

1.  **Template Overriding**: Override specific templates in your project's templates directory
2.  **Grid Customization**: Modify grid definitions to change how resources are displayed
3.  **Menu Customization**: Add, remove, or modify menu items by listening to menu events
4.  **Form Customization**: Extend or replace form types for customized data entry
5.  **Asset Overrides**: Replace CSS and JavaScript to customize look and behavior

## Technical Implementation Details

### Admin Interface Request Flow

```mermaid
graph TD
    Request["Admin Request<br>/admin/products"] --> AdminController["AdminController"]
    AdminController --> Repository["ProductRepository"]
    Repository --> QueryBuilder["QueryBuilder"]
    QueryBuilder --> Data["Product Data"]
    Data --> GridHandler["Grid Handler"]
    GridHandler --> GridView["Grid View"]
    GridView --> Response["Response<br>(HTML Grid)"]
```

Sources:
- src/Sylius/Bundle/AdminBundle/Resources/config/routing/product.yml
- src/Sylius/Component/Core/Repository/ProductRepositoryInterface.php

### Shop Interface Product Flow

```mermaid
graph TD
    Request["Shop Request<br>/products/my-product"] --> ShopController["ShopController"]
    ShopController --> ChannelContext["ChannelContext"]
    ShopController --> Repository["ProductRepository"]
    ChannelContext --> Channel["Current Channel"]
    Repository --> findBySlug["findOneByChannelAndSlug()"]
    Channel --> findBySlug
    findBySlug --> ProductData["Product Data"]
    ProductData --> ProductShow["Product Show Template"]
    ProductShow --> Response["Response<br>(Product Page)"]
```

Sources:
- src/Sylius/Behat/Context/Ui/Shop/ProductContext.php
- src/Sylius/Bundle/CoreBundle/Doctrine/ORM/ProductRepository.php:158-185

## JavaScript Components

The Shop interface uses Bootstrap JavaScript components for dropdowns, tooltips, and other interactive elements:

```javascript
// Initialize tooltips
(() => {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((tooltipTriggerEl) => {
        new bootstrap.Tooltip(tooltipTriggerEl);
    });
})();
```

Sources:
- src/Sylius/Bundle/ShopBundle/Resources/assets/scripts/bootstrap.js

## Conclusion

Sylius provides a flexible and comprehensive UI system with separate interfaces for administrators and customers. The component-based architecture allows for extensive customization while maintaining consistency and best practices. Both interfaces leverage shared components like the grid system, but tailor the experience to their specific user needs.

---

