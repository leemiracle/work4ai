<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 1 Introduction to Django Oscar · fetched 2026-11-17 -->

# Introduction to Django Oscar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [README.rst](README.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/howto/how_to_handle_statics.rst](docs/source/howto/how_to_handle_statics.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/internals/contributing/bugs-and-features.rst](docs/source/internals/contributing/bugs-and-features.rst)
- [docs/source/internals/contributing/development-environment.rst](docs/source/internals/contributing/development-environment.rst)
- [docs/source/internals/contributing/index.rst](docs/source/internals/contributing/index.rst)
- [docs/source/internals/design-decisions.rst](docs/source/internals/design-decisions.rst)
- [docs/source/internals/getting_started.rst](docs/source/internals/getting_started.rst)
- [docs/source/internals/sandbox.rst](docs/source/internals/sandbox.rst)
- [docs/source/ref/platform_database_support.rst](docs/source/ref/platform_database_support.rst)
- [docs/source/releases/index.rst](docs/source/releases/index.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v2.1.rst](docs/source/releases/v2.1.rst)
- [docs/source/releases/v3.1.rst](docs/source/releases/v3.1.rst)
- [docs/source/releases/v3.2.2.rst](docs/source/releases/v3.2.2.rst)
- [docs/source/releases/v3.2.3.rst](docs/source/releases/v3.2.3.rst)
- [docs/source/releases/v3.2.4.rst](docs/source/releases/v3.2.4.rst)
- [docs/source/releases/v3.2.rst](docs/source/releases/v3.2.rst)
- [docs/source/releases/v4.0.rst](docs/source/releases/v4.0.rst)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [requirements_migrations.txt](requirements_migrations.txt)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)

</details>



Django Oscar is a domain-driven e-commerce framework for Django designed to provide a solid, customizable foundation for building online stores. This page introduces the core concepts, architecture, and key features of Oscar, providing a technical overview for developers who want to understand or use the framework.

## What is Django Oscar

Django Oscar is an open-source e-commerce framework that implements common e-commerce functionality while emphasizing flexibility through customization. It follows domain-driven design principles, organizing its codebase into apps that represent specific e-commerce domains.

```python
# Current version from src/oscar/__init__.py
VERSION = (4, 1, 0, "final")
```

The framework is designed to handle complex business requirements, from large-scale B2C sites to B2B systems with domain-specific logic. It supports a wide range of product types, including digital products, subscriptions, and products with complex variants [docs/source/index.rst:26-30]().

Sources: [src/oscar/__init__.py:2](), [package.json:3](), [README.rst:9-13](), [docs/source/index.rst:12-23]()

## Core Architecture

### Django Oscar Apps Diagram

This diagram maps the natural language domains to the specific code entities (`OscarConfig` subclasses) defined in the framework's entry point.

```mermaid
graph TD
    subgraph "Django Oscar Framework [src/oscar/__init__.py]"
        Core["oscar.config.Shop"]
        Analytics["oscar.apps.analytics.apps.AnalyticsConfig"]
        Checkout["oscar.apps.checkout.apps.CheckoutConfig"]
        Address["oscar.apps.address.apps.AddressConfig"]
        Shipping["oscar.apps.shipping.apps.ShippingConfig"]
        Catalogue["oscar.apps.catalogue.apps.CatalogueConfig"]
        Communication["oscar.apps.communication.apps.CommunicationConfig"]
        Partner["oscar.apps.partner.apps.PartnerConfig"]
        Basket["oscar.apps.basket.apps.BasketConfig"]
        Payment["oscar.apps.payment.apps.PaymentConfig"]
        Offer["oscar.apps.offer.apps.OfferConfig"]
        Order["oscar.apps.order.apps.OrderConfig"]
        Customer["oscar.apps.customer.apps.CustomerConfig"]
        Search["oscar.apps.search.apps.SearchConfig"]
        Voucher["oscar.apps.voucher.apps.VoucherConfig"]
        Wishlists["oscar.apps.wishlists.apps.WishlistsConfig"]
        Dashboard["oscar.apps.dashboard.apps.DashboardConfig"]
    end
    
    Core --> Catalogue
    Core --> Offer
    Core --> Basket
    Core --> Checkout
    Core --> Order
    Core --> Customer
    Core --> Partner
    Core --> Shipping
    Core --> Payment
    Core --> Dashboard
    
    Catalogue --> Basket
    Offer --> Basket
    Basket --> Checkout
    Checkout --> Order
    Partner --> Catalogue
    Partner --> Shipping
    Shipping --> Checkout
    Payment --> Checkout
    Customer --> Checkout
```

Sources: [src/oscar/__init__.py:24-68]()

### App Structure 

Oscar is organized as a collection of Django apps, each responsible for a specific domain within e-commerce:

