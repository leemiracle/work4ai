<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [README.rst](README.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/howto/how_to_change_a_url.rst](docs/source/howto/how_to_change_a_url.rst)
- [docs/source/howto/how_to_customise_a_view.rst](docs/source/howto/how_to_customise_a_view.rst)
- [docs/source/howto/how_to_customise_models.rst](docs/source/howto/how_to_customise_models.rst)
- [docs/source/howto/how_to_disable_an_app_or_feature.rst](docs/source/howto/how_to_disable_an_app_or_feature.rst)
- [docs/source/howto/how_to_handle_statics.rst](docs/source/howto/how_to_handle_statics.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/internals/contributing/bugs-and-features.rst](docs/source/internals/contributing/bugs-and-features.rst)
- [docs/source/internals/contributing/development-environment.rst](docs/source/internals/contributing/development-environment.rst)
- [docs/source/internals/contributing/index.rst](docs/source/internals/contributing/index.rst)
- [docs/source/internals/design-decisions.rst](docs/source/internals/design-decisions.rst)
- [docs/source/internals/getting_started.rst](docs/source/internals/getting_started.rst)
- [docs/source/internals/sandbox.rst](docs/source/internals/sandbox.rst)
- [docs/source/ref/platform_database_support.rst](docs/source/ref/platform_database_support.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/topics/class_loading_explained.rst](docs/source/topics/class_loading_explained.rst)
- [docs/source/topics/customisation.rst](docs/source/topics/customisation.rst)
- [docs/source/topics/fork_app.rst](docs/source/topics/fork_app.rst)
- [requirements_migrations.txt](requirements_migrations.txt)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)

</details>



