<!-- source: DeepWiki mcp.deepwiki.com · repo PrestaShop/PrestaShop · page 5 Controllers and Request Handling · fetched 2026-11-17 -->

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