| App | Purpose |
|-----|---------|
| Catalogue | Product catalog management (products, categories, attributes) [src/oscar/__init__.py:38]() |
| Partner | Fulfillment partner and stock management [src/oscar/__init__.py:41]() |
| Basket | Shopping basket functionality [src/oscar/__init__.py:42]() |
| Checkout | Multi-step checkout process [src/oscar/__init__.py:35]() |
| Order | Order processing and history [src/oscar/__init__.py:45]() |
| Customer | User accounts, profiles, and authentication [src/oscar/__init__.py:46]() |
| Offer | Promotional offers and discounts [src/oscar/__init__.py:44]() |
| Shipping | Shipping methods and calculations [src/oscar/__init__.py:37]() |
| Communication | Management of notifications and emails [src/oscar/__init__.py:40]() |
| Dashboard | Admin interface for store management [src/oscar/__init__.py:50]() |

For details on how these components interact and the project layout, see [Project Structure](#1.2).

Sources: [src/oscar/__init__.py:24-68](), [docs/source/index.rst:12-22](), [docs/source/releases/v2.1.rst:57-62]()

## Key Design Principles

Oscar uses several techniques to facilitate customization, allowing developers to "tame a spaghetti domain without writing spaghetti code" [docs/source/index.rst:14-15]().

1. **Abstract Models**: Core models are abstract, allowing you to create concrete implementations with domain-specific fields and methods.
2. **Dynamic Class Loading**: Classes are loaded via `get_class` or `get_model`, allowing you to override views and forms without modifying Oscar's code.
3. **App Configuration**: URLs and permissions are handled by `OscarConfig` classes, making customization easier [src/oscar/__init__.py:33-62]().
4. **Template Overriding**: Templates can be overridden in your project to customize appearance.

Sources: [docs/source/internals/design-decisions.rst:8-53](), [docs/source/index.rst:102-108]()

## Core E-commerce Concepts

### Product Structure Diagram

This diagram shows how product data is modeled in the `catalogue` app, bridging business concepts to code entities.

```mermaid
graph LR
    subgraph "Catalogue App Entities [oscar.apps.catalogue]"
        ProductClass["ProductClass Model"]
        Product["Product Model"]
        Category["Category Model"]
        ProductAttribute["ProductAttribute Model"]
        ProductAttributeValue["ProductAttributeValue Model"]
        
        ProductClass --> Product
        Category --> Product
        Product --> ProductAttributeValue
        ProductAttribute --> ProductAttributeValue
    end
    
    subgraph "Product Hierarchy"
        StandaloneProduct["Standalone"]
        ParentProduct["Parent"]
        ChildProduct["Child (Variant)"]
        
        Product --> StandaloneProduct
        Product --> ParentProduct
        Product --> ChildProduct
        ParentProduct --> ChildProduct
    end
```

Sources: [docs/source/releases/v1.0.rst:54-88](), [docs/source/index.rst:26-30]()

### Offer and Basket System

The offer system in Oscar allows for complex promotional rules:

- **Conditional Offers**: Combine `Condition` and `Benefit` [docs/source/index.rst:38-41]().
- **Ranges**: Define products to which offers apply.
- **Vouchers**: Built on top of the offers framework [docs/source/index.rst:41]().

The basket system manages the shopping cart and utilizes `BasketMiddleware` to manage state [docs/source/internals/getting_started.rst:149-157]().

Sources: [docs/source/index.rst:38-41](), [docs/source/internals/getting_started.rst:149-157]()

## Installation and Setup

Oscar requires specific configuration for middleware, context processors, and authentication backends to function correctly. For example, it uses `oscar.apps.customer.auth_backends.EmailBackend` to allow signing in with an email address [docs/source/internals/getting_started.rst:165-168]().

For a step-by-step guide, see [Installation and Setup](#1.1).

Sources: [docs/source/internals/getting_started.rst:61-269]()

## Frontend and Build Pipeline

Oscar's CSS is built using SASS, and it uses Gulp for asset management.

- **Dependencies**: Includes `bootstrap`, `jquery`, and `font-awesome` [package.json:9-30]().
- **Build Scripts**: `npm run build` runs `gulp copy` and `gulp scss` [package.json:33]().
- **Watchers**: `npm run watch` facilitates real-time development [package.json:34]().

Sources: [package.json:1-39](), [docs/source/internals/contributing/development-environment.rst:43-56]()

## Extensions

Oscar has a number of official and community extensions [README.rst:150-168]():

| Extension | Purpose |
|-----------|---------|
| `django-oscar-api` | RESTful JSON API |
| `django-oscar-paypal` | PayPal integration (Express Checkout & PayFlow Pro) |
| `django-oscar-accounts` | Managed accounts for giftcards/loyalty |
| `django-oscar-stores` | Physical stores integration |

Sources: [README.rst:150-249]()

## Conclusion

Django Oscar provides a comprehensive framework for building e-commerce applications with Django. Its domain-driven design and flexible architecture make it suitable for projects ranging from simple stores to complex B2B platforms.

For more details on specific areas:
- [Installation and Setup](#1.1)
- [Project Structure](#1.2)

---