This document outlines the foundational architectural design of Django Oscar, explaining its core principles, component structure, and the mechanisms that enable extensive customization. For information about how to customize Oscar for specific e-commerce requirements, see [Customization Mechanisms](#2.2).

## Overview

Django Oscar is built on a domain-driven architecture that prioritizes flexibility and customization. The framework allows developers to modify any aspect of the system without hacking the core codebase, achieved through a combination of abstract models, dynamic class loading, and app configuration.

```mermaid
graph TD
    subgraph "Django Oscar Architecture"
        CoreConfig["Core Configuration"]
        AbstractModels["Abstract Models"]
        DynamicLoading["Dynamic Class Loading"]
        AppConfig["App Configuration"]
        TemplateSystem["Template System"]
        
        CoreConfig --> AbstractModels
        CoreConfig --> DynamicLoading
        CoreConfig --> AppConfig
        CoreConfig --> TemplateSystem
        
        subgraph "Apps"
            Catalogue["Catalogue"]
            Basket["Basket"]
            Checkout["Checkout"]
            Order["Order"]
            Partner["Partner"]
            Customer["Customer"]
            Dashboard["Dashboard"]
            Offer["Offer"]
            Shipping["Shipping"]
            Payment["Payment"]
        end
        
        AppConfig --> Catalogue
        AppConfig --> Basket
        AppConfig --> Checkout
        AppConfig --> Order
        AppConfig --> Partner
        AppConfig --> Customer
        AppConfig --> Dashboard
        AppConfig --> Offer
        AppConfig --> Shipping
        AppConfig --> Payment
    end

    subgraph "Project Integration"
        ForkApp["Fork App"]
        OverrideModel["Override Model"]
        CustomView["Custom View"]
    end
    
    AbstractModels --> OverrideModel
    DynamicLoading --> CustomView
    AppConfig --> ForkApp
```

Sources: 
- [README.rst:4-14]()
- [docs/source/index.rst:12-23]()

## Domain-Driven Design

Oscar implements a domain-driven design approach, which means its architecture is organized around the e-commerce domain and its business logic rather than technical considerations. This allows developers to create applications that accurately capture the subtleties of their specific e-commerce domain.

The core principle is that the business objects can be customized to suit the domain at hand, making feature development and maintenance easier for complex e-commerce requirements. For more details on the three-tier model structure, see [Domain-Driven Design](#2.1).

```mermaid
graph TD
    subgraph "Domain Layer"
        Product["Product"]
        Order["Order"]
        Customer["Customer"]
        Basket["Basket"]
        Offer["Offer"]
    end
    
    subgraph "Application Layer"
        CatalogueApp["Catalogue App"]
        OrderApp["Order App"]
        CustomerApp["Customer App"]
        BasketApp["Basket App"]
        OfferApp["Offer App"]
    end
    
    subgraph "Infrastructure Layer"
        AbstractModels["Abstract Models"]
        DynamicLoading["Dynamic Class Loading"]
        AppConfigs["App Configurations"]
    end
    
    Product --> CatalogueApp
    Order --> OrderApp
    Customer --> CustomerApp
    Basket --> BasketApp
    Offer --> OfferApp
    
    CatalogueApp --> AbstractModels
    OrderApp --> AbstractModels
    CustomerApp --> AbstractModels
    BasketApp --> AbstractModels
    OfferApp --> AbstractModels
    
    CatalogueApp --> DynamicLoading
    OrderApp --> DynamicLoading
    CustomerApp --> DynamicLoading
    BasketApp --> DynamicLoading
    OfferApp --> DynamicLoading
    
    CatalogueApp --> AppConfigs
    OrderApp --> AppConfigs
    CustomerApp --> AppConfigs
    BasketApp --> AppConfigs
    OfferApp --> AppConfigs
```

Sources:
- [README.rst:4-13]()
- [docs/source/index.rst:12-23]()

## App Structure

Oscar is organized as a collection of Django apps, each responsible for a specific area of e-commerce functionality. Each app contains models, views, and templates related to its domain area. The modular structure allows for replacing or extending individual apps without affecting the rest of the system.

```mermaid
graph TB
    subgraph "Oscar Apps Structure"
        Shop["oscar.config.Shop"]
        
        subgraph "Core Apps"
            Catalogue["oscar.apps.catalogue.apps.CatalogueConfig"]
            Basket["oscar.apps.basket.apps.BasketConfig"]
            Checkout["oscar.apps.checkout.apps.CheckoutConfig"]
            Order["oscar.apps.order.apps.OrderConfig"]
            Customer["oscar.apps.customer.apps.CustomerConfig"]
            Offer["oscar.apps.offer.apps.OfferConfig"]
            Partner["oscar.apps.partner.apps.PartnerConfig"]
            Shipping["oscar.apps.shipping.apps.ShippingConfig"]
            Payment["oscar.apps.payment.apps.PaymentConfig"]
            Address["oscar.apps.address.apps.AddressConfig"]
            Analytics["oscar.apps.analytics.apps.AnalyticsConfig"]
            Voucher["oscar.apps.voucher.apps.VoucherConfig"]
            Wishlist["oscar.apps.wishlists.apps.WishlistsConfig"]
            Search["oscar.apps.search.apps.SearchConfig"]
            Communication["oscar.apps.communication.apps.CommunicationConfig"]
        end
        
        subgraph "Dashboard Apps"
            Dashboard["oscar.apps.dashboard.apps.DashboardConfig"]
            DashboardCatalogue["oscar.apps.dashboard.catalogue.apps.CatalogueDashboardConfig"]
            DashboardOrders["oscar.apps.dashboard.orders.apps.OrdersDashboardConfig"]
            DashboardOffers["oscar.apps.dashboard.offers.apps.OffersDashboardConfig"]
            DashboardPartners["oscar.apps.dashboard.partners.apps.PartnersDashboardConfig"]
            DashboardUsers["oscar.apps.dashboard.users.apps.UsersDashboardConfig"]
            DashboardReports["oscar.apps.dashboard.reports.apps.ReportsDashboardConfig"]
            DashboardRanges["oscar.apps.dashboard.ranges.apps.RangesDashboardConfig"]
            DashboardPages["oscar.apps.dashboard.pages.apps.PagesDashboardConfig"]
            DashboardReviews["oscar.apps.dashboard.reviews.apps.ReviewsDashboardConfig"]
            DashboardVouchers["oscar.apps.dashboard.vouchers.apps.VouchersDashboardConfig"]
            DashboardComms["oscar.apps.dashboard.communications.apps.CommunicationsDashboardConfig"]
            DashboardShipping["oscar.apps.dashboard.shipping.apps.ShippingDashboardConfig"]
        end
        
        Shop --> Catalogue
        Shop --> Basket
        Shop --> Checkout
        Shop --> Order
        Shop --> Customer
        Shop --> Offer
        Shop --> Partner
        Shop --> Shipping
        Shop --> Payment
        Shop --> Address
        Shop --> Analytics
        Shop --> Voucher
        Shop --> Wishlist
        Shop --> Search
        Shop --> Communication
        
        Shop --> Dashboard
        Dashboard --> DashboardCatalogue
        Dashboard --> DashboardOrders
        Dashboard --> DashboardOffers
        Dashboard --> DashboardPartners
        Dashboard --> DashboardUsers
        Dashboard --> DashboardReports
        Dashboard --> DashboardRanges
        Dashboard --> DashboardPages
        Dashboard --> DashboardReviews
        Dashboard --> DashboardVouchers
        Dashboard --> DashboardComms
        Dashboard --> DashboardShipping
    end
```

Sources:
- [docs/source/internals/getting_started.rst:83-124]()

## Core Architectural Principles

### Abstract Models

Oscar's models are designed to be abstract, allowing for customization without modifying the core codebase. Each core app typically defines abstract base classes. Concrete implementations are provided in the accompanying `models.py` module. Developers can inject their own fields by subclassing the abstract models before the concrete models are loaded. For implementation details, see [Customization Mechanisms](#2.2).

Sources:
- [docs/source/topics/fork_app.rst:36-55]()
- [docs/source/topics/customisation.rst:116-120]()

### Dynamic Class Loading

Oscar implements a dynamic class loading mechanism that allows any class (including views, forms, etc.) to be overridden. This is achieved through functions like `get_class` and `get_model` which look for custom implementations in forked apps before falling back to Oscar's default.

```mermaid
graph TD
    subgraph "Dynamic Class Loading"
        GetClass["get_class() Function"]
        
        App1["App in Project"]
        App2["App in Oscar"]
        
        Class1["Class in Project"]
        Class2["Class in Oscar"]
        
        GetClass -- "1. Looks in" --> App1
        GetClass -- "2. Falls back to" --> App2
        
        App1 -- "May contain" --> Class1
        App2 -- "Contains" --> Class2
        
        GetClass -- "Returns" --> Class1
        GetClass -- "Or returns" --> Class2
    end
```

Sources:
- [docs/source/topics/customisation.rst:116-120]()
- [docs/source/topics/customisation.rst:128-137]()

### App Configuration

Oscar uses Django's app configuration system. Core apps inherit from base config classes like `oscar.apps.catalogue.apps.CatalogueConfig`. These configurations manage the registration of URLs and permissions. The `oscar.config.Shop` class acts as a high-level entry point for the shop's application configuration [docs/source/internals/getting_started.rst:94]().

Sources:
- [docs/source/internals/getting_started.rst:94-124]()
- [docs/source/topics/fork_app.rst:72-88]()

### Template Overriding

Oscar's templates can be customized by creating templates in your project with the same path as Oscar's templates. Django's template loader will use your template instead of Oscar's when there's a match. Developers can also use the `oscar_fork_statics` management command to copy Oscar's assets into their project for easier modification [docs/source/howto/how_to_handle_statics.rst:95-107]().

Sources:
- [docs/source/howto/how_to_handle_statics.rst:61-93]()
- [docs/source/howto/how_to_handle_statics.rst:95-107]()

## Configuration and Customization

Oscar's behavior is heavily influenced by its configuration settings. Default values are defined in `oscar.defaults`. Key settings include:
*   `OSCAR_SHOP_NAME`: The name of the store.
*   `OSCAR_ORDER_STATUS_PIPELINE`: Defines the flow of order states.
*   `OSCAR_DASHBOARD_NAVIGATION`: Controls the sidebar menu in the admin dashboard.

For a comprehensive list of configuration options, see [Configuration Settings](#2.3).

To facilitate the extension of Oscar, the framework provides management commands such as `oscar_fork_app` to clone a core app into the local project [docs/source/topics/customisation.rst:49]().

Sources:
- [docs/source/internals/getting_started.rst:65-66]()
- [docs/source/topics/customisation.rst:40-57]()
- [docs/source/howto/how_to_handle_statics.rst:95-107]()

## Related Pages
- [Domain-Driven Design](#2.1)
- [Customization Mechanisms](#2.2)
- [Configuration Settings](#2.3)

---

