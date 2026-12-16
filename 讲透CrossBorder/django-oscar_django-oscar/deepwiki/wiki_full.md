# Page: Introduction to Django Oscar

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/howto/how_to_handle_statics.rst](docs/source/howto/how_to_handle_statics.rst)
- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/internals/contributing/bugs-and-features.rst](docs/source/internals/contributing/bugs-and-features.rst)
- [docs/source/internals/contributing/development-environment.rst](docs/source/internals/contributing/development-environment.rst)
- [docs/source/internals/contributing/index.rst](docs/source/internals/contributing/index.rst)
- [docs/source/internals/design-decisions.rst](docs/source/internals/design-decisions.rst)
- [docs/source/internals/getting_started.rst](docs/source/internals/getting_started.rst)
- [docs/source/internals/sandbox.rst](docs/source/internals/sandbox.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/platform_database_support.rst](docs/source/ref/platform_database_support.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [requirements_migrations.txt](requirements_migrations.txt)
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/partner/exceptions.py](src/oscar/apps/partner/exceptions.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [src/oscar/management/commands/oscar_cleanup_alerts.py](src/oscar/management/commands/oscar_cleanup_alerts.py)
- [src/oscar/management/commands/oscar_fork_app.py](src/oscar/management/commands/oscar_fork_app.py)
- [src/oscar/management/commands/oscar_fork_statics.py](src/oscar/management/commands/oscar_fork_statics.py)
- [src/oscar/management/commands/oscar_generate_email_content.py](src/oscar/management/commands/oscar_generate_email_content.py)
- [src/oscar/management/commands/oscar_import_catalogue.py](src/oscar/management/commands/oscar_import_catalogue.py)
- [src/oscar/management/commands/oscar_import_catalogue_images.py](src/oscar/management/commands/oscar_import_catalogue_images.py)
- [src/oscar/management/commands/oscar_populate_countries.py](src/oscar/management/commands/oscar_populate_countries.py)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)
- [tests/integration/management_commands/__init__.py](tests/integration/management_commands/__init__.py)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This document provides detailed instructions for installing Django Oscar and setting up a new e-commerce project. It covers the installation process, project configuration, essential initial setup tasks, and guidance on running your project.

## System Requirements

Before installing Django Oscar, ensure your system meets the following requirements:

### Python and Django Compatibility

Django Oscar is compatible with the following versions:

| Python Versions | Django Versions |
|-----------------|-----------------|
| 3.10            | 4.2, 5.2, 6.0   |
| 3.11            | 4.2, 5.2, 6.0   |
| 3.12            | 4.2, 5.2, 6.0   |
| 3.13            | 4.2, 5.2, 6.0   |

Sources: [tox.ini:1-14](), [.github/workflows/test.yml:15-34]()

### Required Dependencies

Oscar requires several third-party packages to function properly:

- `django` - The web framework Oscar is built on.
- `pillow` - For image processing (ensure JPEG support is installed via `libjpeg-dev`).
- `django-tables2` - For dashboard data tables.
- `sorl-thumbnail` (default) or `easy-thumbnails` - For thumbnail generation.
- `django-haystack` - For search functionality.
- `django-treebeard` - For handling categories as trees.
- `django-widget-tweaks` - For form rendering.

Sources: [docs/source/internals/getting_started.rst:26-54](), [docs/source/internals/getting_started.rst:125-131](), [sandbox/settings.py:115-117]()

## Installation Process

### Basic Installation

The simplest way to install Django Oscar is using pip. It is highly recommended to install Oscar in a virtual environment.

```bash
# Create a virtual environment
python3 -m venv oscar
source oscar/bin/activate

# Install Oscar with default thumbnail support
pip install django-oscar[sorl-thumbnail]
```

Sources: [docs/source/internals/getting_started.rst:21-36]()

### Asset Pipeline

Oscar uses `npm` to manage frontend assets. The `setup.py` includes a custom build command `BuildNPM` that triggers asset compilation during package installation.

```python
class BuildNPM(build_module.build):
    def run(self):
        subprocess.check_call(["npm", "install"])
        subprocess.check_call(["npm", "run", "build"])
        super().run()
```

Sources: [setup.py:15-23](), [Makefile:22-24]()

## Project Setup

### Creating a New Project

After installing Oscar, create a new Django project:

```bash
django-admin startproject frobshop
```

Source: [docs/source/internals/getting_started.rst:28-29]()

### Configuring Settings

Edit your project's settings file (`frobshop/settings.py`):

#### 1. Import Oscar's default settings
```python
from oscar.defaults import *
```
Source: [docs/source/internals/getting_started.rst:65]()

#### 2. Configure INSTALLED_APPS
You must include Oscar's core configuration classes and required 3rd-party apps.

```python
from oscar import config

INSTALLED_APPS = [
    # ... Django contrib apps ...
    'django.contrib.sites',
    'django.contrib.flatpages',

    'oscar.config.Shop',
    'oscar.apps.analytics.apps.AnalyticsConfig',
    'oscar.apps.checkout.apps.CheckoutConfig',
    'oscar.apps.address.apps.AddressConfig',
    'oscar.apps.shipping.apps.ShippingConfig',
    'oscar.apps.catalogue.apps.CatalogueConfig',
    'oscar.apps.catalogue.reviews.apps.CatalogueReviewsConfig',
    'oscar.apps.communication.apps.CommunicationConfig',
    'oscar.apps.partner.apps.PartnerConfig',
    'oscar.apps.basket.apps.BasketConfig',
    'oscar.apps.payment.apps.PaymentConfig',
    'oscar.apps.offer.apps.OfferConfig',
    'oscar.apps.order.apps.OrderConfig',
    'oscar.apps.customer.apps.CustomerConfig',
    'oscar.apps.search.apps.SearchConfig',
    'oscar.apps.voucher.apps.VoucherConfig',
    'oscar.apps.wishlists.apps.WishlistsConfig',
    'oscar.apps.dashboard.apps.DashboardConfig',
    # ... Dashboard sub-apps ...

    'widget_tweaks',
    'haystack',
    'treebeard',
    'sorl.thumbnail',
    'django_tables2',
]
SITE_ID = 1
```
Sources: [docs/source/internals/getting_started.rst:83-133](), [tests/settings.py:22-66]()

#### 3. Middleware and Context Processors
Oscar requires specific middleware to manage the shopping basket and flatpages.

```python
MIDDLEWARE = [
    # ...
    'oscar.apps.basket.middleware.BasketMiddleware',
    'django.contrib.flatpages.middleware.FlatpageFallbackMiddleware',
]

TEMPLATES = [
    {
        'OPTIONS': {
            'context_processors': [
                # ...
                'oscar.apps.search.context_processors.search_form',
                'oscar.apps.communication.notifications.context_processors.notifications',
                'oscar.apps.checkout.context_processors.checkout',
                'oscar.core.context_processors.metadata',
            ],
        },
    },
]
```
Sources: [sandbox/settings.py:143-146](), [sandbox/settings.py:170-171](), [docs/source/internals/getting_started.rst:149-159]()

## System Architecture: Initialization

This diagram shows how Oscar entities are wired into a Django project during the setup phase.

```mermaid
graph TD
    subgraph "Django Project Space"
        Settings["settings.py"]
        URLs["urls.py"]
    end

    subgraph "Oscar Entity Space"
        ShopConfig["oscar.config.Shop"]
        BasketMW["oscar.apps.basket.middleware.BasketMiddleware"]
        EmailBackend["oscar.apps.customer.auth_backends.EmailBackend"]
        SearchCP["oscar.apps.search.context_processors.search_form"]
    end

    Settings -- "INSTALLED_APPS" --> ShopConfig
    Settings -- "MIDDLEWARE" --> BasketMW
    Settings -- "AUTHENTICATION_BACKENDS" --> EmailBackend
    Settings -- "TEMPLATES context_processors" --> SearchCP
    URLs -- "apps.get_app_config('oscar').urls" --> ShopConfig
```

Sources: [sandbox/settings.py:143-171](), [docs/source/internals/getting_started.rst:240-263]()

## Initial Data Setup

### Management Commands
Oscar provides several commands to populate a fresh installation:

1.  **`oscar_populate_countries`**: Required for checkout shipping addresses.
    ```bash
    python manage.py oscar_populate_countries --initial-only
    ```
2.  **`oscar_import_catalogue`**: Imports products from CSV files.
3.  **`oscar_import_catalogue_images`**: Imports product images from a tarball.

Sources: [Makefile:53-55](), [src/oscar/management/commands/oscar_populate_countries.py:14-16]()

### Order Status Pipeline
You must define the `OSCAR_ORDER_STATUS_PIPELINE` in `settings.py` to manage order lifecycles.

```python
OSCAR_INITIAL_ORDER_STATUS = 'Pending'
OSCAR_ORDER_STATUS_PIPELINE = {
    'Pending': ('Being processed', 'Cancelled',),
    'Being processed': ('Processed', 'Cancelled',),
    'Cancelled': (),
}
```
Sources: [docs/source/ref/settings.rst:177-186](), [tests/settings.py:173-176]()

## Sandbox Environment

The sandbox is a reference implementation used for testing and demonstration. It can be built using the provided `Makefile`.

### Building the Sandbox
```bash
make sandbox
```
This command executes several sub-targets:
1.  `sandbox_clean`: Removes existing database and media, runs `migrate`.
2.  `sandbox_load_user`: Loads `auth.json` fixtures.
3.  `sandbox_load_data`: Imports catalogue CSVs, images, and populates countries.

Sources: [Makefile:34-62]()

### Sandbox Implementation Diagram
This diagram maps the natural language "Build Sandbox" process to the specific code entities and files involved.

```mermaid
sequenceDiagram
    participant Make as Makefile
    participant Manage as sandbox/manage.py
    participant DB as db.sqlite
    participant Fixtures as sandbox/fixtures/

    Make->>Manage: migrate
    Manage->>DB: Apply Oscar Migrations
    Make->>Fixtures: loaddata auth.json
    Make->>Manage: oscar_populate_countries
    Make->>Fixtures: oscar_import_catalogue (*.csv)
    Make->>Manage: collectstatic
```

Sources: [Makefile:38-61](), [sandbox/settings.py:18-29]()

## Configuration Summary Table

| Setting | Purpose | File Source |
| :--- | :--- | :--- |
| `OSCAR_SHOP_NAME` | Display name of the store | [docs/source/ref/settings.rst:11-17]() |
| `OSCAR_INITIAL_ORDER_STATUS` | Default status for new orders | [docs/source/ref/settings.rst:155-159]() |
| `OSCAR_DASHBOARD_NAVIGATION` | Structure of the dashboard menu | [docs/source/ref/settings.rst:132-139]() |
| `OSCAR_THUMBNAILER` | Class used for image resizing | [docs/source/releases/v2.0.rst:59-62]() |
| `OSCAR_ALLOW_ANON_CHECKOUT` | Toggle for guest checkout | [docs/source/ref/settings.rst:216-223]() |

Sources: [docs/source/ref/settings.rst:1-230](), [docs/source/releases/v2.0.rst:59-62]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/requirements.txt](docs/requirements.txt)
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
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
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
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [src/oscar/apps/communication/utils.py](src/oscar/apps/communication/utils.py)
- [src/oscar/apps/customer/utils.py](src/oscar/apps/customer/utils.py)
- [src/oscar/core/application.py](src/oscar/core/application.py)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)
- [tests/functional/customer/test_emails.py](tests/functional/customer/test_emails.py)
- [tests/functional/order/test_emails.py](tests/functional/order/test_emails.py)
- [tests/integration/customer/test_utils.py](tests/integration/customer/test_utils.py)
- [tests/settings.py](tests/settings.py)
- [tests/unit/core/test_application.py](tests/unit/core/test_application.py)
- [tox.ini](tox.ini)

</details>



This document explains the overall structure of a Django Oscar project and how its components are organized and interact with each other. It provides a technical overview of the directory layout, the app registry, URL routing via `OscarConfig`, the frontend asset pipeline, and the sandbox reference implementation.

## Directory Organization

The Django Oscar repository is organized into several key directories that separate the framework code, documentation, testing suite, and a reference implementation (sandbox).

```mermaid
graph TD
    subgraph "django-oscar/ (Repository Root)"
        root["/"] --> src["src/oscar/ (Core Framework)"]
        root --> sandbox["sandbox/ (Reference Project)"]
        root --> docs["docs/ (Documentation)"]
        root --> tests["tests/ (Test Suite)"]
        root --> assets["Frontend Pipeline"]
    end

    subgraph "src/oscar/ (Source Layout)"
        src --> apps["apps/ (Domain Logic)"]
        src --> core["core/ (Shared Utilities)"]
        src --> static["static/ (Compiled Assets)"]
        src --> static_src["static_src/ (Source Assets)"]
        src --> templates["templates/ (Default HTML)"]
    end

    subgraph "Asset Pipeline Entities"
        assets --> gulpfile["gulpfile.js"]
        assets --> packagejson["package.json"]
        assets --> node_modules["node_modules/"]
    end
```
Sources: [setup.py:22-27](), [package.json:1-39](), [Makefile:104-128]()

### Key Framework Components

- **`src/oscar/apps/`**: Contains the modular domain apps (e.g., `catalogue`, `basket`, `order`). Each app represents a specific e-commerce domain [src/oscar/__init__.py:34-62]().
- **`src/oscar/core/`**: Contains the foundational classes, including the dynamic class loader and base `OscarConfig` classes [src/oscar/core/application.py:1-20]().
- **`src/oscar/static/`**: Holds the final, compiled CSS and JS files used by the application. These are generated from `static_src` [package.json:33]().
- **`src/oscar/static_src/`**: Contains the source SCSS and JavaScript files. This is the entry point for the Gulp/NPM build pipeline [package.json:35]().

## App Configuration and Registry

Oscar utilizes Django's `AppConfig` system to manage its modular architecture. Each Oscar app is defined by a configuration class that inherits from `oscar.core.application.OscarConfig`.

### The Shop Configuration
The primary entry point for an Oscar project is the `Shop` config, typically registered as `oscar.config.Shop`. This class acts as the root of the Oscar application tree.

```python
# In settings.py
INSTALLED_APPS = [
    # ...
    'oscar.config.Shop',
    'oscar.apps.catalogue.apps.CatalogueConfig',
    'oscar.apps.basket.apps.BasketConfig',
    # ...
]
```
Sources: [src/oscar/__init__.py:33-68](), [sandbox/settings.py:94-131]()

### Application Inter-dependencies
Oscar's apps are highly decoupled but are aware of each other through the Django app registry. The `INSTALLED_APPS` list determines which versions of these apps (original or forked) are loaded into the system.

## URL Routing via OscarConfig

Unlike standard Django apps that use a `urls.py` file, Oscar apps manage their own routing via their `AppConfig` classes. This allows for easier customization and overriding of URL patterns.

### URL Aggregation Flow
The root `urls.py` of a project includes the URLs from the `Shop` configuration, which in turn aggregates URLs from all sub-apps.

```mermaid
graph LR
    subgraph "URL Resolution Space"
        root_url["Project urls.py"] -- "include()" --> shop_config["oscar.config.Shop"]
        shop_config -- "get_urls()" --> sub_apps["Sub-App Configs"]
        
        sub_apps --> catalogue["CatalogueConfig.get_urls()"]
        sub_apps --> checkout["CheckoutConfig.get_urls()"]
        sub_apps --> dashboard["DashboardConfig.get_urls()"]
    end

    subgraph "Code Entity Space"
        root_url_code["sandbox/urls.py"]
        shop_config_code["src/oscar/config.py"]
        app_base_code["src/oscar/core/application.py"]
    end
    
    root_url_code -.-> root_url
    shop_config_code -.-> shop_config
    app_base_code -.-> sub_apps
```
Sources: [sandbox/urls.py:32-34](), [src/oscar/core/application.py:12-25]()

## Frontend Asset Build Pipeline

Oscar uses a modern frontend toolchain based on **NPM** and **Gulp** to manage styles and scripts.

### Build Tools and Dependencies
The framework depends on several libraries for its UI, including Bootstrap 4, jQuery, and FontAwesome. These are managed via `package.json`.

| Tool | Purpose | Source |
| :--- | :--- | :--- |
| `gulp` | Task runner for compiling assets | [package.json:13]() |
| `sass` | Compiles SCSS from `static_src` to CSS in `static` | [package.json:25]() |
| `eslint` | Lints JavaScript source files | [package.json:35]() |
| `npm run build` | Executes `gulp copy` and `gulp scss` | [package.json:33]() |

### Development Workflow
The `Makefile` provides shortcuts for managing these assets. Running `make assets` triggers the full build pipeline, ensuring that the CSS/JS in `src/oscar/static/` is up to date with the source files.
Sources: [Makefile:22-24](), [setup.py:15-19]()

## Sandbox Reference Implementation

The `sandbox/` directory contains a complete Django project configured to use Oscar. It serves as the primary manual testing ground and a reference for how to structure a project using the framework.

### Sandbox Features
- **Settings**: Imports defaults from `oscar.defaults` and configures the `DATABASES`, `TEMPLATES`, and `MIDDLEWARE` required for Oscar [sandbox/settings.py:19-29, 122-171]().
- **Fixtures**: Contains sample data for products, categories, and ranges to quickly populate a store [Makefile:47-61]().
- **Management**: The `Makefile` includes a `build_sandbox` target which automates database migrations, loading fixtures, and collecting static files [Makefile:34-36]().

```mermaid
graph TD
    subgraph "Sandbox Setup Sequence"
        clean["sandbox_clean (Delete DB/Media)"] --> migrate["manage.py migrate"]
        migrate --> load_auth["loaddata auth.json"]
        load_auth --> import_cat["oscar_import_catalogue"]
        import_cat --> collect["manage.py collectstatic"]
    end
```
Sources: [Makefile:38-61]()

## Integration Summary

| Component | Code Implementation | Role |
| :--- | :--- | :--- |
| **App Registry** | `oscar.apps.*.apps.Config` | Defines domain boundaries and metadata. |
| **URL Dispatcher** | `OscarConfig.get_urls()` | Provides modular, overridable routing. |
| **Asset Pipeline** | `gulpfile.js` / `package.json` | Processes SCSS and JS for the storefront and dashboard. |
| **Reference Project** | `sandbox/` | Demonstrates framework integration and configuration. |

Sources: [src/oscar/__init__.py:24-68](), [package.json:1-39](), [sandbox/settings.py:1-171]()

---

# Page: Core Architecture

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

# Page: Domain-Driven Design

# Domain-Driven Design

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
- [docs/source/ref/glossary.rst](docs/source/ref/glossary.rst)
- [docs/source/ref/platform_database_support.rst](docs/source/ref/platform_database_support.rst)
- [docs/source/ref/signals.rst](docs/source/ref/signals.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v0.7.rst](docs/source/releases/v0.7.rst)
- [docs/source/topics/modelling_your_catalogue.rst](docs/source/topics/modelling_your_catalogue.rst)
- [requirements_migrations.txt](requirements_migrations.txt)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)
- [tests/unit/fixtures/productattributes.json](tests/unit/fixtures/productattributes.json)

</details>



This document explains how Django Oscar implements domain-driven design (DDD) principles and why this approach is crucial for e-commerce applications. Oscar is designed to handle non-trivial business logic by allowing core business objects to be customized to suit the specific domain at hand [README.rst:9-13]().

## What is Domain-Driven Design?

Domain-Driven Design is a software development approach that focuses on matching the software model to the business domain. In e-commerce, domains are complex with business rules that vary significantly between different types of shops. A bookstore has different requirements than a digital product marketplace or a B2B site rich in domain-specific logic [README.rst:9-13]().

Oscar embraces this complexity by providing a framework that can be tailored to accurately represent any e-commerce domain, allowing developers to "tame a spaghetti domain without writing spaghetti code" [docs/source/index.rst:12-15]().

Sources: [README.rst:9-13](), [docs/source/index.rst:12-22]()

## How Oscar Implements Domain-Driven Design

Oscar uses several key architectural patterns to implement DDD:

### Abstract Model Pattern (Three-Tier Structure)

Oscar's models are structured in three tiers to allow for deep customization while maintaining a clean upgrade path. In each app's `abstract_models.py`, Oscar defines abstract base classes that encapsulate essential e-commerce behaviors [docs/source/internals/design-decisions.rst:8-29]().

| Tier | Component | Purpose |
| :--- | :--- | :--- |
| **1. Abstract** | `AbstractProduct` | Defines core fields and logic in `oscar.apps.catalogue.abstract_models`. |
| **2. Concrete** | `Product` | A minimal concrete implementation in `oscar.apps.catalogue.models`. |
| **3. Domain** | `YourProject.Product` | Your project's implementation that inherits from Tier 1. |

**Domain-to-Code Mapping: Model Inheritance**

```mermaid
graph TD
    subgraph "Natural Language Space (Business Domain)"
        B1["'A Product has a SKU and Price'"]
        B2["'Our Products also need a Rental Period'"]
    end

    subgraph "Code Entity Space (oscar/apps/catalogue/)"
        direction LR
        AM["AbstractProduct [abstract_models.py]"]
        CM["Product [models.py]"]
        
        AM -->|defines core fields| CM
    end

    subgraph "Code Entity Space (your_project/apps/catalogue/)"
        PM["Product [models.py]"]
        PM -->|inherits from| AM
        PM -.->|adds| RF["rental_period = models.IntegerField()"]
    end

    B1 -.-> AM
    B2 -.-> PM
```
Sources: [docs/source/internals/design-decisions.rst:8-29](), [docs/source/howto/how_to_handle_statics.rst:64-70]()

### Apps as Business Domains

Oscar organizes functionality into modular apps that represent distinct bounded contexts within the e-commerce domain. Each app is encapsulated via an `OscarConfig` (or a subclass like `CatalogueConfig`) which handles URL routing and permission mapping [docs/source/internals/getting_started.rst:94-124]().

**Domain-to-Code Mapping: App Registry**

```mermaid
graph BT
    subgraph "Business Domains"
        D1["Catalogue Management"]
        D2["Order Fulfillment"]
        D3["Customer Relations"]
        D4["Stock & Pricing"]
    end

    subgraph "Oscar App Registry (INSTALLED_APPS)"
        A1["oscar.apps.catalogue.apps.CatalogueConfig"]
        A2["oscar.apps.order.apps.OrderConfig"]
        A3["oscar.apps.customer.apps.CustomerConfig"]
        A4["oscar.apps.partner.apps.PartnerConfig"]
    end

    A1 --- D1
    A2 --- D2
    A3 --- D3
    A4 --- D4
```
Sources: [docs/source/internals/getting_started.rst:94-124](), [docs/source/index.rst:31-46]()

## Core Domain Entities

### Catalogue Domain
The catalogue system uses a flexible structure to handle diverse product types. It employs an EAV (Entity-Attribute-Value) pattern via `ProductAttribute` and `ProductAttributeValue` to store domain-specific data without schema changes [docs/source/topics/modelling_your_catalogue.rst:30-40]().

*   **Product Classes**: Define the "type" of product (e.g., Book, T-shirt) and govern whether stock is tracked or shipping is required [docs/source/topics/modelling_your_catalogue.rst:11-28]().
*   **Variants**: Uses a parent-child relationship where child products inherit the product class but can have unique stock records and pricing [docs/source/topics/modelling_your_catalogue.rst:117-126]().

### Partner and Fulfillment Domain
The `Partner` and `StockRecord` models decouple the product from its physical availability and pricing. This allows multiple partners to provide the same product [docs/source/index.rst:34]().
*   **Strategy Class**: Oscar uses a `Strategy` object to determine the price and availability for a user at runtime [docs/source/index.rst:73-75]().

### Order Processing Domain
Orders are modeled to support complex lifecycles, including split payments and multi-batch shipping. The `Order` and `Line` models are supplemented by `ShippingEvent` and `PaymentEvent` to track the history of an order [docs/source/index.rst:45-47]().

## Benefits of Oscar's DDD Approach

1.  **Flexibility**: Handles everything from downloadable products to complex B2B hierarchies [docs/source/index.rst:26-28, 66-68]().
2.  **Maintainability**: Domain logic is contained within forked apps, keeping the core framework clean [README.rst:9-13]().
3.  **Extensibility**: The dynamic class loading system (explained in [Customization Mechanisms](2.2)) allows developers to replace any core component [docs/source/internals/design-decisions.rst:31-38]().

Sources: [README.rst:4-13](), [docs/source/index.rst:12-22](), [docs/source/internals/design-decisions.rst:8-46](), [docs/source/topics/modelling_your_catalogue.rst:1-138]()

---

# Page: Customization Mechanisms

# Customization Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/source/howto/how_to_change_a_url.rst](docs/source/howto/how_to_change_a_url.rst)
- [docs/source/howto/how_to_customise_a_view.rst](docs/source/howto/how_to_customise_a_view.rst)
- [docs/source/howto/how_to_customise_models.rst](docs/source/howto/how_to_customise_models.rst)
- [docs/source/howto/how_to_customise_templates.rst](docs/source/howto/how_to_customise_templates.rst)
- [docs/source/howto/how_to_disable_an_app_or_feature.rst](docs/source/howto/how_to_disable_an_app_or_feature.rst)
- [docs/source/howto/use_a_custom_user_model.rst](docs/source/howto/use_a_custom_user_model.rst)
- [docs/source/internals/contributing/coding-style.rst](docs/source/internals/contributing/coding-style.rst)
- [docs/source/internals/contributing/running-tests.rst](docs/source/internals/contributing/running-tests.rst)
- [docs/source/internals/contributing/writing-documentation.rst](docs/source/internals/contributing/writing-documentation.rst)
- [docs/source/releases/v0.5.rst](docs/source/releases/v0.5.rst)
- [docs/source/releases/v1.1.rst](docs/source/releases/v1.1.rst)
- [docs/source/topics/class_loading_explained.rst](docs/source/topics/class_loading_explained.rst)
- [docs/source/topics/customisation.rst](docs/source/topics/customisation.rst)
- [docs/source/topics/deploying.rst](docs/source/topics/deploying.rst)
- [docs/source/topics/fork_app.rst](docs/source/topics/fork_app.rst)
- [docs/source/topics/upgrading.rst](docs/source/topics/upgrading.rst)
- [src/oscar/apps/dashboard/menu.py](src/oscar/apps/dashboard/menu.py)
- [src/oscar/core/customisation.py](src/oscar/core/customisation.py)
- [src/oscar/core/decorators.py](src/oscar/core/decorators.py)
- [src/oscar/core/loading.py](src/oscar/core/loading.py)
- [src/oscar/utils/deprecation.py](src/oscar/utils/deprecation.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/integration/core/test_autoslugfield.py](tests/integration/core/test_autoslugfield.py)
- [tests/integration/core/test_customisation.py](tests/integration/core/test_customisation.py)
- [tests/integration/core/test_loading.py](tests/integration/core/test_loading.py)
- [tests/integration/management_commands/test_oscar_fork_statics.py](tests/integration/management_commands/test_oscar_fork_statics.py)
- [tests/integration/test_settings.py](tests/integration/test_settings.py)

</details>



Django Oscar is designed from the ground up to be customizable. This document explains how to modify and extend Oscar's functionality to meet your specific requirements without altering the core codebase.

## Core Customization Principles

Oscar offers five primary customization mechanisms that work together to provide a comprehensive approach to e-commerce framework extensibility.

```mermaid
graph TD
    subgraph "Oscar Customization Mechanisms"
        Abstract["Abstract Models"] --> Dynamic["Dynamic Class Loading"]
        Dynamic --> Templates["Template Overriding"]
        Templates --> AppConfig["App Configuration"]
        AppConfig --> Static["Static Files"]
    end
```

Sources: [docs/source/topics/customisation.rst:5-34]()

## Abstract Models

Oscar's core models are all abstract, allowing you to extend them with your own fields and methods. This is implemented via a three-tier model structure: the `AbstractModel` in Oscar, the concrete `Model` in Oscar, and your local `Model` override.

```mermaid
graph TD
    subgraph "Abstract Model Customization"
        AbstractModels["AbstractProduct<br>(oscar.apps.catalogue.abstract_models)"] --> ConcreteModels["Product<br>(oscar.apps.catalogue.models)"]
        AbstractModels --> CustomModels["Product<br>(your_app.catalogue.models)"]
        CustomModels --> InheritFields["Inherit all fields from<br>AbstractProduct"]
        CustomModels --> AddFields["Add custom fields<br>and methods"]
        CustomModels --> OverrideMethods["Override methods"]
    end
```

To customize a model, you must declare your custom version before importing Oscar's models. Django will only use the first version of a model it encounters within an app label [docs/source/topics/fork_app.rst:39-51]().

Example for customizing the `Product` model:

```python
# myproject/catalogue/models.py
from oscar.apps.catalogue.abstract_models import AbstractProduct

class Product(AbstractProduct):
    custom_field = models.CharField(max_length=100)

from oscar.apps.catalogue.models import *  # noqa
```

Sources: [docs/source/topics/fork_app.rst:39-55](), [docs/source/topics/customisation.rst:24-24]()

## Dynamic Class Loading

Instead of hard-coded imports, Oscar uses a dynamic class loading system defined in `oscar.core.loading`. This allows you to replace almost any class (views, forms, utils) by providing a local implementation with the same name.

```mermaid
sequenceDiagram
    participant OscarCode as "Oscar Code"
    participant Loader as "get_class / get_classes<br>(oscar.core.loading.py)"
    participant YourApp as "Local App Module<br>(e.g. yourproject.order.utils)"
    participant OscarApp as "Oscar App Module<br>(e.g. oscar.apps.order.utils)"
    
    OscarCode->>Loader: get_class("order.utils", "OrderNumberGenerator")
    Loader->>YourApp: Look for class in local module
    alt Class found in local module
        YourApp-->>Loader: Return local OrderNumberGenerator
        Loader-->>OscarCode: Use local implementation
    else Class not found in local module
        Loader->>OscarApp: Look for class in Oscar core
        OscarApp-->>Loader: Return core OrderNumberGenerator
        Loader-->>OscarCode: Use core implementation
    end
```

### Key Functions
- `get_class(module_label, classname)`: Imports a single class [src/oscar/core/loading.py:25-40]().
- `get_classes(module_label, classnames)`: Imports a list of classes from a module [src/oscar/core/loading.py:48-51]().
- `default_class_loader`: The logic that searches `INSTALLED_APPS` for overrides before falling back to Oscar core [src/oscar/core/loading.py:53-132]().

Example of overriding a utility:
```python
# yourproject/order/utils.py
from oscar.apps.order.utils import OrderNumberGenerator as CoreOrderNumberGenerator

class OrderNumberGenerator(CoreOrderNumberGenerator):
    def order_number(self, basket=None):
        num = super().order_number(basket)
        return "SHOP-%s" % num
```

Sources: [src/oscar/core/loading.py:25-132](), [docs/source/topics/customisation.rst:116-138]()

## Template Overriding

Oscar templates can be overridden using standard Django template resolution. If you place a template in your project's `templates` directory with the same path as an Oscar template, it will be used instead.

### Method 1: Forking
Copy the entire template file to your local `templates/oscar/` directory [docs/source/howto/how_to_customise_templates.rst:13-52]().

### Method 2: Template Inheritance
Extend the Oscar template and only override specific blocks:
```django
{% extends 'oscar/catalogue/detail.html' %}
{% block product_description %}
    <p>Custom description layout</p>
{% endblock %}
```
Sources: [docs/source/howto/how_to_customise_templates.rst:53-74]()

### Dynamic Partials
Oscar supports UPC and Class-specific template overrides for products [docs/source/howto/how_to_customise_templates.rst:75-86]():
- `catalogue/detail-for-upc-%s.html`
- `catalogue/detail-for-class-%s.html`

## App forking with `oscar_fork_app`

To facilitate customization, Oscar provides the `oscar_fork_app` management command. This command automates the creation of a local app structure that mirrors an Oscar core app.

```bash
$ ./manage.py oscar_fork_app order yourappsfolder
```

This command performs the following actions:
1. Creates the directory structure and `__init__.py` [src/oscar/core/customisation.py:92-98]().
2. Generates an `apps.py` that inherits from Oscar's `OscarConfig` [src/oscar/core/customisation.py:110-114]().
3. Creates a `models.py` that imports all from the core app [src/oscar/core/customisation.py:118-123]().
4. Copies existing migrations to the local app [src/oscar/core/customisation.py:125-132]().
5. Generates an `admin.py` that imports the core admin [src/oscar/core/customisation.py:103-108]().

**Important:** When forking a dashboard app (e.g., `catalogue.reviews`), you must also fork the parent app (`catalogue`) and the main `dashboard` app, maintaining the directory hierarchy [docs/source/topics/fork_app.rst:16-25]().

Sources: [src/oscar/core/customisation.py:56-146](), [docs/source/topics/customisation.rst:37-62]()

## Static Files Customization

Oscar uses a specific structure for its static assets. You can manage these using `oscar_fork_statics`.

### `oscar_fork_statics`
This command copies Oscar's default static files (CSS, JS, images) into your project's static directory so you can modify them without losing the link to the originals.

Sources: [tests/integration/management_commands/test_oscar_fork_statics.py:1-10]()

## Customization Workflow Summary

The typical workflow for customizing Oscar involves:

```mermaid
graph LR
    subgraph "Natural Language Requirement"
        Req["'I need a custom<br/>order number format'"]
    end
    
    subgraph "Code Entity Space"
        Cmd["oscar_fork_app order"] --> Config["OrderConfig<br>(apps.py)"]
        Config --> Utils["OrderNumberGenerator<br>(utils.py)"]
        Utils --> Loader["get_class('order.utils', ...)<br>(loading.py)"]
    end
    
    Req -.->|Requires fork| Cmd
```

1. **Fork the App**: Use `oscar_fork_app` to create a local version of the relevant domain (e.g., `order`, `catalogue`).
2. **Update `INSTALLED_APPS`**: Replace the Oscar app config path with your local one (e.g., replace `oscar.apps.order.apps.OrderConfig` with `yourproject.order.apps.OrderConfig`) [docs/source/topics/customisation.rst:64-96]().
3. **Override Classes**: Create modules/classes in your local app that match the Oscar file structure. Oscar's `get_class` will prioritize your local version [src/oscar/core/loading.py:131-132]().
4. **Override Models**: Define custom models in your local `models.py` before the `from oscar.apps.X.models import *` line [docs/source/topics/fork_app.rst:49-51]().

Sources: [docs/source/topics/customisation.rst:113-138](), [docs/source/topics/fork_app.rst:71-88]()

---

# Page: Configuration Settings

# Configuration Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/index.rst](docs/source/releases/index.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
- [docs/source/releases/v2.1.rst](docs/source/releases/v2.1.rst)
- [docs/source/releases/v3.1.rst](docs/source/releases/v3.1.rst)
- [docs/source/releases/v3.2.2.rst](docs/source/releases/v3.2.2.rst)
- [docs/source/releases/v3.2.3.rst](docs/source/releases/v3.2.3.rst)
- [docs/source/releases/v3.2.4.rst](docs/source/releases/v3.2.4.rst)
- [docs/source/releases/v3.2.rst](docs/source/releases/v3.2.rst)
- [docs/source/releases/v4.0.rst](docs/source/releases/v4.0.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This page documents the key settings that control Django Oscar's behavior. Oscar provides a comprehensive set of configuration options that allow you to customize various aspects of your e-commerce site without modifying Oscar's core code.

## Settings Overview

Django Oscar uses a combination of default settings (defined in the framework) and project-specific settings to control its behavior. Oscar's default settings are defined in `src/oscar/defaults.py`. You can override these settings in your project's `settings.py` file.

### Settings Loading Flow
```mermaid
flowchart TD
    subgraph "Oscar Settings Flow"
        A["Oscar Default Settings<br/>src/oscar/defaults.py"] --> B["Project settings.py"]
        B --> C["Runtime Configuration"]
    end
```
Sources: [src/oscar/defaults.py:1-263](), [sandbox/settings.py:373-374]()

## Core Configuration Categories

Oscar settings are categorized to manage specific domain behaviors within the e-commerce engine.

```mermaid
flowchart TD
    subgraph "Oscar Configuration Categories"
        A["Oscar Settings"]
        A --> B["Display & Shop Branding"]
        A --> C["Order Pipeline & Status"]
        A --> D["Checkout & Security"] 
        A --> E["Basket & Persistence"]
        A --> F["Offer Calculation"]
        A --> G["Customer & Reviews"]
        A --> H["Search & Faceting"]
        A --> I["Dashboard Navigation"]
    end
```
Sources: [docs/source/ref/settings.rst:8-526](), [src/oscar/defaults.py:1-257]()

## Display Settings

These settings control the storefront branding and customer history tracking.

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_SHOP_NAME` | `'Oscar'` | The name of your e-commerce shop site, shown in main logos [docs/source/ref/settings.rst:11-17](). |
| `OSCAR_SHOP_TAGLINE` | `''` | Tagline displayed next to the shop name and in browser titles [docs/source/ref/settings.rst:19-24](). |
| `OSCAR_HOMEPAGE` | `reverse_lazy('catalogue:index')` | URL of home page used for navigation and logout redirects [docs/source/ref/settings.rst:26-33](). |
| `OSCAR_RECENTLY_VIEWED_PRODUCTS` | `20` | Max number of recently viewed products to store in the history cookie [src/oscar/defaults.py:18](). |
| `OSCAR_RECENTLY_VIEWED_COOKIE_LIFETIME` | `604800` | Cookie TTL in seconds (1 week) [src/oscar/defaults.py:19](). |
| `OSCAR_RECENTLY_VIEWED_COOKIE_NAME` | `'oscar_history'` | The name of the cookie for history tracking [src/oscar/defaults.py:20](). |

Sources: [docs/source/ref/settings.rst:11-65](), [src/oscar/defaults.py:4-22]()

## Order Pipeline Settings

Order processing is governed by a state machine defined via the pipeline settings.

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_INITIAL_ORDER_STATUS` | `None` | The starting status for new `Order` objects [docs/source/ref/settings.rst:155-159](). |
| `OSCAR_INITIAL_LINE_STATUS` | `None` | The starting status for new `Line` objects [docs/source/ref/settings.rst:161-165](). |
| `OSCAR_ORDER_STATUS_PIPELINE` | `{}` | Dict defining allowed `Order` status transitions [docs/source/ref/settings.rst:167-175](). |
| `OSCAR_LINE_STATUS_PIPELINE` | `{}` | Dict defining allowed `Line` status transitions [docs/source/ref/settings.rst:206-212](). |
| `OSCAR_ORDER_STATUS_CASCADE` | `{}` | Mapping for automatic status updates from Order to Line [docs/source/ref/settings.rst:187-204](). |

### Order Status Flow Example
```mermaid
stateDiagram-v2
    direction LR
    [*] --> Pending: OSCAR_INITIAL_ORDER_STATUS
    Pending --> BeingProcessed: Transition defined in PIPELINE
    Pending --> Cancelled
    BeingProcessed --> Processed
    BeingProcessed --> Cancelled
    Processed --> [*]
```
Sources: [docs/source/ref/settings.rst:152-212](), [sandbox/settings.py:390-407]()

## Checkout and Basket Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_ALLOW_ANON_CHECKOUT` | `False` | If False, users must authenticate before checkout [docs/source/ref/settings.rst:216-224](). |
| `OSCAR_ALLOW_GUEST_CHECKOUT_WITH_ACCOUNT` | `False` | If True, users with accounts can check out as guests [docs/source/ref/settings.rst:226-231](). |
| `OSCAR_BASKET_COOKIE_LIFETIME` | `604800` | TTL for the basket cookie [src/oscar/defaults.py:12](). |
| `OSCAR_MAX_BASKET_QUANTITY_THRESHOLD` | `None` | Max quantity of a single product allowed in basket [src/oscar/defaults.py:15](). |

Sources: [docs/source/ref/settings.rst:216-231](), [src/oscar/defaults.py:11-15]()

## Search Configuration

The `OSCAR_SEARCH_FACETS` setting defines the structure of faceted search using Haystack.

```python
# Example structure from src/oscar/defaults.py
OSCAR_SEARCH_FACETS = {
    'fields': {
        'product_class': {'name': _('Type'), 'field': 'product_class'},
        'rating': {'name': _('Rating'), 'field': 'rating'},
    },
    'queries': {
        'price_range': {
            'name': _('Price range'),
            'field': 'price',
            'queries': [
                (_('0 to 20'), '[0 TO 20]'),
                (_('60+'), '[60 TO *]'),
            ]
        },
    },
}
```
Sources: [src/oscar/defaults.py:227-257](), [docs/source/ref/settings.rst:92-121]()

## Dashboard Navigation

The `OSCAR_DASHBOARD_NAVIGATION` setting is a list of dictionaries defining the sidebar and menu structure for the administrative dashboard.

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_DASHBOARD_NAVIGATION` | (Complex List) | Defines labels, icons, and URLs for dashboard nodes [src/oscar/defaults.py:101-224](). |
| `OSCAR_DASHBOARD_DEFAULT_ACCESS_FUNCTION` | `'oscar.apps.dashboard.nav.default_access_fn'` | Global function to check if a user can see a nav node [docs/source/ref/settings.rst:140-151](). |

### Navigation Entity Association
```mermaid
graph LR
    subgraph "Code Entities"
        NavFn["oscar.apps.dashboard.nav.default_access_fn"]
        DashConfig["oscar.apps.dashboard.apps.DashboardConfig"]
    end
    subgraph "Configuration Space"
        Setting["OSCAR_DASHBOARD_NAVIGATION"]
        Access["OSCAR_DASHBOARD_DEFAULT_ACCESS_FUNCTION"]
    end
    Setting --> DashConfig
    Access --> NavFn
```
Sources: [docs/source/ref/settings.rst:132-151](), [src/oscar/defaults.py:101-224]()

## Dynamic Class Loading

Oscar uses a dynamic loading system to allow for app forking and customization.

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_DYNAMIC_CLASS_LOADER` | `'oscar.core.loading.default_class_loader'` | The backend used by `get_class` and `get_model` to resolve paths [src/oscar/defaults.py:8-9](). |

Sources: [src/oscar/defaults.py:8-9](), [docs/source/ref/settings.rst:514-523]()

## Currency and Pricing

| Setting | Default | Description |
|---------|---------|-------------|
| `OSCAR_DEFAULT_CURRENCY` | `'GBP'` | Default currency code [src/oscar/defaults.py:23](). |
| `OSCAR_OFFERS_INCL_TAX` | `False` | If True, discounts are calculated on tax-inclusive prices [docs/source/releases/v2.0.rst:44-47](). |
| `OSCAR_CURRENCY_FORMAT` | `None` | Dict for per-currency formatting overrides [src/oscar/defaults.py:24](). |

Sources: [src/oscar/defaults.py:23-24](), [docs/source/releases/v2.0.rst:44-47]()

## Technical Implementation in Sandbox

The reference implementation in the `sandbox` project demonstrates how to merge Oscar defaults with custom project settings.

```python
# sandbox/settings.py
from oscar.defaults import *

# Overriding a default
OSCAR_SHOP_NAME = 'Oscar Sandbox'
OSCAR_SHOP_TAGLINE = 'Domain-driven e-commerce for Django'
```
Sources: [sandbox/settings.py:373-380](), [tests/settings.py:1-4]()

---

# Page: Product Catalogue

# Product Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/ref/glossary.rst](docs/source/ref/glossary.rst)
- [docs/source/ref/signals.rst](docs/source/ref/signals.rst)
- [docs/source/releases/v0.7.rst](docs/source/releases/v0.7.rst)
- [docs/source/topics/modelling_your_catalogue.rst](docs/source/topics/modelling_your_catalogue.rst)
- [src/oscar/apps/catalogue/abstract_models.py](src/oscar/apps/catalogue/abstract_models.py)
- [src/oscar/apps/catalogue/managers.py](src/oscar/apps/catalogue/managers.py)
- [src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py](src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py)
- [src/oscar/apps/catalogue/product_attributes.py](src/oscar/apps/catalogue/product_attributes.py)
- [src/oscar/templates/oscar/catalogue/detail.html](src/oscar/templates/oscar/catalogue/detail.html)
- [tests/integration/catalogue/test_attributes.py](tests/integration/catalogue/test_attributes.py)
- [tests/integration/catalogue/test_product.py](tests/integration/catalogue/test_product.py)
- [tests/unit/catalogue/test_managers.py](tests/unit/catalogue/test_managers.py)
- [tests/unit/catalogue/test_product_attributes.py](tests/unit/catalogue/test_product_attributes.py)
- [tests/unit/fixtures/productattributes.json](tests/unit/fixtures/productattributes.json)

</details>



The Product Catalogue system is the core component of Django Oscar that manages all product data, including product information, categorization, and attributes. It provides a flexible foundation for modeling various types of products in an e-commerce store. The catalogue system is designed to handle complex product structures, rich attributes, and efficient categorization.

For information about how products are priced and made available for purchase, see the Partner and Strategy system ([Partners and Fulfillment](#7)).

## Core Models

The catalogue system revolves around several key models that work together to represent products and their organization.

```mermaid
graph TD
    subgraph "Core Catalogue Models"
        ProductClass["AbstractProductClass
        - name, slug
        - requires_shipping
        - track_stock"]

        Product["AbstractProduct
        - title, description
        - structure
        - product_class
        - parent
        - categories
        - attributes"]

        Category["AbstractCategory
        - name, description
        - image
        - slug, is_public
        - ancestors_are_public"]

        ProductCategory["ProductCategory
        - product
        - category"]

        ProductAttribute["AbstractProductAttribute
        - name, code
        - product_class
        - type
        - required"]

        ProductAttributeValue["AbstractProductAttributeValue
        - product
        - attribute
        - value_*"]

        ProductRecommendation["AbstractProductRecommendation
        - primary
        - recommendation
        - ranking"]

        AttributeOption["AbstractAttributeOption
        - group
        - option"]

        AttributeOptionGroup["AbstractAttributeOptionGroup
        - name"]

        ProductClass --"has many"-->ProductAttribute
        ProductClass --"has many products"-->Product
        Product --"has many"-->ProductAttributeValue
        ProductAttributeValue --"belongs to"-->ProductAttribute
        ProductAttributeValue --"belongs to"-->Product
        Product --"has many"-->ProductCategory
        ProductCategory --"belongs to"-->Category
        Product --"has many"-->ProductRecommendation
        ProductAttribute --"may use"-->AttributeOptionGroup
        AttributeOptionGroup --"has many"-->AttributeOption
    end
```

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-126]()
- [src/oscar/apps/catalogue/abstract_models.py:127-332]()
- [src/oscar/apps/catalogue/abstract_models.py:334-355]()
- [src/oscar/apps/catalogue/abstract_models.py:358-921]()
- [src/oscar/apps/catalogue/abstract_models.py:922-954]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()

### ProductClass

The `AbstractProductClass` defines a type of product (e.g., Books, DVDs, Clothing) and determines which attributes can be associated with products of this class [src/oscar/apps/catalogue/abstract_models.py:82-91]().

```
Key fields:
- name: Name of the product class
- slug: URL-friendly name [src/oscar/apps/catalogue/abstract_models.py:94-94]()
- requires_shipping: Whether products require shipping [src/oscar/apps/catalogue/abstract_models.py:98-98]()
- track_stock: Whether stock levels should be tracked [src/oscar/apps/catalogue/abstract_models.py:102-102]()
- options: Product options (e.g., size, color) [src/oscar/apps/catalogue/abstract_models.py:108-110]()
```

At least one product class must be created when setting up a new Oscar deployment [src/oscar/apps/catalogue/abstract_models.py:87-88](). For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-124]()

### Product

The `AbstractProduct` model is the core of the catalogue, representing individual products that can be purchased [src/oscar/apps/catalogue/abstract_models.py:358-360]().

```
Key fields:
- structure: Whether standalone, parent, or child [src/oscar/apps/catalogue/abstract_models.py:408-413]()
- title: Product name [src/oscar/apps/catalogue/abstract_models.py:417-417]()
- upc: Universal Product Code [src/oscar/apps/catalogue/abstract_models.py:415-415]()
- product_class: Type of product [src/oscar/apps/catalogue/abstract_models.py:422-424]()
- parent: Parent product (for child products) [src/oscar/apps/catalogue/abstract_models.py:426-429]()
```

Products have a flexible structure that allows for complex relationships, such as parent-child variations. For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:358-921]()

### Category

The `AbstractCategory` model provides a hierarchical organization for products using `django-treebeard` [src/oscar/apps/catalogue/abstract_models.py:127-133]().

```
Key fields:
- name: Category name [src/oscar/apps/catalogue/abstract_models.py:140-140]()
- slug: URL-friendly name [src/oscar/apps/catalogue/abstract_models.py:157-157]()
- is_public: Whether this category appears in search/catalogue [src/oscar/apps/catalogue/abstract_models.py:166-171]()
```

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:127-332]()

## Product Structure

Django Oscar supports three types of product structures to handle various e-commerce scenarios [src/oscar/apps/catalogue/abstract_models.py:373-395]():

```mermaid
graph TD
    subgraph "Product Structure Logic"
        Standalone["STANDALONE
        - Title & Class required
        - No parent"]

        Parent["PARENT
        - Title & Class required
        - Has children
        - No stock records"]

        Child["CHILD
        - Has parent
        - Inherits Class
        - Has stock records"]

        Standalone --"is type of"--> AbstractProduct
        Parent --"is type of"--> AbstractProduct
        Child --"is type of"--> AbstractProduct
        Parent --"has many"--> Child
        Child --"belongs to"--> Parent
    end
```

1. **Standalone Products**: Independent products with no variants.
2. **Parent Products**: Represent a group of related products; cannot have stock records [src/oscar/apps/catalogue/abstract_models.py:381-381]().
3. **Child Products**: Specific versions of a parent product; inherit product class from parent [src/oscar/apps/catalogue/abstract_models.py:586-588]().

For details, see [Product Models](#3.1).

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:373-395]()
- [tests/integration/catalogue/test_product.py:81-191]()

## Attribute System

The attribute system enables flexible product specifications using an EAV (Entity-Attribute-Value) pattern [src/oscar/apps/catalogue/product_attributes.py:61-64]().

```mermaid
graph TD
    subgraph "Attribute Code Space"
        ProductClass["AbstractProductClass"]
        ProductAttribute["AbstractProductAttribute
        - type (text, integer, etc)"]
        ProductAttributeValue["AbstractProductAttributeValue
        - value_{type}"]
        
        Product["AbstractProduct
        - attr (ProductAttributesContainer)"]

        ProductClass --"defines"--> ProductAttribute
        Product --"has values via"--> ProductAttributeValue
        ProductAttributeValue --"maps to"--> ProductAttribute
        Product --"accesses via"--> Product["product.attr.code"]
    end
```

1. **Attribute Definition**: Attributes are defined at the `ProductClass` level [src/oscar/apps/catalogue/abstract_models.py:123-124]().
2. **Attribute Access**: Products access attributes through the `attr` property, managed by `ProductAttributesContainer` [src/oscar/apps/catalogue/product_attributes.py:61-72]().
3. **Inheritance**: Child products can access and override parent attribute values [src/oscar/apps/catalogue/abstract_models.py:644-647]().

For details, see [Product Attributes](#3.2).

Sources:
- [src/oscar/apps/catalogue/product_attributes.py:61-325]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()

## Query Optimization and Search

The catalogue system includes specialized query methods in `ProductQuerySet` to optimize database access [src/oscar/apps/catalogue/managers.py:73-74]().

- **`browsable()`**: Excludes non-canonical (child) and non-public products [src/oscar/apps/catalogue/managers.py:117-121]().
- **`prefetch_attribute_values()`**: Prefetches attribute values for products and their parents in a single pass [src/oscar/apps/catalogue/managers.py:174-200]().
- **`filter_by_attributes()`**: Allows querying products by attribute values as if they were fields [src/oscar/apps/catalogue/managers.py:74-90]().

Search integration is typically handled via `django-haystack`. For details, see [Product Views and Search](#3.3).

Sources:
- [src/oscar/apps/catalogue/managers.py:73-241]()
- [tests/unit/catalogue/test_managers.py:20-106]()

## Child Pages
- [Product Models](#3.1) — Detail the product data models, structure, and categories.
- [Product Attributes](#3.2) — Explain the EAV attribute system and custom types.
- [Product Views and Search](#3.3) — Detail storefront display and search integration.

---

# Page: Product Models

# Product Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [sandbox/fixtures/child_products.json](sandbox/fixtures/child_products.json)
- [sandbox/fixtures/multi-stockrecord-product.json](sandbox/fixtures/multi-stockrecord-product.json)
- [sandbox/fixtures/orders.json](sandbox/fixtures/orders.json)
- [src/oscar/apps/address/abstract_models.py](src/oscar/apps/address/abstract_models.py)
- [src/oscar/apps/address/admin.py](src/oscar/apps/address/admin.py)
- [src/oscar/apps/address/migrations/0007_useraddress_code.py](src/oscar/apps/address/migrations/0007_useraddress_code.py)
- [src/oscar/apps/catalogue/abstract_models.py](src/oscar/apps/catalogue/abstract_models.py)
- [src/oscar/apps/catalogue/managers.py](src/oscar/apps/catalogue/managers.py)
- [src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py](src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py)
- [src/oscar/apps/catalogue/migrations/0021_auto_20201005_0844.py](src/oscar/apps/catalogue/migrations/0021_auto_20201005_0844.py)
- [src/oscar/apps/catalogue/migrations/0029_product_code.py](src/oscar/apps/catalogue/migrations/0029_product_code.py)
- [src/oscar/apps/catalogue/migrations/0032_category_exclude_from_menu_category_long_description.py](src/oscar/apps/catalogue/migrations/0032_category_exclude_from_menu_category_long_description.py)
- [src/oscar/apps/catalogue/models.py](src/oscar/apps/catalogue/models.py)
- [src/oscar/apps/catalogue/product_attributes.py](src/oscar/apps/catalogue/product_attributes.py)
- [src/oscar/apps/order/admin.py](src/oscar/apps/order/admin.py)
- [src/oscar/apps/order/migrations/0010_auto_20200724_0909.py](src/oscar/apps/order/migrations/0010_auto_20200724_0909.py)
- [src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py](src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py)
- [src/oscar/apps/partner/migrations/0007_partneraddress_code.py](src/oscar/apps/partner/migrations/0007_partneraddress_code.py)
- [src/oscar/templates/oscar/catalogue/category.html](src/oscar/templates/oscar/catalogue/category.html)
- [src/oscar/templates/oscar/catalogue/detail.html](src/oscar/templates/oscar/catalogue/detail.html)
- [src/oscar/templatetags/category_tags.py](src/oscar/templatetags/category_tags.py)
- [tests/_site/apps/catalogue/migrations/0021_auto_20201005_0844.py](tests/_site/apps/catalogue/migrations/0021_auto_20201005_0844.py)
- [tests/_site/apps/catalogue/migrations/0029_product_code.py](tests/_site/apps/catalogue/migrations/0029_product_code.py)
- [tests/_site/apps/catalogue/migrations/0032_category_exclude_from_menu_category_long_description.py](tests/_site/apps/catalogue/migrations/0032_category_exclude_from_menu_category_long_description.py)
- [tests/integration/address/test_models.py](tests/integration/address/test_models.py)
- [tests/integration/catalogue/test_attributes.py](tests/integration/catalogue/test_attributes.py)
- [tests/integration/catalogue/test_category.py](tests/integration/catalogue/test_category.py)
- [tests/integration/catalogue/test_product.py](tests/integration/catalogue/test_product.py)
- [tests/unit/catalogue/test_managers.py](tests/unit/catalogue/test_managers.py)
- [tests/unit/catalogue/test_models.py](tests/unit/catalogue/test_models.py)
- [tests/unit/catalogue/test_product_attributes.py](tests/unit/catalogue/test_product_attributes.py)

</details>



This document details the core model structures used to represent products in the Django Oscar e-commerce framework. It focuses on the product data models, their relationships, and the dynamic attribute system.

## Overview

Django Oscar uses a flexible product modeling system that supports various product structures and a dynamic attributes system. The product models are designed to handle a wide range of product types, from simple standalone products to complex product hierarchies with variants.

The following diagram illustrates the primary product models and their relationships:

**Catalogue Model Relationships**
```mermaid
classDiagram
    class Product {
        +CharField title
        +SlugField slug
        +NullCharField upc
        +CharField structure
        +ForeignKey product_class
        +ForeignKey parent
        +BooleanField is_public
    }
    
    class ProductClass {
        +CharField name
        +AutoSlugField slug 
        +BooleanField requires_shipping
        +BooleanField track_stock
    }
    
    class Category {
        +CharField name
        +SlugField slug
        +TextField description
        +ImageField image
        +BooleanField is_public
    }
    
    class ProductAttribute {
        +CharField name
        +SlugField code
        +CharField type
        +BooleanField required
        +ForeignKey product_class
    }
    
    class ProductAttributeValue {
        +ForeignKey attribute
        +ForeignKey product
        +ValueField value_*
    }

    Product --> ProductClass: "belongs to [abstract_models.py:414]"
    Product --> Category: "categorized by [abstract_models.py:431]"
    Product --> Product: "parent/child [abstract_models.py:408]"
    ProductClass --> ProductAttribute: "has many [abstract_models.py:123]"
    Product --> ProductAttributeValue: "has many [abstract_models.py:444]"
    ProductAttribute --> ProductAttributeValue: "defined by [abstract_models.py:1027]"
```

Sources: 
- [src/oscar/apps/catalogue/abstract_models.py:82-125]()
- [src/oscar/apps/catalogue/abstract_models.py:127-333]()
- [src/oscar/apps/catalogue/abstract_models.py:358-921]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1058]()

## Product Structure Types

Oscar supports three types of product structures, defined by the `structure` field in `AbstractProduct` [src/oscar/apps/catalogue/abstract_models.py:382-386]():

1. **Standalone Products**: Regular products that exist independently.
2. **Parent Products**: Products that represent a group or set of related products (variants). They cannot be bought directly and do not have stock records.
3. **Child Products**: Products that belong to a parent product, representing specific variations (e.g., a specific size/color).

**Product Hierarchy Structure**
```mermaid
graph TD
    subgraph "Product Structures [abstract_models.py:364]"
        A["Standalone Product"]
        
        subgraph "Parent-Child Relationship [abstract_models.py:372]"
            B["Parent Product"] --> C1["Child Product (Variant 1)"]
            B --> C2["Child Product (Variant 2)"]
            B --> C3["Child Product (Variant 3)"]
        end
    end
```

The model enforces specific validation rules based on these structures within the `clean()` method [src/oscar/apps/catalogue/abstract_models.py:539-588]():
- **Standalone**: Must have a `product_class` and a `title`.
- **Parent**: Must have a `product_class` and a `title`. Cannot have a `parent`.
- **Child**: Must have a `parent`. Cannot have a `product_class` (it inherits from parent) or its own categories.

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:358-386]()
- [src/oscar/apps/catalogue/abstract_models.py:539-588]()
- [tests/integration/catalogue/test_product.py:81-191]()

## Product Class

The `AbstractProductClass` model defines the type of a product and determines what attributes and options are available for that type of product [src/oscar/apps/catalogue/abstract_models.py:82-125]().

Key features:
- **requires_shipping**: Controls shortcuts in checkout for digital vs physical goods [src/oscar/apps/catalogue/abstract_models.py:98]().
- **track_stock**: Determines if stock levels should be tracked [src/oscar/apps/catalogue/abstract_models.py:102]().
- **options**: Defines user-specified values required at add-to-basket time (e.g., a personalized message) [src/oscar/apps/catalogue/abstract_models.py:108]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-125]()

## Categories

Categories provide a hierarchical organization for products. Oscar uses `django-treebeard`'s `MP_Node` (Materialized Path) for the tree implementation [src/oscar/apps/catalogue/abstract_models.py:127]().

Key features:
- **Full Name**: Generates a breadcrumb-style name (e.g., 'Books > Fiction') [src/oscar/apps/catalogue/abstract_models.py:189-199]().
- **Public Status**: Uses `is_public` and `ancestors_are_public` to control visibility in the frontend [src/oscar/apps/catalogue/abstract_models.py:166-178]().
- **URL Generation**: Slugs are concatenated to form the full path [src/oscar/apps/catalogue/abstract_models.py:201-217]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:127-333]()
- [src/oscar/templatetags/category_tags.py:70-136]()

## Product Attributes (EAV System)

Oscar implements an Entity-Attribute-Value (EAV) pattern to allow custom attributes without schema migrations.

### Attribute Types
The `AbstractProductAttribute` model supports various types including `text`, `integer`, `boolean`, `float`, `richtext`, `date`, `option`, and `multi_option` [src/oscar/apps/catalogue/abstract_models.py:964-981]().

### Product Attributes Container
The `ProductAttributesContainer` proxy (accessed via `product.attr`) provides a Pythonic interface to these values [src/oscar/apps/catalogue/product_attributes.py:61]().

**Attribute Data Flow**
```mermaid
sequenceDiagram
    participant User as "Code/Developer"
    participant Attr as "product.attr (ProductAttributesContainer)"
    participant Cache as "AttributesQuerysetCache"
    participant DB as "Database (ProductAttributeValue)"

    User->>Attr: product.attr.weight = 10
    Attr->>Attr: Set weight in __dict__
    Attr->>Attr: Add 'weight' to _dirty set
    User->>Attr: product.attr.save()
    Attr->>DB: Update/Create ProductAttributeValue
```

Sources:
- [src/oscar/apps/catalogue/product_attributes.py:61-104]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1058]()
- [tests/integration/catalogue/test_attributes.py:17-36]()

## Querying and Browsable Set

The `ProductQuerySet` provides optimized methods for retrieving products [src/oscar/apps/catalogue/managers.py:73]().

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `browsable()` | Products for the public catalogue | `filter(parent=None, is_public=True)` [src/oscar/apps/catalogue/managers.py:117-121]() |
| `base_queryset()` | Standard prefetching for performance | `select_related("product_class")`, `prefetch_related("stockrecords", "images")` [src/oscar/apps/catalogue/managers.py:92-115]() |
| `filter_by_attributes()` | Querying by EAV values | Dynamic joins on `ProductAttributeValue` [src/oscar/apps/catalogue/managers.py:74-90]() |
| `prefetch_attribute_values()` | Solve N+1 for attributes | Prefetches `ProductAttributeValue` for main products and parents [src/oscar/apps/catalogue/managers.py:174-245]() |

Sources:
- [src/oscar/apps/catalogue/managers.py:73-245]()

## Recommendations

Products can be linked via `AbstractProductRecommendation` [src/oscar/apps/catalogue/abstract_models.py:913]().
- **Primary**: The product being viewed.
- **Recommendation**: The suggested product.
- **Ranking**: Used to order the display of recommendations [src/oscar/apps/catalogue/abstract_models.py:920]().

The `Product` model provides a `sorted_recommended_products` property that returns these ordered by ranking [src/oscar/apps/catalogue/abstract_models.py:821-824]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:821-824]()
- [src/oscar/apps/catalogue/abstract_models.py:913-954]()

---

# Page: Product Attributes

# Product Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/catalogue/abstract_models.py](src/oscar/apps/catalogue/abstract_models.py)
- [src/oscar/apps/catalogue/managers.py](src/oscar/apps/catalogue/managers.py)
- [src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py](src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py)
- [src/oscar/apps/catalogue/migrations/0024_remove_duplicate_attributes.py](src/oscar/apps/catalogue/migrations/0024_remove_duplicate_attributes.py)
- [src/oscar/apps/catalogue/migrations/0025_attribute_code_uniquetogether_constraint.py](src/oscar/apps/catalogue/migrations/0025_attribute_code_uniquetogether_constraint.py)
- [src/oscar/apps/catalogue/migrations/0026_predefined_product_options.py](src/oscar/apps/catalogue/migrations/0026_predefined_product_options.py)
- [src/oscar/apps/catalogue/product_attributes.py](src/oscar/apps/catalogue/product_attributes.py)
- [src/oscar/templates/oscar/catalogue/detail.html](src/oscar/templates/oscar/catalogue/detail.html)
- [tests/_site/apps/catalogue/migrations/0024_remove_duplicate_attributes.py](tests/_site/apps/catalogue/migrations/0024_remove_duplicate_attributes.py)
- [tests/_site/apps/catalogue/migrations/0025_attribute_code_uniquetogether_constraint.py](tests/_site/apps/catalogue/migrations/0025_attribute_code_uniquetogether_constraint.py)
- [tests/_site/apps/catalogue/migrations/0026_predefined_product_options.py](tests/_site/apps/catalogue/migrations/0026_predefined_product_options.py)
- [tests/integration/catalogue/test_attributes.py](tests/integration/catalogue/test_attributes.py)
- [tests/integration/catalogue/test_product.py](tests/integration/catalogue/test_product.py)
- [tests/unit/catalogue/test_managers.py](tests/unit/catalogue/test_managers.py)
- [tests/unit/catalogue/test_product_attributes.py](tests/unit/catalogue/test_product_attributes.py)

</details>



Product attributes are a key component in Django Oscar that allows you to define custom characteristics for different types of products. Unlike fixed fields on the product model, attributes provide a flexible way to add and manage varied properties depending on the product type using the Entity-Attribute-Value (EAV) pattern.

For information about overall product models, see [Product Models](#3.1). For information about how products are displayed, see [Product Views and Search](#3.3).

## Overview

Product attributes allow store administrators to define specific characteristics for different product types without requiring database schema modifications. For example:

- Books might have attributes like "number of pages", "author", and "ISBN"
- Clothing might have "size", "color", and "material"
- Electronics might have "voltage", "dimensions", and "warranty period"

Each product type (`ProductClass`) can have its own set of attributes that are appropriate for that type of product [src/oscar/apps/catalogue/abstract_models.py:82-91]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-91]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()
- [src/oscar/apps/catalogue/product_attributes.py:61-72]()

## Attribute Architecture

The attribute system is composed of four primary entities:
1.  `ProductClass`: Defines the "schema" for a group of products [src/oscar/apps/catalogue/abstract_models.py:82-126]().
2.  `ProductAttribute`: Defines an individual property (e.g., "Color") linked to a `ProductClass` [src/oscar/apps/catalogue/abstract_models.py:957-1057]().
3.  `ProductAttributeValue`: Stores the actual data for a specific `Product` and `ProductAttribute` [src/oscar/apps/catalogue/abstract_models.py:1060-1283]().
4.  `ProductAttributesContainer`: A proxy object accessed via `product.attr` that provides a Pythonic API to manage these values [src/oscar/apps/catalogue/product_attributes.py:61-92]().

### Code Entity Relationship

```mermaid
classDiagram
    class ProductClass {
        +name: CharField
        +slug: AutoSlugField
        +attributes: RelatedManager
        +has_attributes() Boolean
    }
    
    class Product {
        +product_class: ForeignKey
        +attr: ProductAttributesContainer
        +get_attribute_values() QuerySet
    }
    
    class ProductAttribute {
        +product_class: ForeignKey
        +name: CharField
        +code: SlugField
        +type: CharField
        +required: BooleanField
        +validate_value(value)
    }
    
    class ProductAttributeValue {
        +attribute: ForeignKey
        +product: ForeignKey
        +value_text: TextField
        +value_integer: IntegerField
        +value_boolean: BooleanField
        +value_option: ForeignKey
        +value_multi_option: ManyToManyField
    }
    
    class ProductAttributesContainer {
        -_product: Product
        -_cache: AttributesQuerysetCache
        +save()
        +refresh()
        +validate_attributes()
    }
    
    ProductClass "1" -- "*" ProductAttribute : defines
    Product "*" -- "1" ProductClass : typed by
    Product "1" -- "1" ProductAttributesContainer : exposed via .attr
    Product "1" -- "*" ProductAttributeValue : stores values
    ProductAttribute "1" -- "*" ProductAttributeValue : describes
```

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:82-124]()
- [src/oscar/apps/catalogue/abstract_models.py:358-919]()
- [src/oscar/apps/catalogue/abstract_models.py:957-1057]()
- [src/oscar/apps/catalogue/product_attributes.py:61-105]()

## Types of Product Attributes

Oscar supports multiple attribute types defined in `ProductAttribute` [src/oscar/apps/catalogue/abstract_models.py:968-984](). Each type maps to a specific field in the `ProductAttributeValue` model [src/oscar/apps/catalogue/abstract_models.py:1086-1111]().

| Type | Constant | Field in `ProductAttributeValue` |
|------|----------|----------------------------------|
| `text` | `TEXT` | `value_text` |
| `integer` | `INTEGER` | `value_integer` |
| `boolean` | `BOOLEAN` | `value_boolean` |
| `float` | `FLOAT` | `value_float` |
| `richtext` | `RICHTEXT` | `value_richtext` |
| `date` | `DATE` | `value_date` |
| `datetime` | `DATETIME` | `value_datetime` |
| `option` | `OPTION` | `value_option` |
| `multi_option` | `MULTI_OPTION` | `value_multi_option` |
| `entity` | `ENTITY` | `value_entity` |
| `file` | `FILE` | `value_file` |
| `image` | `IMAGE` | `value_image` |

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:968-1013]()
- [src/oscar/apps/catalogue/abstract_models.py:1086-1111]()

## The ProductAttributesContainer (`product.attr`)

The `ProductAttributesContainer` class [src/oscar/apps/catalogue/product_attributes.py:61]() acts as a dynamic proxy. When you access `product.attr.some_code`, it uses `__getattribute__` to either return a cached value or initialize the container by fetching values from the database [src/oscar/apps/catalogue/product_attributes.py:162-172]().

### Data Flow: Setting an Attribute

```mermaid
sequenceDiagram
    participant User as Developer
    participant PAC as ProductAttributesContainer
    participant PAV as ProductAttributeValue
    participant DB as Database

    User->>PAC: product.attr.weight = 10
    PAC->>PAC: _dirty.add('weight')
    User->>PAC: product.attr.save()
    PAC->>PAC: validate_attributes()
    PAC->>PAV: attribute.save_value(product, value)
    PAV->>DB: UPDATE/INSERT product_attribute_value
```

Sources:
- [src/oscar/apps/catalogue/product_attributes.py:179-187]()
- [src/oscar/apps/catalogue/product_attributes.py:236-258]()
- [src/oscar/apps/catalogue/abstract_models.py:1042-1057]()

## Parent-Child Product Attributes

Oscar implements attribute inheritance for product variants (child products).

1.  **Inheritance**: If a child product does not have a specific attribute value, it inherits the value from its parent [src/oscar/apps/catalogue/abstract_models.py:794-823]().
2.  **Precedence**: A value explicitly set on the child product overrides the parent's value [src/oscar/apps/catalogue/abstract_models.py:811-814]().
3.  **Aggregation**: The method `get_attribute_values()` returns a combined set of values from both child and parent [src/oscar/apps/catalogue/abstract_models.py:794-823]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:794-823]()
- [tests/unit/catalogue/test_product_attributes.py:75-118]()

## Performance and Query Optimization

Fetching attributes for multiple products can lead to an N+1 query problem. Oscar provides specialized tools in `ProductQuerySet` [src/oscar/apps/catalogue/managers.py:73]() to mitigate this.

### Prefetching
`prefetch_attribute_values()` uses `Prefetch` objects to load all `ProductAttributeValue` records for both products and their parents in just a few queries [src/oscar/apps/catalogue/managers.py:174-241]().

### Filtering by Attributes
The `filter_by_attributes()` method allows querying products based on attribute values as if they were real database fields [src/oscar/apps/catalogue/managers.py:74-90](). It uses an `AttributeFilter` utility to construct the appropriate `Q` objects across the EAV table [src/oscar/apps/catalogue/managers.py:11-70]().

Sources:
- [src/oscar/apps/catalogue/managers.py:11-70]()
- [src/oscar/apps/catalogue/managers.py:74-90]()
- [src/oscar/apps/catalogue/managers.py:174-241]()

## Creating Custom Attribute Types

While Oscar provides many types, you can extend the system by:
1.  Overriding `AbstractProductAttribute` to add new type choices [src/oscar/apps/catalogue/abstract_models.py:968-984]().
2.  Overriding `AbstractProductAttributeValue` to add new `value_` fields if the existing ones (text, integer, etc.) are insufficient [src/oscar/apps/catalogue/abstract_models.py:1086-1111]().
3.  Updating the `_get_value` and `_set_value` properties on the value model to handle the new logic [src/oscar/apps/catalogue/abstract_models.py:1124-1185]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:968-984]()
- [src/oscar/apps/catalogue/abstract_models.py:1086-1111]()
- [src/oscar/apps/catalogue/abstract_models.py:1124-1185]()

## Displaying Attributes in Templates

In templates, attributes are typically accessed via `product.get_attribute_values` to ensure inheritance is respected [src/oscar/templates/oscar/catalogue/detail.html:141]().

```html
{% for av in product.get_attribute_values %}
    <tr>
        <th>{{ av.attribute.name }}</th>
        <td>{{ av.value_as_html }}</td>
    </tr>
{% endfor %}
```

The `value_as_html` method provides a safe string representation of the attribute value, handling formatting for types like `boolean` (Yes/No) or `multi_option` [src/oscar/apps/catalogue/abstract_models.py:1218-1224]().

Sources:
- [src/oscar/apps/catalogue/abstract_models.py:1218-1224]()
- [src/oscar/templates/oscar/catalogue/detail.html:141-146]()

---

# Page: Product Views and Search

# Product Views and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_create_a_custom_benefit.rst](docs/source/howto/how_to_create_a_custom_benefit.rst)
- [docs/source/howto/how_to_create_a_custom_condition.rst](docs/source/howto/how_to_create_a_custom_condition.rst)
- [docs/source/howto/how_to_create_a_custom_range.rst](docs/source/howto/how_to_create_a_custom_range.rst)
- [docs/source/howto/how_to_setup_solr.rst](docs/source/howto/how_to_setup_solr.rst)
- [docs/source/releases/v0.6.2.rst](docs/source/releases/v0.6.2.rst)
- [src/oscar/apps/catalogue/views.py](src/oscar/apps/catalogue/views.py)
- [src/oscar/apps/search/apps.py](src/oscar/apps/search/apps.py)
- [src/oscar/apps/search/facets.py](src/oscar/apps/search/facets.py)
- [src/oscar/apps/search/forms.py](src/oscar/apps/search/forms.py)
- [src/oscar/apps/search/search_indexes.py](src/oscar/apps/search/search_indexes.py)
- [src/oscar/templates/oscar/catalogue/browse.html](src/oscar/templates/oscar/catalogue/browse.html)
- [src/oscar/templates/oscar/catalogue/partials/review.html](src/oscar/templates/oscar/catalogue/partials/review.html)
- [src/oscar/templates/oscar/catalogue/reviews/partials/review_stars.html](src/oscar/templates/oscar/catalogue/reviews/partials/review_stars.html)
- [src/oscar/templates/oscar/offer/range.html](src/oscar/templates/oscar/offer/range.html)
- [src/oscar/templates/oscar/search/results.html](src/oscar/templates/oscar/search/results.html)
- [tests/_site/specialurls.py](tests/_site/specialurls.py)
- [tests/functional/catalogue/test_catalogue.py](tests/functional/catalogue/test_catalogue.py)
- [tests/integration/search/test_munger.py](tests/integration/search/test_munger.py)

</details>



This page documents how Django Oscar displays products to users in the storefront and provides product search functionality. It covers the core views used to display product details, product listings, the django-haystack search integration, facets, and Solr setup.

## Product View Architecture

Django Oscar's product views handle how products are displayed to users in the storefront. The framework provides several core views for displaying product information:

### Code-to-System Mapping: Product Views
```mermaid
flowchart TD
    subgraph "Product Views [oscar.apps.catalogue.views]"
        PDV["ProductDetailView"]
        CV["CatalogueView (from search.views)"]
        PCV["ProductCategoryView (from search.views)"]
    end
    
    subgraph "Models [oscar.apps.catalogue.models]"
        Product["Product Model"]
        Category["Category Model"]
    end
    
    subgraph "Templates [oscar/templates/oscar/catalogue/]"
        detail["detail.html"]
        detail_class["detail-for-class-{slug}.html"]
        detail_upc["detail-for-upc-{upc}.html"]
    end

    subgraph "Signals [oscar.apps.catalogue.signals]"
        product_viewed["product_viewed signal"]
    end
    
    PDV --> Product
    PDV --> detail
    PDV --> detail_class
    PDV --> detail_upc
    PDV --> product_viewed
    
    CV --> Product
    PCV --> Product
    PCV --> Category
```
Sources: [src/oscar/apps/catalogue/views.py:16-126](), [tests/functional/catalogue/test_catalogue.py:13-73]()

### Product Detail View

The `ProductDetailView` [src/oscar/apps/catalogue/views.py:16-121]() is responsible for displaying individual product pages. It extends Django's `DetailView` and includes several key behaviors:

1.  **Canonical URL enforcement**: Redirects to the correct URL if accessed through a non-canonical path via `redirect_if_necessary` [src/oscar/apps/catalogue/views.py:63-70]().
2.  **Parent-child relationship handling**: Can be configured via `enforce_parent` to redirect child products to their parent's detail page [src/oscar/apps/catalogue/views.py:64-65]().
3.  **Access control**: Verifies product visibility in `is_viewable` based on the `is_public` flag and user staff status [src/oscar/apps/catalogue/views.py:48-54]().
4.  **Tracking**: Sends the `product_viewed` signal when a product is viewed [src/oscar/apps/catalogue/views.py:91-98]().
5.  **Stock Alerts**: Integrates with `ProductAlert` to check if a user has an active alert for a product [src/oscar/apps/catalogue/views.py:78-86]().

| Attribute | Default | Description |
| :--- | :--- | :--- |
| `enforce_paths` | `True` | Whether to redirect to the canonical URL [src/oscar/apps/catalogue/views.py:23]() |
| `enforce_parent` | `False` | Whether to redirect child products to their parent's URL [src/oscar/apps/catalogue/views.py:28]() |

### Template Selection
The `ProductDetailView` uses a hierarchical template selection process in `get_template_names` [src/oscar/apps/catalogue/views.py:100-121]():
1.  `oscar/catalogue/detail-for-upc-{upc}.html`
2.  `oscar/catalogue/detail-for-class-{slug}.html`
3.  `oscar/catalogue/detail.html`

Sources: [src/oscar/apps/catalogue/views.py:16-121](), [tests/functional/catalogue/test_catalogue.py:13-75]()

## Search Architecture and Integration

Oscar integrates with `django-haystack` to provide search and product listing capabilities. While `CatalogueView` and `ProductCategoryView` are logically part of the catalogue, they are imported from `search.views` to leverage the search backend for filtering and facets [src/oscar/apps/catalogue/views.py:125-126]().

### Search Indexing
The `ProductIndex` class [src/oscar/apps/search/search_indexes.py:10-111]() defines how products are mapped to the search engine:
*   **Browsable Queryset**: Only "browsable" products (standalone or parent products) are indexed via `index_queryset` [src/oscar/apps/search/search_indexes.py:43-45]().
*   **Pricing/Stock Strategy**: Since pricing varies, the indexer uses a default strategy from `Selector().strategy()` to index a representative price and stock level [src/oscar/apps/search/search_indexes.py:64-90]().
*   **Text Search**: Uses a template `oscar/search/indexes/product/item_text.txt` for the primary document text [src/oscar/apps/search/search_indexes.py:12-16]().

### Search Data Flow
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserQuery["User Search Term / Category Browse"]
    end

    subgraph "Code Entity Space"
        SQS["base_sqs() [oscar.apps.search.facets]"]
        PI["ProductIndex [oscar.apps.search.search_indexes]"]
        FM["FacetMunger [oscar.apps.search.facets]"]
    end

    subgraph "Backend Space"
        Solr["Solr / Whoosh Engine"]
    end

    UserQuery --> SQS
    SQS --> PI
    PI --> Solr
    Solr --> FM
    FM -->|"munged_data"| BrowseTemplate["browse.html / results.html"]
```
Sources: [src/oscar/apps/search/search_indexes.py:10-45](), [src/oscar/apps/search/facets.py:16-49]()

### Faceted Search
Facets are configured via the `OSCAR_SEARCH_FACETS` setting. The `base_sqs` function [src/oscar/apps/search/facets.py:16-29]() applies these facets to the Haystack `SearchQuerySet`.
*   **Field Facets**: Direct mapping to indexed fields (e.g., category, rating).
*   **Query Facets**: Predefined queries (e.g., price ranges).
*   **FacetMunger**: The `FacetMunger` class [src/oscar/apps/search/facets.py:32-132]() processes the raw facet counts from the search backend and generates "select" and "deselect" URLs for the frontend templates.

Sources: [src/oscar/apps/search/facets.py:1-133](), [src/oscar/templates/oscar/catalogue/browse.html:47-56]()

## Solr Setup and Configuration

Apache Solr is the recommended production search backend for Oscar [docs/source/howto/how_to_setup_solr.rst:9]().

### Integration Steps
1.  **Haystack Connection**: Define the Solr engine and URL in `HAYSTACK_CONNECTIONS` [docs/source/howto/how_to_setup_solr.rst:64-74]().
2.  **Schema Generation**: Oscar provides a management command to build the required XML configuration for Solr:
    ```bash
    ./manage.py build_solr_schema --configure-directory=${SOLR_CONF_DIR}
    ```
    [docs/source/howto/how_to_setup_solr.rst:82-87]()
3.  **Indexing**: Populate the search engine using `rebuild_index` [docs/source/howto/how_to_setup_solr.rst:102]().

### Customizing Facets with Solr
To add custom product attributes to faceted search:
1.  Fork the `search` app and subclass `ProductIndex` [docs/source/howto/how_to_setup_solr.rst:113-127]().
2.  Add fields with `faceted=True` and implement `prepare_[field]` methods [docs/source/howto/how_to_setup_solr.rst:129-136]().
3.  Update the Solr `schema.xml` with the new fields [docs/source/howto/how_to_setup_solr.rst:140-146]().
4.  Register the new fields in `OSCAR_SEARCH_FACETS` [docs/source/howto/how_to_setup_solr.rst:163-176]().

Sources: [docs/source/howto/how_to_setup_solr.rst:1-180]()

## Pagination and Sorting

Product listings use standard pagination.
*   **Default Count**: Controlled by `OSCAR_PRODUCTS_PER_PAGE` [tests/functional/catalogue/test_catalogue.py:96]().
*   **Handling Errors**: If an invalid page is requested, the view redirects to the index [tests/functional/catalogue/test_catalogue.py:118-123]().
*   **Sorting**: The `browse.html` and `results.html` templates include a sort dropdown which updates the `SearchQuerySet` ordering [src/oscar/templates/oscar/catalogue/browse.html:82-86](), [src/oscar/templates/oscar/search/results.html:64-66]().

Sources: [src/oscar/templates/oscar/catalogue/browse.html:68-105](), [tests/functional/catalogue/test_catalogue.py:95-123]()

---

# Page: Offers and Promotions

# Offers and Promotions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_create_a_custom_benefit.rst](docs/source/howto/how_to_create_a_custom_benefit.rst)
- [docs/source/howto/how_to_create_a_custom_condition.rst](docs/source/howto/how_to_create_a_custom_condition.rst)
- [docs/source/howto/how_to_create_a_custom_range.rst](docs/source/howto/how_to_create_a_custom_range.rst)
- [docs/source/howto/how_to_setup_solr.rst](docs/source/howto/how_to_setup_solr.rst)
- [docs/source/releases/v0.6.2.rst](docs/source/releases/v0.6.2.rst)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)

</details>



Django Oscar provides a flexible, extensible system for creating offers and promotions that apply discounts based on various business rules. This page offers a high-level overview of the core models powering Oscar’s offer engine: `ConditionalOffer`, `Range`, `Condition`, and `Benefit`. It introduces how these components relate and work together, and links to detailed child pages for each topic.

This guide assumes familiarity with Oscar’s basket and checkout systems, as offers commonly integrate with them.

---

## Overview of Core Offer Concepts

Oscar implements offers around the principle: **"If the customer basket meets certain conditions, apply one or more benefits to it."**

This core idea is embodied in the `ConditionalOffer` model, which links together a **condition** and a **benefit**. Each condition defines the criteria under which an offer is valid (e.g. "basket must contain 3 items from category X"), and each benefit specifies the discount or promotion applied if the condition is met (e.g. "give 10% off those items").

Both conditions and benefits operate over **ranges** of products — essentially defining the subset of the catalogue the offer applies to. Ranges provide sets of products via flags for all products, explicit inclusion/exclusion lists, and categories.

```mermaid
%% Core Oscar Offer Models
graph TD
    CO["ConditionalOffer"]
    C["Condition"]
    B["Benefit"]
    R["Range"]

    CO -->|"links to one"| C
    CO -->|"links to one"| B
    C -->|"uses"| R
    B -->|"uses"| R
```

The classes `ConditionalOffer`, `Range`, `Condition`, and `Benefit` are found primarily in `src/oscar/apps/offer/abstract_models.py` [src/oscar/apps/offer/abstract_models.py:91-254]() and extend dynamically via proxy models.

---

## ConditionalOffer

The `ConditionalOffer` model represents an offer that can be applied to a customer’s basket if its linked condition is met. It specifies:

- **Offer Types**: Site-wide, Voucher-linked, User-specific, or Session-based offers (e.g. visitors from affiliate links get discounts).
- **Status**: Whether the offer is open, suspended, or consumed (exhausted usage).
- **Exclusivity and Combination**: Offers can be exclusive (cannot combine with other offers on the same items) or designate other combinable offers explicitly.
- **Priority**: Controls application order; higher priority offers are applied first.
- **Usage Limits**: Max total applications, max user-specific applications, max per basket, and max total discount caps.
- **Availability**: Start and end datetime ranges determine when the offer is active.

A `ConditionalOffer` combines references to exactly one **condition** and one **benefit**.

```mermaid
graph TD
  CO["ConditionalOffer"]
  CT["offer_type: SITE, VOUCHER, USER, SESSION"]
  ST["status: OPEN, SUSPENDED, CONSUMED"]
  EX["exclusive: Boolean"]
  CM["combinations: ManyToMany to other ConditionalOffers"]
  PR["priority: Integer"]
  LIMITS["max_global_applications, max_basket_applications, max_user_applications, max_discount"]
  ACTP["start_datetime, end_datetime"]
  CO --> CT
  CO --> ST
  CO --> EX
  CO --> CM
  CO --> PR
  CO --> LIMITS
  CO --> ACTP
  CO --> C["Condition"]
  CO --> B["Benefit"]
```

For a thorough explanation, see the child page: [Conditional Offers](#4.1).

Sources: [src/oscar/apps/offer/abstract_models.py:91-254]()

---

## Range

A **Range** defines a collection of products to which offer conditions and benefits apply. Ranges are reusable product sets configured via the dashboard or code.

A range can encompass:

- The entire catalogue (flag `includes_all_products=True`).
- Specific products (added or excluded).
- Product categories (included or excluded).
- Product classes (types).

Ranges support hierarchies and exclusions: for example, if a product’s parent is in the range but is excluded, the product is not considered inside the range. Child products can be included by virtue of their parent's inclusion.

**Typical usage:**

```python
range = Range.objects.create(
    name="Summer Sale",
    includes_all_products=False,
)
range.add_product(product)
range.included_categories.add(category)
```

```mermaid
graph TD
  R["Range"]
  ALL["includes_all_products (boolean)"]
  INCL_PROD["included_products"]
  EXCL_PROD["excluded_products"]
  INCL_CAT["included_categories"]
  EXCL_CAT["excluded_categories"]
  PROD_CLASS["included product classes"]

  R --> ALL
  R --> INCL_PROD
  R --> EXCL_PROD
  R --> INCL_CAT
  R --> EXCL_CAT
  R --> PROD_CLASS
```

Ranges are implemented with complex product inclusion/exclusion logic to efficiently determine applicable products.

For details on managing product ranges, see the child page: [Ranges (#4.x - covered within conditions and benefits)](#4.x).

Sources: [src/oscar/apps/offer/abstract_models.py:959-1092](), [src/oscar/apps/offer/queryset.py:12-97]()

---

## Conditions

**Conditions** define the criteria that must be met for an offer to become active for a basket.

Oscar ships with several condition types, implemented as proxy subclasses on top of an abstract `Condition` base:

- **CountCondition** — requires a minimum number of items from a range.
- **ValueCondition** — requires the total basket value for items in the range to meet or exceed a threshold.
- **CoverageCondition** — requires a minimum number of distinct products from the range.

Each condition includes methods such as:

- `is_satisfied(offer, basket)`: Returns True if the basket meets the condition.
- `consume_items(offer, basket, affected_lines)`: Marks basket items as consumed to prevent reuse by other offers.
- `is_partially_satisfied(offer, basket)`: Returns True for partial fulfillment to enable upsell messaging.
- `get_upsell_message(offer, basket)`: Suggests text to help the customer qualify.

```mermaid
graph TD
  C["Condition (abstract base)"]
  CC["CountCondition"]
  VC["ValueCondition"]
  CVC["CoverageCondition"]

  C -->|"proxy"| CC
  C -->|"proxy"| VC
  C -->|"proxy"| CVC

  CC -->|methods| M1["is_satisfied()"]
  CC -->|methods| M2["consume_items()"]
  CC -->|methods| M3["get_upsell_message()"]
  VC -->|methods| M1
  VC -->|methods| M2
  VC -->|methods| M3
  CVC -->|methods| M1
  CVC -->|methods| M2
  CVC -->|methods| M3
```

For detailed information about conditions, see the child page: [Offer Conditions](#4.2).

Sources: [src/oscar/apps/offer/abstract_models.py:814-939](), [src/oscar/apps/offer/conditions.py:16-317]()

---

## Benefits

**Benefits** specify the discounts given when the attached condition is met.

Benefits are represented by many proxy models extending the abstract `Benefit`:

- **PercentageDiscountBenefit** — applies a percentage discount to applicable lines.
- **AbsoluteDiscountBenefit** — fixed amount off the basket.
- **FixedUnitDiscountBenefit** — fixed amount off each item.
- **FixedPriceBenefit** — charge a fixed price for items.
- **MultibuyDiscountBenefit** — e.g., 3-for-2 where cheapest product is free.
- **Shipping Benefits** — discounts on shipping costs including absolute, fixed price, or percentage off.

Key benefit methods:

- `apply(basket, condition, offer)`: Apply the benefit to the basket, generating discount application results.
- `get_applicable_lines(offer, basket, range)`: Identify eligible basket lines.
- `shipping_discount(shipping_charge)`: Returns the amount to discount shipping (if applicable).

```mermaid
graph TD
  B["Benefit (abstract base)"]
  PD["PercentageDiscountBenefit"]
  AD["AbsoluteDiscountBenefit"]
  FUD["FixedUnitDiscountBenefit"]
  FP["FixedPriceBenefit"]
  MB["MultibuyDiscountBenefit"]
  SB["ShippingBenefit"]

  B -->|proxy| PD
  B -->|proxy| AD
  B -->|proxy| FUD
  B -->|proxy| FP
  B -->|proxy| MB
  B -->|proxy| SB

  SB --> SAB["ShippingAbsoluteDiscountBenefit"]
  SB --> SFP["ShippingFixedPriceBenefit"]
  SB --> SPD["ShippingPercentageDiscountBenefit"]
```

Benefits can limit the number of items affected and are influenced by ranges that specify applicable products.

For complete details, see the child page: [Offer Benefits](#4.3).

Sources: [src/oscar/apps/offer/abstract_models.py:531-811](), [src/oscar/apps/offer/benefits.py:42-431]()

---

## How These Components Interact in Offer Application

When a basket is evaluated for discounts:

1. Relevant conditional offers (site, voucher, user, session) are collected.
2. Offers are sorted by priority.
3. For each offer:
   - The condition's `is_satisfied()` is checked against the basket.
   - If satisfied, the benefit's `apply()` method applies discounts.
   - Offering exclusivity and combination rules manage which discounts stack.
   - Basket items used in conditions and benefits are marked as “consumed” to prevent reuse or conflicting discounts.
4. The outcome is a set of discount adjustments applied to basket lines or shipping.

This is managed predominantly by the `Applicator` class, facilitating complex application logic and ensuring discounts respect offer limits and exclusivity.

```mermaid
sequenceDiagram
    participant B as Basket
    participant A as Applicator
    participant CO as ConditionalOffer
    participant C as Condition
    participant BN as Benefit
    participant L as Line

    B->>A: apply_offers(basket, user, request)
    A->>A: get_available_offers()
    A->>A: sort_by_priority()

    loop for each offer
        A->>CO: check is_satisfied(offer, basket)
        alt condition met
            CO->>BN: apply(basket, condition, offer)
            BN->>L: discount & consume items
            L->>L: mark items as consumed for this offer
        else condition not met
            CO-->>A: no discount (ZERO_DISCOUNT)
        end
    end
    A->>B: return offer applications and basket discounts
```

Sources: [src/oscar/apps/offer/applicator.py:14-110](), [src/oscar/apps/basket/utils.py:79-206]()

---

## Navigation to Child Pages for In-Depth Details

This page covers the high-level view. For detailed implementations and APIs, proceed to the following child pages:

| Child Page | Topic Covered                      |
|------------|----------------------------------|
| #4.1       | **Conditional Offers**: Types, availability, priority, application limits, lifecycle, and the Applicator class.                     |
| #4.2       | **Offer Conditions**: Types like CountCondition, ValueCondition, CoverageCondition; consumption rules; upsell messaging; proxy pattern. |
| #4.3       | **Offer Benefits**: Percentage, Fixed, Multibuy, Fixed Price, Shipping discounts, proxy pattern, and custom benefit creation.          |

---

## Summary

Oscar’s offers system is built around four key concepts:

| Concept            | Role                                 |
|--------------------|------------------------------------|
| **ConditionalOffer** | Combines a condition and a benefit, controls usage limits, exclusivity, and priority.     |
| **Condition**        | Defines criteria baskets must meet (e.g., items count, basket value).                   |
| **Benefit**          | Defines the discount or promotion applied once condition is met (e.g., % off).            |
| **Range**            | Specifies the set of products to which conditions and benefits apply.                     |

Together, these models enable creation of rich, flexible discounting rules suitable for many e-commerce scenarios. The extensible proxy pattern allows users to implement custom conditions and benefits.

---

# References and Source Files

- `src/oscar/apps/offer/abstract_models.py` [91-254](), [531-811]()
- `src/oscar/apps/offer/queryset.py` [12-97]()
- `src/oscar/apps/offer/conditions.py` [16-317]()
- `src/oscar/apps/offer/benefits.py` [42-431]()
- `src/oscar/apps/offer/applicator.py` [14-110]()
- `src/oscar/apps/basket/utils.py` [79-206]()

---

# Appendix: Bridging Natural Language to Code Entities

```mermaid
graph TD
  NaturalLanguage["Offer System Concepts"]
  CodeEntities["Oscar Models & Classes"]

  NaturalLanguage -->|"conditional offer" | CO["ConditionalOffer (model)"]
  NaturalLanguage -->|"range of products" | R["Range (model)"]
  NaturalLanguage -->|"conditions" | C["Condition (abstract base)"]
  NaturalLanguage -->|"benefits" | B["Benefit (abstract base)"]

  CO --> C
  CO --> B
  C -->|"proxies"| CC["CountCondition"]
  C --> VC["ValueCondition"]
  C --> CVC["CoverageCondition"]
  B --> PD["PercentageDiscountBenefit"]
  B --> AD["AbsoluteDiscountBenefit"]
  B --> FP["FixedPriceBenefit"]
  B --> MB["MultibuyDiscountBenefit"]
  B --> SB["ShippingBenefit"]
```

```mermaid
graph TD
  System["Offer Application Process"]
  Entities["Primary Oscar Classes"]

  System -->|"applies offers to"| Basket["Basket"]
  System -->|"uses"| Applicator["Applicator"]
  Applicator --> ConditionalOffer
  ConditionalOffer --> Condition
  ConditionalOffer --> Benefit
  Benefit --> DiscountResults["Discount / ApplicationResult"]
  Condition --> Range

  Basket --> LineItems["Basket Lines"]
  DiscountResults --> LineItems

  classDef codeEntity fill:#fff,stroke:#000,stroke-width:1px;
  class Applicator,ConditionalOffer,Condition,Benefit,Range,Basket,LineItems,DiscountResults codeEntity;
```

These diagrams map the user-facing terms to Oscar’s actual classes for code exploration.

---

With this understanding, developers can use the child pages to dive into the implementation details and effectively customize or extend Oscar’s offers for their business logic.

---

# Page: Conditional Offers

# Conditional Offers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/basket/formsets.py](src/oscar/apps/basket/formsets.py)
- [src/oscar/apps/dashboard/catalogue/formsets.py](src/oscar/apps/dashboard/catalogue/formsets.py)
- [src/oscar/apps/dashboard/offers/forms.py](src/oscar/apps/dashboard/offers/forms.py)
- [src/oscar/apps/dashboard/offers/views.py](src/oscar/apps/dashboard/offers/views.py)
- [src/oscar/apps/dashboard/offers/wizard_views.py](src/oscar/apps/dashboard/offers/wizard_views.py)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/applicator.py](src/oscar/apps/offer/applicator.py)
- [src/oscar/apps/offer/custom.py](src/oscar/apps/offer/custom.py)
- [src/oscar/apps/offer/migrations/0011_rangeproductfileupload_included.py](src/oscar/apps/offer/migrations/0011_rangeproductfileupload_included.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/models.py](src/oscar/apps/offer/models.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/apps/offer/views.py](src/oscar/apps/offer/views.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [src/oscar/templates/oscar/dashboard/offers/offer_list.html](src/oscar/templates/oscar/dashboard/offers/offer_list.html)
- [src/oscar/templates/oscar/dashboard/ranges/messages/range_products_saved.html](src/oscar/templates/oscar/dashboard/ranges/messages/range_products_saved.html)
- [src/oscar/templates/oscar/dashboard/vouchers/voucher_delete.html](src/oscar/templates/oscar/dashboard/vouchers/voucher_delete.html)
- [src/oscar/test/testcases.py](src/oscar/test/testcases.py)
- [tests/functional/dashboard/test_offer.py](tests/functional/dashboard/test_offer.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/dashboard/test_offer_forms.py](tests/integration/dashboard/test_offer_forms.py)
- [tests/integration/dashboard/test_offer_views.py](tests/integration/dashboard/test_offer_views.py)
- [tests/integration/dashboard/test_permissions.py](tests/integration/dashboard/test_permissions.py)
- [tests/integration/offer/test_absolute_benefit.py](tests/integration/offer/test_absolute_benefit.py)
- [tests/integration/offer/test_applicator.py](tests/integration/offer/test_applicator.py)
- [tests/integration/offer/test_multibuy_benefit.py](tests/integration/offer/test_multibuy_benefit.py)
- [tests/integration/offer/test_offer.py](tests/integration/offer/test_offer.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)
- [tests/integration/offer/test_shipping_benefit.py](tests/integration/offer/test_shipping_benefit.py)
- [tests/integration/offer/test_shipping_percentage_benefit.py](tests/integration/offer/test_shipping_percentage_benefit.py)

</details>



Conditional offers are a key feature of the Django Oscar e-commerce framework that enable merchants to create sophisticated discount and promotion rules. This page documents the offer system's architecture, components, and how offers are applied to customer baskets.

For information about specific offer condition types, see [Offer Conditions](#4.2). For information about offer benefit types, see [Offer Benefits](#4.3).

## Overview

Conditional offers in Django Oscar follow a simple conceptual model: "When a customer satisfies **condition X**, they receive **benefit Y** on products from **range Z**." The offer system provides a flexible way to define sales promotions such as:

- Buy one get one free (BOGOF)
- 25% off when you spend $100
- Free shipping when you buy from a specific range
- 3 for 2 on all products

### Code Entity Space Mapping

The following diagram bridges the business logic (Natural Language Space) to the actual classes and relationships in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Promo["Promotion Strategy"]
        Rules["Eligibility Rules"]
        Reward["Discount Reward"]
        Selection["Product Selection"]
    end

    subgraph "Code Entity Space (oscar.apps.offer)"
        CondOffer["ConditionalOffer Model"]
        Condition["Condition Model"]
        Benefit["Benefit Model"]
        Range["Range Model"]
        
        CondOffer --> |"condition FK"| Condition
        CondOffer --> |"benefit FK"| Benefit
        Condition --> |"range FK"| Range
        Benefit --> |"range FK"| Range
    end

    Promo -.-> CondOffer
    Rules -.-> Condition
    Reward -.-> Benefit
    Selection -.-> Range
```

Sources:
- [src/oscar/apps/offer/abstract_models.py:91-175]()
- [src/oscar/apps/offer/abstract_models.py:813-818]()
- [src/oscar/apps/offer/abstract_models.py:531-536]()

## Core Components

Conditional offers are built from three main components:

### Conditional Offer Model

The `AbstractConditionalOffer` model is the central component that ties conditions and benefits together. Each offer has a status (Open, Suspended, Consumed), availability dates, and usage restrictions.

```mermaid
classDiagram
    class AbstractConditionalOffer {
        +name: CharField
        +description: TextField
        +offer_type: CharField
        +status: CharField
        +condition: ForeignKey
        +benefit: ForeignKey
        +priority: IntegerField
        +start_datetime: DateTimeField
        +end_datetime: DateTimeField
        +max_global_applications: PositiveIntegerField
        +max_user_applications: PositiveIntegerField
        +max_basket_applications: PositiveIntegerField
        +max_discount: DecimalField
        +total_discount: DecimalField
        +num_applications: PositiveIntegerField
        +exclusive: BooleanField
        +combinations: ManyToManyField
        +is_available()
        +is_condition_satisfied()
        +apply_benefit()
        +get_max_applications()
    }
```

Sources:
- [src/oscar/apps/offer/abstract_models.py:91-529]()

### Offer Types

Oscar supports four types of offers defined in `AbstractConditionalOffer.TYPE_CHOICES`:

1. **Site Offers** (`SITE`): Available to all customers on the site.
2. **Voucher Offers** (`VOUCHER`): Only available after entering a voucher code. Dates are typically ignored in favor of voucher dates.
3. **User Offers** (`USER`): Available to specific types of users (e.g., student discounts).
4. **Session Offers** (`SESSION`): Temporary offers available for the duration of a user session (e.g., affiliate triggers).

Sources:
- [src/oscar/apps/offer/abstract_models.py:121-142]()
- [src/oscar/apps/offer/abstract_models.py:187-189]()

### Ranges

Ranges define which products can be used for the condition and/or benefit. A `Range` can include:

- All products (`includes_all_products=True`)
- Specific products (`included_products`)
- Products from specific categories (`included_categories`)
- Products with specific classes (`classes`)

Ranges can also explicitly exclude certain products or categories. The `RangeQuerySet` provides `contains_product` logic to efficiently determine if a product belongs to a range, handling complex parent/child product structures.

Sources:
- [src/oscar/apps/offer/abstract_models.py:959-1375]()
- [src/oscar/apps/offer/queryset.py:12-97]()
- [tests/integration/offer/test_range.py:8-168]()

## Offer Application Lifecycle

The application of offers to a basket is orchestrated by the `Applicator` class and the `apply_offers` utility.

### The Applicator Class

The `Applicator` (defined in `oscar.apps.offer.applicator`) is responsible for fetching relevant offers and applying them to a basket. It retrieves offers through several methods:
- `get_site_offers()`
- `get_basket_offers(basket, user)`
- `get_user_offers(user)`
- `get_session_offers(request)`

### Application Flow

```mermaid
sequenceDiagram
    participant B as Basket
    participant A as Applicator
    participant O as ConditionalOffer
    participant C as Condition
    participant Bn as Benefit
    
    B->>A: apply(basket, user, request)
    A->>A: get_offers(basket, user, request)
    Note over A: Sorts offers by priority (descending)
    
    loop For each offer
        A->>O: is_available(user)
        alt is_available is True
            loop Until max_applications reached
                A->>O: apply_benefit(basket)
                O->>C: is_satisfied(basket)
                alt Condition satisfied
                    O->>Bn: apply(basket, condition, offer)
                    Bn-->>O: Result (Discount)
                else
                    O-->>A: ZERO_DISCOUNT (Break loop)
                end
            end
        end
    end
```

Sources:
- [src/oscar/apps/offer/abstract_models.py:350-369]()
- [src/oscar/apps/offer/abstract_models.py:178-183]()

### Priority and Exclusivity

- **Priority**: Offers are applied in descending order of their `priority` field. Higher priority offers consume items first.
- **Exclusivity**: If `exclusive=True`, the offer cannot be combined with others on the same items.
- **Combinations**: Non-exclusive offers can define specific other non-exclusive offers they are allowed to combine with via the `combinations` ManyToMany field.

Sources:
- [src/oscar/apps/offer/abstract_models.py:144-157]()
- [src/oscar/apps/offer/abstract_models.py:178-183]()

## Dashboard Management

Merchants manage offers through a multi-step wizard in the dashboard.

### Offer Wizard Steps

The creation/editing process is split across several views in `oscar.apps.dashboard.offers.views`:

1. **Metadata** (`OfferMetaDataView`): Name, description, and `offer_type`.
2. **Benefit** (`OfferBenefitView`): Referred to as the "Incentive" in the UI. Defines the reward and range.
3. **Condition** (`OfferConditionView`): Defines eligibility rules (Count, Value, etc.) and range.
4. **Restrictions** (`OfferRestrictionsView`): Dates, application limits, priority, and exclusivity.

### Range Management

Ranges are managed separately via `RangeListView`, `RangeCreateView`, and `RangeUpdateView`. Merchants can upload large lists of SKUs/UPCs via the `RangeProductListView` using `RangeProductForm`, which supports both direct text input and file uploads.

Sources:
- [src/oscar/apps/dashboard/offers/views.py:125-184]()
- [src/oscar/apps/dashboard/ranges/views.py:26-108]()
- [src/oscar/apps/dashboard/ranges/forms.py:30-45]()

## Availability Checks

The `is_available` method in `AbstractConditionalOffer` performs several checks before an offer is considered for application:

1. **Status Check**: Must be `OPEN`.
2. **Date Check**: Current time must be between `start_datetime` and `end_datetime`.
3. **Application Limits**:
    - `max_global_applications`: Total times the offer can be used across the site.
    - `max_user_applications`: Times a single user can use the offer.
    - `max_basket_applications`: Times the offer can be applied within a single basket.
    - `max_discount`: The total discount amount this offer is allowed to give.

Sources:
- [src/oscar/apps/offer/abstract_models.py:334-404]()
- [src/oscar/apps/dashboard/offers/forms.py:47-71]()

## Implementation Details: Proxy Models

Both `Condition` and `Benefit` use a proxy pattern via `BaseOfferMixin`. This allows the database to store basic parameters (type, value, range) while the business logic is implemented in Python classes. The `proxy()` method loads the appropriate class based on the `proxy_class` field or the `type` field mapping.

Sources:
- [src/oscar/apps/offer/abstract_models.py:33-61]()
- [src/oscar/apps/offer/abstract_models.py:51-58]()

---

# Page: Offer Conditions

# Offer Conditions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_create_a_custom_benefit.rst](docs/source/howto/how_to_create_a_custom_benefit.rst)
- [docs/source/howto/how_to_create_a_custom_condition.rst](docs/source/howto/how_to_create_a_custom_condition.rst)
- [docs/source/howto/how_to_create_a_custom_range.rst](docs/source/howto/how_to_create_a_custom_range.rst)
- [docs/source/howto/how_to_setup_solr.rst](docs/source/howto/how_to_setup_solr.rst)
- [docs/source/releases/v0.6.2.rst](docs/source/releases/v0.6.2.rst)
- [src/oscar/apps/basket/abstract_models.py](src/oscar/apps/basket/abstract_models.py)
- [src/oscar/apps/basket/utils.py](src/oscar/apps/basket/utils.py)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/conditions.py](src/oscar/apps/offer/conditions.py)
- [src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py](src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/basket/test_models.py](tests/integration/basket/test_models.py)
- [tests/integration/basket/test_utils.py](tests/integration/basket/test_utils.py)
- [tests/integration/offer/test_condition.py](tests/integration/offer/test_condition.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)
- [tests/integration/offer/test_upsell_messages.py](tests/integration/offer/test_upsell_messages.py)

</details>



Offer Conditions define the criteria that must be met for a conditional offer to be applied to a basket in Django Oscar. They form the "when" part of the offer system, answering the question: "When should this discount be applied?"

## Overview

Conditions work alongside benefits to create complete offers in Django Oscar's promotional system. Each offer is composed of a condition (when to apply) and a benefit (what to apply). The condition evaluates a basket to determine whether it qualifies for a discount, while the benefit determines the type and amount of discount to apply.

The relationship between these entities is managed by the `ConditionalOffer` model.

Title: Offer Structure and Domain Relationships
```mermaid
graph TD
    subgraph "Natural Language Space"
        Promo["Promotion Strategy"]
        Criteria["Eligibility Criteria"]
        Reward["Reward / Discount"]
        Products["Product Group"]
    end

    subgraph "Code Entity Space"
        ConditionalOffer["ConditionalOffer (abstract_models.py)"]
        Condition["Condition (abstract_models.py)"]
        Benefit["Benefit (abstract_models.py)"]
        Range["Range (abstract_models.py)"]
        
        ConditionalOffer -->|"ForeignKey"| Condition
        ConditionalOffer -->|"ForeignKey"| Benefit
        Condition -->|"ForeignKey"| Range
        Benefit -->|"ForeignKey"| Range
    end

    Promo --- ConditionalOffer
    Criteria --- Condition
    Reward --- Benefit
    Products --- Range
```

Sources: [src/oscar/apps/offer/abstract_models.py:91-175](), [src/oscar/apps/offer/abstract_models.py:813-843]()

## Condition Types

Django Oscar provides three built-in condition types, implemented using the **Proxy Pattern**. This allows specialized logic to reside in Python classes while persisting configuration data in a single `Condition` database table.

Title: Condition Class Hierarchy and Proxy Mapping
```mermaid
graph TD
    subgraph "Database Entities"
        ConditionTable["Condition (DB Table)"]
    end

    subgraph "Code Logic (Proxy Classes)"
        BaseCondition["Condition (abstract_models.py)"]
        CountCondition["CountCondition (conditions.py)"]
        ValueCondition["ValueCondition (conditions.py)"]
        CoverageCondition["CoverageCondition (conditions.py)"]
        
        BaseCondition -- "Proxies to" --> CountCondition
        BaseCondition -- "Proxies to" --> ValueCondition
        BaseCondition -- "Proxies to" --> CoverageCondition
    end

    ConditionTable -- "Loaded via proxy()" --> BaseCondition
```

Sources: [src/oscar/apps/offer/abstract_models.py:37-61](), [src/oscar/apps/offer/conditions.py:16-214]()

### Count Condition
`CountCondition` checks if a basket contains at least a specified number of items from a given range. It uses `line.quantity_without_offer_discount(offer)` to determine eligibility, ensuring that items already discounted by this offer aren't counted twice.

**Example**: "Buy at least 5 items from the 'Summer Sale' range."

Sources: [src/oscar/apps/offer/conditions.py:16-54]()

### Value Condition
`ValueCondition` checks if the total value of qualifying items in a basket meets or exceeds a specified threshold. It calculates the value based on the `unit_price` of items after other offers have been applied but before the current offer's benefit.

**Example**: "Spend at least £50 on items in the 'Electronics' range."

Sources: [src/oscar/apps/offer/conditions.py:216-260]()

### Coverage Condition
`CoverageCondition` checks for the number of **distinct** products from a given range. Unlike `CountCondition`, having 10 units of the same product only counts as 1 towards the "coverage" requirement.

**Example**: "Buy 3 different titles from the 'Science Fiction' range."

Sources: [src/oscar/apps/offer/conditions.py:108-149]()

## Item Consumption and Partial Satisfaction

### Item Consumption
To prevent "double dipping" (using the same item to satisfy multiple exclusive offers), Oscar uses a consumption mechanism. When a condition is satisfied and a benefit applied, `consume_items()` is called.

This method interacts with the `LineOfferConsumer` (accessed via `line.discounts`) to mark specific quantities of a basket line as "consumed" by the `ConditionalOffer`.

- **CountCondition**: Consumes a quantity equal to the condition's value [src/oscar/apps/offer/conditions.py:81-105]().
- **CoverageCondition**: Consumes exactly 1 unit from each distinct product line that contributed to the satisfaction [src/oscar/apps/offer/conditions.py:174-202]().

### Partial Satisfaction and Upselling
Conditions can determine if they are "nearly met" using `is_partially_satisfied(offer, basket)`. If this returns `True`, the system can generate an "upsell message" via `get_upsell_message()`.

- **CountCondition**: "Buy 2 more products from 'Clothing' to get 10% off" [src/oscar/apps/offer/conditions.py:71-79]().
- **ValueCondition**: "Spend £5.01 more from 'Books' to get free shipping" [src/oscar/apps/offer/conditions.py:279-286]().

Sources: [src/oscar/apps/basket/utils.py:79-131](), [src/oscar/apps/offer/conditions.py:67-79]()

## Implementation Detail: The Proxy Pattern

The `BaseOfferMixin` provides the `proxy()` method used by both Conditions and Benefits. It uses a `proxy_class` string field (containing the full python path) or a `type` field to instantiate the correct logic class with the model's data.

```python
def proxy(self):
    # ... logic to load the class via load_proxy()
    if self.proxy_class:
        klass = load_proxy(self.proxy_class)
        return klass(**field_dict)
```

This architecture allows developers to create custom conditions by:
1. Subclassing `Condition` in their own app.
2. Implementing `is_satisfied` and `consume_items`.
3. Setting the `proxy_class` on a `Condition` record to the Python path of the new class.

Sources: [src/oscar/apps/offer/abstract_models.py:37-61](), [src/oscar/apps/offer/abstract_models.py:849-850]()

## Data Flow: Offer Evaluation

The `Applicator` orchestrates the evaluation. It iterates through available offers and calls `apply_benefit` on the `ConditionalOffer`.

Title: Evaluation Sequence
```mermaid
sequenceDiagram
    participant A as Applicator
    participant CO as ConditionalOffer
    participant C as Condition (Proxy)
    participant B as Benefit (Proxy)
    participant L as LineOfferConsumer

    A->>CO: apply_benefit(basket)
    CO->>C: is_satisfied(offer, basket)
    Note over C: Iterates basket.all_lines()
    C-->>CO: True
    CO->>B: apply(basket, condition, offer)
    B->>L: consume(qty, offer)
    B-->>CO: ApplicationResult
    CO->>C: consume_items(offer, basket, affected_lines)
    C->>L: consume(remaining_qty, offer)
```

Sources: [src/oscar/apps/offer/applicator.py:15-45](), [src/oscar/apps/offer/abstract_models.py:350-373](), [src/oscar/apps/offer/conditions.py:81-105]()

---

# Page: Offer Benefits

# Offer Benefits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_create_a_custom_benefit.rst](docs/source/howto/how_to_create_a_custom_benefit.rst)
- [docs/source/howto/how_to_create_a_custom_condition.rst](docs/source/howto/how_to_create_a_custom_condition.rst)
- [docs/source/howto/how_to_create_a_custom_range.rst](docs/source/howto/how_to_create_a_custom_range.rst)
- [docs/source/howto/how_to_setup_solr.rst](docs/source/howto/how_to_setup_solr.rst)
- [docs/source/releases/v0.6.2.rst](docs/source/releases/v0.6.2.rst)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/dashboard/tables.py](src/oscar/apps/dashboard/tables.py)
- [src/oscar/apps/dashboard/users/tables.py](src/oscar/apps/dashboard/users/tables.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/benefits.py](src/oscar/apps/offer/benefits.py)
- [src/oscar/apps/offer/migrations/0012_fixedunitdiscountbenefit_alter_benefit_type.py](src/oscar/apps/offer/migrations/0012_fixedunitdiscountbenefit_alter_benefit_type.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [src/oscar/templates/oscar/dashboard/table.html](src/oscar/templates/oscar/dashboard/table.html)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/offer/test_benefit.py](tests/integration/offer/test_benefit.py)
- [tests/integration/offer/test_fixed_unit_benefit.py](tests/integration/offer/test_fixed_unit_benefit.py)
- [tests/integration/offer/test_percentage_benefit.py](tests/integration/offer/test_percentage_benefit.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)
- [tests/unit/dashboard/test_tables.py](tests/unit/dashboard/test_tables.py)

</details>



Offer Benefits define the rewards or discounts that are applied when a customer meets the requirements of an offer condition in Django Oscar. Benefits form a key component of the promotional offers system, determining exactly what discount or advantage a customer receives when an offer's conditions are satisfied.

For information about the conditions that trigger benefits, see [Offer Conditions](4.2).
For information about the complete offer system, see [Conditional Offers](4.1).

## Benefit Types and Their Purposes

Django Oscar provides several built-in benefit types to handle common e-commerce discount scenarios. These are implemented as proxy models of the base `Benefit` model [src/oscar/apps/offer/benefits.py:42-431]().

**Benefit Hierarchy and Categories**
```mermaid
graph TD
    A["Benefit (Abstract Model)"] --> B["Product Discount Benefits"]
    A --> C["Shipping Benefits"]
    A --> D["Post-Order Benefits"]
    
    B --> E["PercentageDiscountBenefit"]
    B --> F["AbsoluteDiscountBenefit"]
    B --> G["FixedUnitDiscountBenefit"]
    B --> H["FixedPriceBenefit"]
    B --> I["MultibuyDiscountBenefit"]
    
    C --> J["ShippingAbsoluteDiscountBenefit"]
    C --> K["ShippingFixedPriceBenefit"]
    C --> L["ShippingPercentageDiscountBenefit"]
    
    E["PercentageDiscountBenefit\n(e.g., 20% off)"]
    F["AbsoluteDiscountBenefit\n(e.g., $10 off total)"]
    G["FixedUnitDiscountBenefit\n(e.g., $5 off each item)"]
    H["FixedPriceBenefit\n(e.g., 3 for $20)"]
    I["MultibuyDiscountBenefit\n(e.g., Buy 1 Get 1 Free)"]
    
    J["ShippingAbsoluteDiscountBenefit\n(e.g., $5 off shipping)"]
    K["ShippingFixedPriceBenefit\n(e.g., Shipping for $2.99)"]
    L["ShippingPercentageDiscountBenefit\n(e.g., 50% off shipping)"]
```
Sources: [src/oscar/apps/offer/abstract_models.py:531-811](), [src/oscar/apps/offer/benefits.py:32-431]()

### Product Discount Benefits
*   **Percentage Discount** (`PercentageDiscountBenefit`): Applies a percentage reduction to the price of qualifying products [src/oscar/apps/offer/benefits.py:42-114]().
*   **Absolute Discount** (`AbsoluteDiscountBenefit`): Applies a fixed currency amount discount to the total of qualifying items in the basket [src/oscar/apps/offer/benefits.py:116-204]().
*   **Fixed Unit Discount** (`FixedUnitDiscountBenefit`): Applies a fixed discount amount to *each* qualifying product unit [src/oscar/apps/offer/benefits.py:206-258]().
*   **Fixed Price Benefit** (`FixedPriceBenefit`): Sets a specific total price for a bundle of products that satisfy the condition [src/oscar/apps/offer/benefits.py:261-326]().
*   **Multibuy Discount** (`MultibuyDiscountBenefit`): Typically used for "Buy one get one free" scenarios; it discounts the cheapest item in the qualifying set to zero [src/oscar/apps/offer/benefits.py:329-362]().

### Shipping Benefits
*   **Shipping Absolute Discount** (`ShippingAbsoluteDiscountBenefit`): Reduces the shipping charge by a fixed amount [src/oscar/apps/offer/benefits.py:381-396]().
*   **Shipping Fixed Price** (`ShippingFixedPriceBenefit`): Forces the shipping charge to a specific value [src/oscar/apps/offer/benefits.py:399-414]().
*   **Shipping Percentage Discount** (`ShippingPercentageDiscountBenefit`): Reduces the shipping charge by a percentage [src/oscar/apps/offer/benefits.py:417-431]().

## Benefit Model Architecture

The `AbstractBenefit` model is the foundation for all benefits. It uses a **Proxy Pattern** to provide specific logic based on the `type` field [src/oscar/apps/offer/abstract_models.py:33-61]().

**Code Entity Mapping: Benefit Structure**
```mermaid
classDiagram
    class AbstractBenefit {
        <<Model>>
        +ForeignKey range
        +CharField type
        +DecimalField value
        +PositiveIntegerField max_affected_items
        +CharField proxy_class
        +proxy() Benefit
        +apply(basket, condition, offer) Result
        +clean() void
    }
    class BaseOfferMixin {
        <<Abstract>>
        +proxy()
        +name()
        +description()
    }
    BaseOfferMixin <|-- AbstractBenefit
    AbstractBenefit <|-- PercentageDiscountBenefit : Proxy
    AbstractBenefit <|-- AbsoluteDiscountBenefit : Proxy
```

### Key Attributes
*   **`range`**: A `ForeignKey` to `offer.Range`, defining which products this benefit applies to [src/oscar/apps/offer/abstract_models.py:537-542]().
*   **`type`**: Determines which built-in proxy class to use [src/oscar/apps/offer/abstract_models.py:544-550]().
*   **`value`**: The numerical value (percentage or amount) [src/oscar/apps/offer/abstract_models.py:551]().
*   **`max_affected_items`**: Limits the number of items a benefit can apply to in a single basket [src/oscar/apps/offer/abstract_models.py:553-558]().
*   **`proxy_class`**: Allows specifying a custom Python class path to override standard behavior without changing the database `type` [src/oscar/apps/offer/abstract_models.py:560-565]().

Sources: [src/oscar/apps/offer/abstract_models.py:531-565]()

## The Proxy Pattern
The `BaseOfferMixin.proxy()` method is responsible for transforming a generic `Benefit` instance into its specialized subclass [src/oscar/apps/offer/abstract_models.py:37-61]().

1.  It checks if the instance is already a proxy.
2.  If a `proxy_class` is defined, it loads that class using `load_proxy` [src/oscar/apps/offer/abstract_models.py:51-56]().
3.  Otherwise, it uses the `proxy_map` to find the class associated with the `type` field [src/oscar/apps/offer/abstract_models.py:57-58]().

This allows the database to store a single `Benefit` table while the application logic resides in specialized, lightweight proxy classes.

Sources: [src/oscar/apps/offer/abstract_models.py:37-61](), [src/oscar/apps/offer/abstract_models.py:597-614]()

## Benefit Application Flow

When an offer is processed, the `apply` method is called. This method must return an `ApplicationResult` (usually `BasketDiscount` or `ShippingDiscount`) [src/oscar/apps/offer/benefits.py:113]().

**Sequence: Applying a Benefit to a Basket**
```mermaid
sequenceDiagram
    participant O as ConditionalOffer
    participant B as BenefitProxy
    participant BK as Basket
    participant L as BasketLine
    
    O->>B: apply(basket, condition, offer)
    B->>B: get_applicable_lines(offer, basket)
    B->>L: quantity_without_offer_discount(offer)
    B->>B: Calculate discount amount
    B->>L: discount(amount, qty, offer)
    L->>L: Record discount in LineDiscountRegistry
    B-->>O: return BasketDiscount(total_discount)
```

### Key Functions
*   **`get_applicable_lines(offer, basket)`**: Filters basket lines to find those that belong to the benefit's `range` and haven't been fully consumed by higher-priority offers [src/oscar/apps/offer/abstract_models.py:773-802]().
*   **`apply_discount(line, discount, quantity, offer)`**: A helper that calls `line.discount()` to record the benefit application on the specific basket line [src/oscar/apps/offer/benefits.py:33-39]().

Sources: [src/oscar/apps/offer/benefits.py:33-114](), [src/oscar/apps/offer/abstract_models.py:773-811]()

## Custom Benefits

Creating a custom benefit involves three steps:
1.  **Define a Proxy Model**: Subclass `models.Benefit` and set `Meta.proxy = True` [docs/source/howto/how_to_create_a_custom_benefit.rst:31-35]().
2.  **Implement `apply`**: Calculate the discount and call `line.discount()` for affected lines [docs/source/howto/how_to_create_a_custom_benefit.rst:48-58]().
3.  **Register the Benefit**: Use `create_benefit(MyCustomBenefit)` to make it available in the Dashboard [docs/source/howto/how_to_create_a_custom_benefit.rst:114-116]().

### Post-Order Benefits
Benefits can also perform actions *after* an order is placed (e.g., awarding loyalty points).
*   **`apply`**: Returns a `PostOrderAction` result [docs/source/howto/how_to_create_a_custom_benefit.rst:99-100]().
*   **`apply_deferred(basket, order, application)`**: Executed during order placement to finalize the benefit [docs/source/howto/how_to_create_a_custom_benefit.rst:60-66]().

Example:
```python
class AwardPointsBenefit(models.Benefit):
    class Meta:
        proxy = True
    
    def apply(self, basket, condition, offer):
        condition.consume_items(basket, [])
        return models.PostOrderAction("You will receive 100 points")

    def apply_deferred(self, basket, order, application):
        # Logic to add points to user profile
        return "100 points awarded"
```
Sources: [docs/source/howto/how_to_create_a_custom_benefit.rst:26-108]()

## Validation and Rounding

Benefits include validation logic in the `clean()` method to ensure fields like `value` and `range` are appropriate for the chosen `type` [src/oscar/apps/offer/abstract_models.py:621-755]().

### Rounding Logic
The `round(amount, currency)` method handles currency quantization. By default, it uses `ROUND_DOWN` to two decimal places, but this can be overridden globally via the `OSCAR_OFFER_ROUNDING_FUNCTION` setting [src/oscar/apps/offer/abstract_models.py:757-771]().

Sources: [src/oscar/apps/offer/abstract_models.py:621-771](), [tests/integration/offer/test_benefit.py:48-69]()

---

# Page: Basket and Checkout

# Basket and Checkout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/basket/abstract_models.py](src/oscar/apps/basket/abstract_models.py)
- [src/oscar/apps/basket/utils.py](src/oscar/apps/basket/utils.py)
- [src/oscar/apps/checkout/mixins.py](src/oscar/apps/checkout/mixins.py)
- [src/oscar/apps/checkout/views.py](src/oscar/apps/checkout/views.py)
- [src/oscar/apps/offer/conditions.py](src/oscar/apps/offer/conditions.py)
- [src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py](src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py)
- [src/oscar/apps/order/migrations/0019_order_analytics_tracked.py](src/oscar/apps/order/migrations/0019_order_analytics_tracked.py)
- [src/oscar/apps/order/migrations/0020_alter_order_analytics_tracked.py](src/oscar/apps/order/migrations/0020_alter_order_analytics_tracked.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/functional/checkout/test_customer_checkout.py](tests/functional/checkout/test_customer_checkout.py)
- [tests/integration/basket/test_models.py](tests/integration/basket/test_models.py)
- [tests/integration/basket/test_utils.py](tests/integration/basket/test_utils.py)
- [tests/integration/checkout/test_mixins.py](tests/integration/checkout/test_mixins.py)
- [tests/integration/checkout/test_views.py](tests/integration/checkout/test_views.py)
- [tests/integration/offer/test_condition.py](tests/integration/offer/test_condition.py)
- [tests/integration/offer/test_upsell_messages.py](tests/integration/offer/test_upsell_messages.py)

</details>



The Basket and Checkout systems form the core shopping experience in Django Oscar. The Basket system manages products selected by users before purchase, while the Checkout system handles the process of converting a basket into a completed order. This page documents the architecture, key components, and workflows of these interconnected systems.

For information on product catalogs, see [Product Catalogue](#3). For information on offers and promotions that can be applied to baskets, see [Offers and Promotions](#4).

## 1. System Overview

Django Oscar's Basket and Checkout systems work together to create a complete shopping experience. The Basket system maintains a collection of products that a user intends to purchase, handling product additions, quantity updates, voucher applications, and "save for later" functionality. The Checkout system then guides the user through completing a purchase by collecting shipping information, calculating final costs, processing payment, and creating orders.

**Basket and Checkout Process Flow**

```mermaid
graph LR
    BA["Basket Actions"]
    BC["Basket Completion"]
    CS["Checkout Steps"]
    CO["Checkout Outcome"]
    
    BA -->|"Add Products,\nUpdate Quantities,\nApply Vouchers"| BC
    BC -->|"Proceed to\nCheckout"| CS
    CS -->|"Shipping Address,\nShipping Method,\nPayment Details"| CO
    CO -->|"Order Creation,\nPayment Processing,\nConfirmation"| Done["Order Complete"]
```

Sources: [src/oscar/apps/basket/abstract_models.py:33-67](), [src/oscar/apps/checkout/views.py:38-105]()

## 2. Basket System

### 2.1 Basket Models and Core Concepts

The Basket system uses two primary models to track user selections:

1.  **Basket** (`AbstractBasket`): Represents the overall shopping basket with methods for adding products, applying vouchers, and calculating totals [src/oscar/apps/basket/abstract_models.py:33-92]().
2.  **Line** (`AbstractLine`): Represents individual product entries in the basket, with quantity and price information.

Baskets can have different statuses defined in the `STATUS_CHOICES` [src/oscar/apps/basket/abstract_models.py:51-67]():
*   **Open**: Active baskets that users are still shopping with.
*   **Saved**: Baskets with items saved for later purchase.
*   **Frozen**: Baskets currently being submitted in checkout to prevent modification.
*   **Submitted**: Baskets that have been converted to orders.

```mermaid
classDiagram
    class Basket {
        +owner: User
        +status: String
        +vouchers: ManyToMany
        +all_lines() QuerySet
        +is_quantity_allowed(qty) Boolean
        +apply_offer(offer)
    }
    
    class Line {
        +basket: Basket
        +product: Product
        +quantity: Integer
        +price_excl_tax: Decimal
        +stockrecord: StockRecord
    }
    
    Basket "1" --> "*" Line : contains
```

Sources: [src/oscar/apps/basket/abstract_models.py:33-102](), [tests/integration/basket/test_models.py:18-50]()

### 2.2 Offer Application and Consumption

When products are in the basket, Oscar's offer system calculates discounts. This is handled by the `Applicator` and tracked via the `LineOfferConsumer`.

*   **LineOfferConsumer**: A facade for marking basket lines as consumed by specific offers to prevent double-discounting [src/oscar/apps/basket/utils.py:79-153]().
*   **Exclusivity**: The system checks if an offer is exclusive and prevents application if a higher-priority exclusive offer has already consumed the items [src/oscar/apps/basket/utils.py:170-191]().

For details, see [Basket Management](#5.1).

Sources: [src/oscar/apps/basket/utils.py:79-131](), [src/oscar/apps/offer/conditions.py:44-54]()

### 2.3 Session Management and Middleware

Oscar manages baskets for both anonymous and authenticated users using `BasketMiddleware`.
*   **Anonymous users**: Baskets are associated with the session.
*   **Authenticated users**: Baskets are associated with the `AUTH_USER_MODEL` [src/oscar/apps/basket/abstract_models.py:40-46]().
*   **Strategy Assignment**: The middleware assigns a pricing/availability `Strategy` to the basket, which is required for calculating totals [src/oscar/apps/basket/abstract_models.py:119-133]().

Sources: [src/oscar/apps/basket/abstract_models.py:115-133](), [tests/fixtures.py:16-32]()

## 3. Checkout System

### 3.1 Checkout Architecture

The Checkout system is a multi-step flow managed by views that inherit from `CheckoutSessionMixin`. This mixin provides access to session-scoped data like guest email and shipping addresses [src/oscar/apps/checkout/views.py:38-47]().

| View Class | Purpose | Pre-conditions |
| :--- | :--- | :--- |
| `IndexView` | Gateway for login/guest checkout [src/oscar/apps/checkout/views.py:38](). | Basket not empty [src/oscar/apps/checkout/views.py:47](). |
| `ShippingAddressView` | Collects or selects shipping address [src/oscar/apps/checkout/views.py:111](). | Email captured [src/oscar/apps/checkout/views.py:132](). |
| `ShippingMethodView` | Selects shipping method via `Repository`. | Shipping address set. |
| `PaymentDetailsView` | Final step before order placement. | Shipping method set. |

Sources: [src/oscar/apps/checkout/views.py:38-181](), [tests/functional/checkout/test_customer_checkout.py:34-43]()

### 3.2 Order Placement Mixin

The `OrderPlacementMixin` is the core logic for converting a basket into an order. It handles:
1.  **Order Number Generation**: Via `OrderNumberGenerator` [src/oscar/apps/checkout/mixins.py:84-88]().
2.  **Payment Handling**: `handle_payment` is designed to be overridden for specific gateways [src/oscar/apps/checkout/mixins.py:49-60]().
3.  **Order Creation**: Delegates to `OrderCreator` to persist the order, lines, and addresses [src/oscar/apps/checkout/mixins.py:162-175]().

```mermaid
graph TD
    OPM["OrderPlacementMixin.place_order"]
    SA["create_shipping_address"]
    BA["create_billing_address"]
    OC["OrderCreator.place_order"]
    BS["basket.submit()"]
    
    OPM --> SA
    OPM --> BA
    OPM --> OC
    OC --> BS
```

Sources: [src/oscar/apps/checkout/mixins.py:27-123](), [src/oscar/apps/checkout/mixins.py:125-177]()

### 3.3 Surcharges and Calculations

The checkout process accounts for surcharges (e.g., small order fees) using the `SurchargeApplicator`. These are factored into the total calculation before order submission [tests/integration/checkout/test_mixins.py:47-51]().

For details, see [Checkout Process](#5.2).

Sources: [tests/integration/checkout/test_mixins.py:47-63]()

## 4. Integration and Flow

The relationship between the Basket and Checkout systems is bridged during order placement.

**Natural Language to Code Mapping**

| Domain Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Shopping Cart | `Basket` | [src/oscar/apps/basket/abstract_models.py:33]() |
| Discount Logic | `Applicator` | [src/oscar/apps/basket/utils.py:9]() |
| Multi-step Flow | `CheckoutSessionMixin` | [src/oscar/apps/checkout/views.py:27]() |
| Order Creation | `OrderCreator` | [src/oscar/apps/checkout/mixins.py:11]() |
| Order Persistence | `Order` | [src/oscar/apps/checkout/views.py:29]() |

```mermaid
sequenceDiagram
    participant U as User
    participant B as Basket
    participant C as CheckoutView
    participant O as OrderCreator

    U->>B: add_product()
    B->>B: is_quantity_allowed()
    U->>C: Submit Shipping/Payment
    C->>O: place_order(basket)
    O->>B: basket.submit()
    B->>B: status = Submitted
```

Sources: [src/oscar/apps/basket/abstract_models.py:51-67](), [src/oscar/apps/checkout/mixins.py:162-175](), [src/oscar/apps/checkout/views.py:170-178]()

## Summary

The Basket system provides flexible state management for items and discounts, while the Checkout system provides a structured pipeline for capturing user data and finalizing transactions. Both are highly extensible via class-loading and mixins.

For detailed technical implementation:
*   [Basket Management](#5.1) — Tax calculation, line consumption, and voucher logic.
*   [Checkout Process](#5.2) — Customizing steps, payment integration, and guest flows.

---

# Page: Basket Management

# Basket Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/releases/v1.6.rst](docs/source/releases/v1.6.rst)
- [src/oscar/apps/basket/abstract_models.py](src/oscar/apps/basket/abstract_models.py)
- [src/oscar/apps/basket/forms.py](src/oscar/apps/basket/forms.py)
- [src/oscar/apps/basket/middleware.py](src/oscar/apps/basket/middleware.py)
- [src/oscar/apps/basket/utils.py](src/oscar/apps/basket/utils.py)
- [src/oscar/apps/basket/views.py](src/oscar/apps/basket/views.py)
- [src/oscar/apps/customer/auth_backends.py](src/oscar/apps/customer/auth_backends.py)
- [src/oscar/apps/customer/history.py](src/oscar/apps/customer/history.py)
- [src/oscar/apps/customer/receivers.py](src/oscar/apps/customer/receivers.py)
- [src/oscar/apps/dashboard/catalogue/widgets.py](src/oscar/apps/dashboard/catalogue/widgets.py)
- [src/oscar/apps/dashboard/partners/forms.py](src/oscar/apps/dashboard/partners/forms.py)
- [src/oscar/apps/offer/conditions.py](src/oscar/apps/offer/conditions.py)
- [src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py](src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py)
- [src/oscar/apps/partner/strategy.py](src/oscar/apps/partner/strategy.py)
- [src/oscar/core/validators.py](src/oscar/core/validators.py)
- [src/oscar/forms/widgets.py](src/oscar/forms/widgets.py)
- [src/oscar/templates/oscar/basket/partials/basket_content.html](src/oscar/templates/oscar/basket/partials/basket_content.html)
- [src/oscar/templates/oscar/checkout/shipping_address.html](src/oscar/templates/oscar/checkout/shipping_address.html)
- [src/oscar/templates/oscar/checkout/user_address_delete.html](src/oscar/templates/oscar/checkout/user_address_delete.html)
- [src/oscar/templates/oscar/customer/profile/profile.html](src/oscar/templates/oscar/customer/profile/profile.html)
- [src/oscar/templates/oscar/forms/widgets/date_time_picker.html](src/oscar/templates/oscar/forms/widgets/date_time_picker.html)
- [src/oscar/templates/oscar/forms/widgets/image_input_widget.html](src/oscar/templates/oscar/forms/widgets/image_input_widget.html)
- [src/oscar/templates/oscar/partials/footer.html](src/oscar/templates/oscar/partials/footer.html)
- [src/oscar/templates/oscar/partials/footer_checkout.html](src/oscar/templates/oscar/partials/footer_checkout.html)
- [src/oscar/test/basket.py](src/oscar/test/basket.py)
- [src/oscar/test/factories/__init__.py](src/oscar/test/factories/__init__.py)
- [src/oscar/test/utils.py](src/oscar/test/utils.py)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/functional/checkout/__init__.py](tests/functional/checkout/__init__.py)
- [tests/functional/customer/test_history.py](tests/functional/customer/test_history.py)
- [tests/functional/test_basket.py](tests/functional/test_basket.py)
- [tests/integration/basket/test_forms.py](tests/integration/basket/test_forms.py)
- [tests/integration/basket/test_middleware.py](tests/integration/basket/test_middleware.py)
- [tests/integration/basket/test_models.py](tests/integration/basket/test_models.py)
- [tests/integration/basket/test_utils.py](tests/integration/basket/test_utils.py)
- [tests/integration/catalogue/test_models.py](tests/integration/catalogue/test_models.py)
- [tests/integration/checkout/__init__.py](tests/integration/checkout/__init__.py)
- [tests/integration/core/test_validator.py](tests/integration/core/test_validator.py)
- [tests/integration/customer/test_auth_backend.py](tests/integration/customer/test_auth_backend.py)
- [tests/integration/customer/test_history.py](tests/integration/customer/test_history.py)
- [tests/integration/forms/test_widget.py](tests/integration/forms/test_widget.py)
- [tests/integration/offer/test_condition.py](tests/integration/offer/test_condition.py)
- [tests/integration/offer/test_upsell_messages.py](tests/integration/offer/test_upsell_messages.py)
- [tests/integration/partner/test_strategy.py](tests/integration/partner/test_strategy.py)

</details>



The Basket Management system in Django Oscar handles the core functionality related to user shopping baskets. This document explains how basket operations work, including adding products, applying discounts, calculating totals, and managing the basket lifecycle.

## Basket Overview

The basket system in Django Oscar is responsible for:

1. Storing items that customers intend to purchase.
2. Applying offers and discounts via the offer applicator pipeline.
3. Managing product quantities, options, and availability checks.
4. Calculating totals (tax, subtotals, discounts, and surcharges).
5. Handling basket persistence and merging (anonymous to authenticated).

```mermaid
graph TD
    subgraph "Basket System Components"
        Basket["Basket (Model)"] --> Line["Line (Model)"]
        Basket --> BasketView["BasketView"]
        Basket --> BasketMiddleware["BasketMiddleware"]
        Line --> LineOfferConsumer["LineOfferConsumer"]
        Line --> PurchaseInfo["PurchaseInfo"]
        Basket --> Strategy["Strategy System"]
        Basket --> Applicator["Offer Applicator"]
        Applicator --> OfferApplications["OfferApplications"]
    end
```

Sources: [src/oscar/apps/basket/abstract_models.py:33-102](), [src/oscar/apps/basket/middleware.py:16-58]()

## Basket Data Model

The system centers around the `Basket` and `Line` models, which track the state of a user's selection.

### Basket Model
The `AbstractBasket` model maintains the overall state and lifecycle. Baskets transition through various statuses:
*   `OPEN`: Currently active and editable [src/oscar/apps/basket/abstract_models.py:59]().
*   `MERGED`: Superseded by another basket after user login [src/oscar/apps/basket/abstract_models.py:60]().
*   `SAVED`: Items stored for later purchase [src/oscar/apps/basket/abstract_models.py:61]().
*   `FROZEN`: Locked during checkout to prevent modification [src/oscar/apps/basket/abstract_models.py:62]().
*   `SUBMITTED`: Successfully converted into an order [src/oscar/apps/basket/abstract_models.py:63]().

### Line Model
The `AbstractLine` represents a specific product and quantity. It acts as the primary target for discount application. Each line maintains a `line_reference` (a hash of product and options) to ensure that products with different customizations are treated as distinct lines [src/oscar/apps/basket/abstract_models.py:688-705]().

Sources: [src/oscar/apps/basket/abstract_models.py:33-81](), [src/oscar/apps/basket/abstract_models.py:664-686]()

## Adding Products to Basket

The `add_product` method on the `Basket` model is the entry point for item management. It handles:
1.  **Availability Checks**: Uses the assigned `Strategy` to verify if the product is purchasable [src/oscar/apps/basket/abstract_models.py:249-255]().
2.  **Quantity Validation**: Enforces `OSCAR_MAX_BASKET_QUANTITY_THRESHOLD` to prevent DOS attacks via the offer system [src/oscar/apps/basket/abstract_models.py:153-171]().
3.  **Line Creation/Update**: If a line with the same `line_reference` exists, it increments the quantity; otherwise, it creates a new `Line` [src/oscar/apps/basket/abstract_models.py:277-300]().

Sources: [src/oscar/apps/basket/abstract_models.py:238-315](), [src/oscar/apps/basket/abstract_models.py:165-190]()

## Offer Application and Line Consumption

Oscar uses a sophisticated consumption model to handle overlapping discounts.

### LineOfferConsumer
The `LineOfferConsumer` (formerly handled via `_affected_items`) is a facade that tracks how many items on a line have been "consumed" by specific offers [src/oscar/apps/basket/utils.py:79-91]().

*   **Exclusivity**: If an offer is marked as `exclusive`, it cannot be applied to items already consumed by other offers [src/oscar/apps/basket/utils.py:173-189]().
*   **Priority**: Offers are applied in order of priority. Higher priority offers consume items first [src/oscar/apps/basket/utils.py:178-181]().

### Offer Application Pipeline
1.  **Middleware Trigger**: `BasketMiddleware` calls `apply_offers_to_basket` [src/oscar/apps/basket/middleware.py:40]().
2.  **Applicator**: The `Applicator` fetches relevant `ConditionalOffer` instances (Site, Voucher, User, or Session types) [src/oscar/apps/offer/applicator.py:14-31]().
3.  **Consumption**: As benefits are applied, they call `Line.consume()` to mark items as used [src/oscar/apps/basket/utils.py:109-131]().

Sources: [src/oscar/apps/basket/utils.py:79-205](), [docs/source/releases/v1.6.rst:139-150]()

## Basket Middleware and Strategy Assignment

The `BasketMiddleware` is critical for initializing the basket environment for every request.

1.  **Strategy Assignment**: It uses a `Selector` to determine the correct pricing/availability `Strategy` for the current user and assigns it to `request.strategy` [src/oscar/apps/basket/middleware.py:27-28]().
2.  **Lazy Loading**: The basket is loaded lazily via `SimpleLazyObject` [src/oscar/apps/basket/middleware.py:57]().
3.  **Cookie Management**: For anonymous users, the basket ID is stored in a signed cookie (`oscar_open_basket`) [src/oscar/apps/basket/middleware.py:93-100]().
4.  **Merging**: If a user logs in with a cookie-based basket, the middleware triggers `merge_baskets` to move lines to the user's persistent basket [src/oscar/apps/basket/middleware.py:166-170]().

Sources: [src/oscar/apps/basket/middleware.py:16-101](), [src/oscar/apps/basket/middleware.py:146-171]()

## Tax and Surcharge Calculation

### Tax Calculation
Oscar supports both tax-inclusive and tax-exclusive pricing via the `Strategy` system.
*   The `Basket` model checks `is_tax_known` to determine if taxes have been successfully calculated for all lines [src/oscar/apps/basket/abstract_models.py:504-513]().
*   Line-level taxes are determined by the `pricing_policy` of the strategy [src/oscar/apps/basket/abstract_models.py:840-845]().

### SurchargeApplicator
During the basket summary and checkout phases, the `SurchargeApplicator` identifies additional costs (e.g., payment method fees) that are not part of product pricing or shipping [src/oscar/apps/basket/views.py:31](). These are added to the total calculated by the `OrderTotalCalculator` [src/oscar/apps/basket/views.py:148-150]().

Sources: [src/oscar/apps/basket/abstract_models.py:494-513](), [src/oscar/apps/basket/views.py:142-150]()

## Voucher Application

Vouchers are linked to baskets via a Many-to-Many relationship [src/oscar/apps/basket/abstract_models.py:72-74]().
*   **Validation**: When a code is entered via `BasketVoucherForm`, the system checks voucher availability and expiration [src/oscar/apps/basket/forms.py:196-203]().
*   **Signals**: Adding or removing a voucher triggers `voucher_addition` or `voucher_removal` signals [src/oscar/apps/basket/views.py:14]().
*   **Application**: Once attached to the basket, the `Applicator` includes the voucher's linked `ConditionalOffer` in the discount pipeline [src/oscar/apps/offer/applicator.py:14-31]().

Sources: [src/oscar/apps/basket/abstract_models.py:72-74](), [src/oscar/apps/basket/views.py:410-444]()

## Saved Baskets

Oscar supports "Save for Later" functionality.
*   **SavedBasketManager**: Used to retrieve baskets with the `SAVED` status [src/oscar/apps/basket/abstract_models.py:91]().
*   **Moving Lines**: The `BasketView` handles moving lines between the active `OPEN` basket and the `SAVED` basket [src/oscar/apps/basket/views.py:171-180]().
*   **Validation**: When moving an item back to the active basket, availability is re-validated via `SavedLineForm` [src/oscar/apps/basket/forms.py:175-193]().

Sources: [src/oscar/apps/basket/abstract_models.py:89-91](), [src/oscar/apps/basket/views.py:125-140](), [src/oscar/apps/basket/forms.py:161-193]()

## Technical Data Flow

The following diagram associates code entities with the basket update process.

```mermaid
sequenceDiagram
    participant V as BasketView
    participant F as BasketLineFormSet
    participant B as Basket (Model)
    participant A as Applicator
    participant M as BasketMessageGenerator

    V->>F: is_valid()
    V->>F: save()
    F->>B: updates line quantities
    V->>B: reset_offer_applications()
    V->>A: apply(basket, user, request)
    A->>B: records OfferApplications
    V->>M: apply_messages(request, offers_before)
    M->>V: returns offer_gained / offer_lost messages
```

Sources: [src/oscar/apps/basket/views.py:156-205](), [src/oscar/apps/basket/utils.py:17-77]()

---

# Page: Checkout Process

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_configure_surcharges.rst](docs/source/howto/how_to_configure_surcharges.rst)
- [src/oscar/apps/address/forms.py](src/oscar/apps/address/forms.py)
- [src/oscar/apps/checkout/applicator.py](src/oscar/apps/checkout/applicator.py)
- [src/oscar/apps/checkout/calculators.py](src/oscar/apps/checkout/calculators.py)
- [src/oscar/apps/checkout/forms.py](src/oscar/apps/checkout/forms.py)
- [src/oscar/apps/checkout/mixins.py](src/oscar/apps/checkout/mixins.py)
- [src/oscar/apps/checkout/session.py](src/oscar/apps/checkout/session.py)
- [src/oscar/apps/checkout/surcharges.py](src/oscar/apps/checkout/surcharges.py)
- [src/oscar/apps/checkout/utils.py](src/oscar/apps/checkout/utils.py)
- [src/oscar/apps/checkout/views.py](src/oscar/apps/checkout/views.py)
- [src/oscar/apps/dashboard/orders/forms.py](src/oscar/apps/dashboard/orders/forms.py)
- [src/oscar/apps/dashboard/reports/forms.py](src/oscar/apps/dashboard/reports/forms.py)
- [src/oscar/apps/order/migrations/0019_order_analytics_tracked.py](src/oscar/apps/order/migrations/0019_order_analytics_tracked.py)
- [src/oscar/apps/order/migrations/0020_alter_order_analytics_tracked.py](src/oscar/apps/order/migrations/0020_alter_order_analytics_tracked.py)
- [src/oscar/apps/payment/forms.py](src/oscar/apps/payment/forms.py)
- [src/oscar/templates/oscar/basket/basket.html](src/oscar/templates/oscar/basket/basket.html)
- [src/oscar/templates/oscar/basket/partials/basket_quick.html](src/oscar/templates/oscar/basket/partials/basket_quick.html)
- [src/oscar/templates/oscar/catalogue/partials/gallery.html](src/oscar/templates/oscar/catalogue/partials/gallery.html)
- [src/oscar/templates/oscar/catalogue/partials/product.html](src/oscar/templates/oscar/catalogue/partials/product.html)
- [src/oscar/templates/oscar/catalogue/reviews/review_product.html](src/oscar/templates/oscar/catalogue/reviews/review_product.html)
- [src/oscar/templates/oscar/checkout/checkout.html](src/oscar/templates/oscar/checkout/checkout.html)
- [src/oscar/templates/oscar/checkout/thank_you.html](src/oscar/templates/oscar/checkout/thank_you.html)
- [src/oscar/templates/oscar/dashboard/catalogue/product_row_image.html](src/oscar/templates/oscar/dashboard/catalogue/product_row_image.html)
- [src/oscar/templates/oscar/order/partials/basket_totals.html](src/oscar/templates/oscar/order/partials/basket_totals.html)
- [tests/functional/checkout/test_customer_checkout.py](tests/functional/checkout/test_customer_checkout.py)
- [tests/functional/checkout/test_guest_checkout.py](tests/functional/checkout/test_guest_checkout.py)
- [tests/integration/checkout/test_mixins.py](tests/integration/checkout/test_mixins.py)
- [tests/integration/checkout/test_session.py](tests/integration/checkout/test_session.py)
- [tests/integration/checkout/test_surcharges.py](tests/integration/checkout/test_surcharges.py)
- [tests/integration/checkout/test_views.py](tests/integration/checkout/test_views.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/checkout/__init__.py](tests/unit/checkout/__init__.py)
- [tests/unit/checkout/test_checkout_session_data.py](tests/unit/checkout/test_checkout_session_data.py)

</details>



The checkout process in Django Oscar is the sequence of steps that converts a customer's basket into a confirmed order. This process is managed by a series of views that capture shipping details, shipping methods, and payment information before delegating the final order creation to the `OrderCreator` utility.

## Overview of the Checkout Process

The checkout flow is a multi-step wizard governed by pre-conditions and skip-conditions to ensure data integrity at each stage.

```mermaid
graph TD
    B["Basket"] --> C["checkout:index (Gateway)"]
    C --> D["checkout:shipping-address"]
    D --> E["checkout:shipping-method"]
    E --> F["checkout:payment-method (Optional)"]
    F --> G["checkout:payment-details"]
    G --> H["checkout:preview"]
    H --> I["OrderPlacementMixin.place_order()"]
    I --> J["checkout:thank-you"]
    
    subgraph "Logic & Session Management"
    C1["CheckoutSessionMixin"]
    C2["CheckoutSessionData"]
    C3["OrderPlacementMixin"]
    end
    
    C & D & E & F & G & H --> C1
    C1 --> C2
    H --> C3
```

Sources: [src/oscar/apps/checkout/views.py:38-103](), [src/oscar/apps/checkout/session.py:23-48](), [src/oscar/apps/checkout/mixins.py:27-32]()

## Core Components

### CheckoutSessionMixin
All checkout views inherit from `CheckoutSessionMixin`. This mixin provides the infrastructure for:
- **Pre-conditions**: Methods that must return `True` (or not raise an exception) for a view to be accessible (e.g., `check_basket_is_not_empty`). [src/oscar/apps/checkout/session.py:107-112]()
- **Skip-conditions**: Methods that determine if a step should be bypassed (e.g., skipping shipping address for digital goods). [src/oscar/apps/checkout/session.py:134-135]()
- **Session Data**: Access to `CheckoutSessionData`, which wraps the Django session to store checkout-specific state. [src/oscar/apps/checkout/session.py:52]()

### CheckoutSessionData
This class provides a clean API for getting and setting checkout information in the session, such as:
- Guest email addresses. [src/oscar/apps/checkout/views.py:71]()
- Selected shipping address IDs or raw address fields. [src/oscar/apps/checkout/views.py:137]()
- Selected shipping method codes. [src/oscar/apps/checkout/session.py:153]()

Sources: [src/oscar/apps/checkout/session.py:23-68](), [src/oscar/apps/checkout/utils.py]()

## Checkout Steps in Detail

### 1. The Gateway (IndexView)
The `IndexView` acts as the entry point. If a user is authenticated, they are redirected to the shipping address stage. Anonymous users are presented with the `GatewayForm`, allowing them to:
- Log in.
- Register for a new account.
- Proceed as a guest (if `OSCAR_ALLOW_ANON_CHECKOUT` is `True`).

Sources: [src/oscar/apps/checkout/views.py:38-57](), [src/oscar/apps/checkout/forms.py:58-74]()

### 2. Shipping Address
The `ShippingAddressView` manages where the order will be sent.
- **Authenticated Users**: Can choose from existing `UserAddress` records or enter a new one. [src/oscar/apps/checkout/views.py:154-157]()
- **Validation**: Only countries where `is_shipping_country` is `True` are shown in the `ShippingAddressForm`. [src/oscar/apps/checkout/forms.py:22-29]()

### 3. Shipping Method
The `ShippingMethodView` uses a `Repository` class (from `oscar.apps.shipping.repository`) to determine available shipping methods for the current basket and address.
- Methods are displayed via `ShippingMethodForm`. [src/oscar/apps/checkout/forms.py:49-56]()
- If only one method is available, it can be automatically selected.

### 4. Payment and Order Placement
Payment is typically handled in `PaymentDetailsView`. Oscar does not provide a default payment gateway integration but provides the `OrderPlacementMixin` to facilitate the process.

| Method | Purpose |
| :--- | :--- |
| `handle_payment` | Overridden to interface with a payment provider (Stripe, PayPal, etc). [src/oscar/apps/checkout/mixins.py:49-60]() |
| `add_payment_source` | Records a `Source` (e.g., Credit Card) to be linked to the order. [src/oscar/apps/checkout/mixins.py:62-68]() |
| `place_order` | The core method that coordinates `OrderCreator` to save the `Order` and `Line` models. [src/oscar/apps/checkout/mixins.py:125-177]() |

Sources: [src/oscar/apps/checkout/mixins.py:27-177](), [src/oscar/apps/checkout/views.py:22-26]()

## Surcharges
Surcharges (like small order fees) are applied during checkout via the `SurchargeApplicator`.
- The `OrderTotalCalculator` includes surcharges when calculating the final `order_total`. [src/oscar/apps/checkout/session.py:16]()
- Surcharges are persisted as `Surcharge` models linked to the `Order`. [src/oscar/apps/checkout/mixins.py:173]()

Sources: [src/oscar/apps/checkout/applicator.py](), [src/oscar/apps/checkout/calculators.py]()

## Data Flow: From Basket to Order

The transition from a session-based basket to a database-persisted order is handled by the `OrderCreator`.

```mermaid
sequenceDiagram
    participant V as CheckoutView
    participant M as OrderPlacementMixin
    participant UC as OrderCreator
    participant DB as Database (Order/Line)

    V->>M: handle_order_placement(...)
    M->>M: create_shipping_address()
    M->>UC: place_order(basket, total, ...)
    UC->>DB: Save Order
    UC->>DB: Save Order Lines
    UC->>DB: Save Surcharges
    M->>M: save_payment_details(order)
    M->>V: return redirect(thank-you)
```

Sources: [src/oscar/apps/checkout/mixins.py:90-123](), [src/oscar/apps/checkout/mixins.py:162-175]()

## Guest Checkout
Guest checkout is enabled via the `OSCAR_ALLOW_ANON_CHECKOUT` setting. 
- If enabled, the `GatewayForm` allows users to provide just an email. [src/oscar/apps/checkout/forms.py:106-107]()
- The email is stored in the session via `self.checkout_session.set_guest_email(email)`. [src/oscar/apps/checkout/views.py:71]()
- When the order is placed, this email is saved to the `Order.guest_email` field. [tests/functional/checkout/test_guest_checkout.py:189-194]()

Sources: [src/oscar/apps/checkout/views.py:68-78](), [tests/functional/checkout/test_guest_checkout.py:59]()

---

# Page: Order Processing

# Order Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/order/utils.py](src/oscar/apps/order/utils.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/apps/shipping/methods.py](src/oscar/apps/shipping/methods.py)
- [src/oscar/apps/voucher/receivers.py](src/oscar/apps/voucher/receivers.py)
- [src/oscar/core/utils.py](src/oscar/core/utils.py)
- [tests/integration/basket/test_total.py](tests/integration/basket/test_total.py)
- [tests/integration/order/test_creator.py](tests/integration/order/test_creator.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)

</details>



The Order Processing system in Django Oscar provides the foundation for managing orders after they have been placed. This includes handling order statuses, processing shipping and payment events, managing stock allocations, and tracking order changes. For information about the checkout process itself, see [Checkout Process](#5.2).

## Overview of Order Processing

Order processing in Oscar is built around the concept of events that occur after an order is placed. These events drive the order lifecycle and trigger state changes. The primary types of events are:

- **Shipping events**: Changes in the fulfillment status of order items (shipped, delivered, returned, etc.).
- **Payment events**: Financial transactions associated with an order (authorized, debited, refunded, etc.).
- **Communication events**: Interactions with the customer (order confirmations, dispatch notifications, etc.).

The core utility for placing an order is the `OrderCreator` class [src/oscar/apps/order/utils.py:39-42](), which converts a basket into an `Order` model [src/oscar/apps/order/utils.py:132-185]().

```mermaid
flowchart TD
    subgraph "Order Processing System"
        Order["Order"]
        Line["Order Line"]
        
        ShippingEvent["Shipping Event"]
        PaymentEvent["Payment Event"]
        CommsEvent["Communication Event"]
        
        EventHandler["EventHandler"]
        
        EventHandler -->|"handle_shipping_event()"| ShippingEvent
        EventHandler -->|"handle_payment_event()"| PaymentEvent
        EventHandler -->|"handle_order_status_change()"| Order
        
        ShippingEvent -->|"updates"| Line
        PaymentEvent -->|"updates"| Line
        CommsEvent -->|"updates"| Order
        
        Line -->|"belongs to"| Order
    end
```

Sources: [src/oscar/apps/order/abstract_models.py:29-32](), [src/oscar/apps/order/utils.py:39-42]()

## Order and Line Models

The order model represents a customer's completed order. Once an order is placed, it should not be modified; any adjustments should be tracked through events. For details, see [Order Models](#6.1).

### Key Order Model Attributes

- **Order number**: Unique identifier, often generated from the basket ID [src/oscar/apps/order/utils.py:32-36]().
- **User** (optional): The user who placed the order; can be null for guest checkout [src/oscar/apps/order/abstract_models.py:53-60]().
- **Billing address** and **Shipping address**: Delivery and payment addresses [src/oscar/apps/order/abstract_models.py:63-69](), [src/oscar/apps/order/abstract_models.py:97-103]().
- **Currency** and **Total amounts**: Financial information about the order [src/oscar/apps/order/abstract_models.py:74-82]().
- **Status**: Current status of the order [src/oscar/apps/order/abstract_models.py:110-110]().

```mermaid
classDiagram
    class AbstractOrder {
        +number: CharField
        +user: ForeignKey
        +billing_address: ForeignKey
        +shipping_address: ForeignKey
        +currency: CharField
        +total_incl_tax: DecimalField
        +total_excl_tax: DecimalField
        +status: CharField
        +date_placed: DateTimeField
        +set_status(new_status)
        +available_statuses()
    }
    
    class AbstractLine {
        +order: ForeignKey
        +product: ForeignKey
        +stockrecord: ForeignKey
        +partner: ForeignKey
        +quantity: PositiveIntegerField
        +status: CharField
        +num_allocated: PositiveIntegerField
        +set_status(new_status)
        +available_statuses()
    }
    
    AbstractOrder "1" --> "*" AbstractLine: has
```

Sources: [src/oscar/apps/order/abstract_models.py:29-114](), [src/oscar/apps/order/models.py:12-66]()

### Order Status Pipeline

Orders follow a status pipeline defined in `OSCAR_ORDER_STATUS_PIPELINE` [src/oscar/apps/order/abstract_models.py:122-122](). This configuration determines which transitions are valid via `available_statuses()` [src/oscar/apps/order/abstract_models.py:137-141]().

### Status Cascading

When an order's status changes, automatic cascading to line statuses can be configured via `OSCAR_ORDER_STATUS_CASCADE` [src/oscar/apps/order/abstract_models.py:128-128](). For example, setting an order to "Shipped" can trigger all lines to update to "Shipped" if they are in a valid state [src/oscar/apps/order/abstract_models.py:168-174](). For details, see [Order Status Management](#6.2).

Sources: [src/oscar/apps/order/abstract_models.py:119-129](), [tests/integration/order/test_models.py:53-66]()

## Event Handling

Events track fulfillment and financial progress. For details, see [Shipping and Payment Events](#6.3).

### Shipping and Payment Events

- **Shipping Events**: Track physical movement of goods using `ShippingEvent` [src/oscar/apps/order/models.py:84-89]() and `ShippingEventType` [src/oscar/apps/order/models.py:100-105]().
- **Payment Events**: Track financial status using `PaymentEvent` [src/oscar/apps/order/models.py:108-113]().

### Stock Allocation and Management

Oscar uses a two-stage stock management process:
1. **Allocation**: When an order is placed, stock is reserved in the `StockRecord` via `num_allocated` [src/oscar/apps/partner/abstract_models.py:141-141]().
2. **Consumption**: When a shipping event occurs, the allocation is "consumed", reducing both `num_in_stock` and `num_allocated` [src/oscar/apps/partner/abstract_models.py:214-220]().

```mermaid
flowchart TD
    subgraph "Stock Lifecycle"
        OrderPlaced["Order Placed"]
        Allocate["allocate(qty): num_allocated + qty"]
        Ship["consume_allocation(qty)"]
        Reduce["num_in_stock - qty & num_allocated - qty"]
        Cancel["cancel_allocation(qty)"]
        Restore["num_allocated - qty"]

        OrderPlaced --> Allocate
        Allocate --> Ship
        Ship --> Reduce
        Allocate --> Cancel
        Cancel --> Restore
    end
```

Sources: [src/oscar/apps/partner/abstract_models.py:191-236](), [tests/integration/order/test_models.py:169-195]()

## Signals and Notifications

The system emits signals to allow for decoupled logic like sending emails or updating external ERPs:
- `order_placed`: Triggered after `OrderCreator.place_order` finishes [src/oscar/apps/order/utils.py:128-128]().
- `order_status_changed`: Triggered when `set_status` is called on an Order [src/oscar/apps/order/abstract_models.py:177-182]().
- `order_line_status_changed`: Triggered when an individual line status changes [src/oscar/apps/order/abstract_models.py:17-17]().

Sources: [src/oscar/apps/order/utils.py:9-9](), [src/oscar/apps/order/abstract_models.py:17-17]()

---

# Page: Order Models

# Order Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/oscar/apps/address/abstract_models.py](src/oscar/apps/address/abstract_models.py)
- [src/oscar/apps/address/admin.py](src/oscar/apps/address/admin.py)
- [src/oscar/apps/address/migrations/0007_useraddress_code.py](src/oscar/apps/address/migrations/0007_useraddress_code.py)
- [src/oscar/apps/catalogue/models.py](src/oscar/apps/catalogue/models.py)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/admin.py](src/oscar/apps/order/admin.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py](src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/order/utils.py](src/oscar/apps/order/utils.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/partner/migrations/0007_partneraddress_code.py](src/oscar/apps/partner/migrations/0007_partneraddress_code.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/apps/shipping/methods.py](src/oscar/apps/shipping/methods.py)
- [src/oscar/apps/voucher/receivers.py](src/oscar/apps/voucher/receivers.py)
- [src/oscar/core/utils.py](src/oscar/core/utils.py)
- [tests/integration/address/test_models.py](tests/integration/address/test_models.py)
- [tests/integration/basket/test_total.py](tests/integration/basket/test_total.py)
- [tests/integration/order/test_creator.py](tests/integration/order/test_creator.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)

</details>



## Purpose and Scope

This document details the data models within the `order` app of Django Oscar and the utility classes responsible for order creation. These models represent a finalized customer transaction, persisting state from the basket and checkout process for fulfillment and reporting.

## Order Creation Flow

The conversion of a `Basket` into an `Order` is handled by the `OrderCreator` utility. This process is typically invoked at the end of the checkout flow.

### OrderCreator Utility

The `OrderCreator` class ([src/oscar/apps/order/utils.py:39-42]()) is responsible for orchestrating the persistence of an order and its related entities within a database transaction ([src/oscar/apps/order/utils.py:76-76]()).

**Key Function: `place_order`**
The `place_order` method ([src/oscar/apps/order/utils.py:44-130]()) performs the following steps:
1.  **Validation**: Ensures the basket is not empty ([src/oscar/apps/order/utils.py:63-64]()) and the order number is unique ([src/oscar/apps/order/utils.py:71-74]()).
2.  **Order Persistence**: Calls `create_order_model` to save the primary `Order` record ([src/oscar/apps/order/utils.py:79-91]()).
3.  **Voucher & Offer Processing**: 
    *   Checks voucher activity and availability to the user ([src/oscar/apps/order/utils.py:92-98]()).
    *   Applies deferred benefits for offers ([src/oscar/apps/order/utils.py:101-106]()).
    *   Records `OrderDiscount` records for each application ([src/oscar/apps/order/utils.py:117-118]()).
4.  **Line Persistence**: Iterates through basket lines to create `Line` and `LineAttribute` records ([src/oscar/apps/order/utils.py:123-124]()).
5.  **Stock Management**: Updates stock records (allocations) via `update_stock_records` ([src/oscar/apps/order/utils.py:125-125]()).
6.  **Signals**: Dispatches the `order_placed` signal ([src/oscar/apps/order/utils.py:128-128]()).

### Order Number Generation

Order numbers are generated by `OrderNumberGenerator.order_number(basket)` ([src/oscar/apps/order/utils.py:24-37]()). By default, this returns a number based on the basket ID (e.g., `100000 + basket.id`).

Sources: [src/oscar/apps/order/utils.py:24-130](), [tests/integration/order/test_creator.py:53-122]().

## Core Data Models

### Order

The `Order` model ([src/oscar/apps/order/abstract_models.py:29-32]()) is the central entity. Unlike the `Basket`, which is transient, the `Order` is a permanent record of a sale.

| Field | Description | Source |
|---|---|---|
| `number` | Unique identifier for the order. | [:34-36]() |
| `site` | The Django site where the order was placed. | [:39-41]() |
| `basket` | FK to the source `Basket` (nullable if basket is deleted). | [:43-49]() |
| `user` | FK to the `User` (nullable for guest checkouts). | [:53-60]() |
| `billing_address` | FK to `BillingAddress`. | [:63-69]() |
| `shipping_address` | FK to `ShippingAddress`. | [:97-103]() |
| `total_incl_tax` | Total order price including tax and shipping. | [:77-79]() |
| `shipping_incl_tax` | Total shipping charges including tax. | [:85-87]() |
| `status` | Current state in the `OSCAR_ORDER_STATUS_PIPELINE`. | [:110-110]() |

Sources: [src/oscar/apps/order/abstract_models.py:29-114]().

### Line

The `Line` model ([src/oscar/apps/order/abstract_models.py:511-514]()) represents a specific product and quantity within an order. It mirrors the `BasketLine` but persists pricing and tax information as it was at the moment of purchase.

*   **Stock Allocation**: The `num_allocated` field ([src/oscar/apps/order/abstract_models.py:614-614]()) tracks items reserved in stock but not yet shipped. 
*   **Status Management**: Lines can have their own statuses, independent of the order, to support partial fulfillment ([src/oscar/apps/order/abstract_models.py:597-597]()).

Sources: [src/oscar/apps/order/abstract_models.py:511-620](), [tests/integration/order/test_models.py:153-206]().

### Shipping and Billing Addresses

Oscar distinguishes between user-saved addresses and order-specific addresses. `ShippingAddress` ([src/oscar/apps/order/abstract_models.py:1347]()) and `BillingAddress` ([src/oscar/apps/order/abstract_models.py:1444]()) inherit from `AbstractAddress`.

*   **Persistence**: When an order is created, address data is copied from the user's profile or checkout form into these models. This ensures that if a user later updates their profile address, the historical record of where the order was sent remains unchanged.
*   **Hashing**: Addresses include a `hash` field ([src/oscar/apps/address/abstract_models.py:257-257]()) to identify identical addresses and prevent duplicate storage in some contexts.

Sources: [src/oscar/apps/address/abstract_models.py:15-257](), [src/oscar/apps/order/abstract_models.py:1347-1452]().

### OrderDiscount and Surcharge

*   **OrderDiscount**: Records the application of a `ConditionalOffer` or `Voucher` ([src/oscar/apps/order/abstract_models.py:1455-1458]()). It stores the `offer_name` and `voucher_code` as strings to ensure the record remains valid even if the underlying Offer/Voucher is deleted ([src/oscar/apps/order/abstract_models.py:1480-1488]()).
*   **Surcharge**: Represents additional fees (e.g., credit card surcharges) applied at checkout ([src/oscar/apps/order/abstract_models.py:1554-1557]()). These are created by `OrderCreator.create_order_model` if `surcharges` are passed in the `kwargs` ([src/oscar/apps/order/utils.py:174-183]()).

Sources: [src/oscar/apps/order/abstract_models.py:1455-1579](), [src/oscar/apps/order/utils.py:174-183]().

## Data Flow: Basket to Order

The following diagram illustrates how `OrderCreator` maps entities from the `basket` and `checkout` domains into the `order` domain.

```mermaid
graph TD
    subgraph "Checkout / Basket Space"
        B["Basket"]
        BL["Basket Line"]
        SM["Shipping Method"]
        SC["Surcharges"]
        V["Voucher"]
    end

    subgraph "OrderCreator.place_order()"
        OC["OrderCreator"]
    end

    subgraph "Order Model Space"
        ORD["Order"]
        LIN["Line"]
        OD["OrderDiscount"]
        SUR["Surcharge"]
        SA["ShippingAddress"]
        BA["BillingAddress"]
    end

    B --> OC
    SM --> OC
    SC --> OC
    V --> OC
    
    OC -- "create_order_model()" --> ORD
    OC -- "create_line_models()" --> LIN
    OC -- "create_discount_model()" --> OD
    OC -- "Surcharge.objects.create()" --> SUR
    OC -- "Populated from Checkout Form" --> SA
    OC -- "Populated from Checkout Form" --> BA

    ORD --> LIN
    ORD --> OD
    ORD --> SUR
```

Sources: [src/oscar/apps/order/utils.py:39-185]().

## Entity Relationships

The relationship between the core order entities is defined by foreign keys centered around the `Order` model.

```mermaid
classDiagram
    class Order {
        +String number
        +Decimal total_incl_tax
        +String status
        +set_status(new_status)
    }
    class Line {
        +Integer quantity
        +Decimal line_price_incl_tax
        +consume_allocation()
    }
    class OrderDiscount {
        +String offer_name
        +Decimal amount
    }
    class Surcharge {
        +String name
        +Decimal incl_tax
    }
    class ShippingAddress {
        +String line1
        +String postcode
    }
    class OrderStatusChange {
        +String old_status
        +String new_status
    }

    Order "1" *-- "many" Line : contains
    Order "1" *-- "many" OrderDiscount : has
    Order "1" *-- "many" Surcharge : has
    Order "1" *-- "many" OrderStatusChange : tracks
    Order "1" -- "0..1" ShippingAddress : ships to
```

Sources: [src/oscar/apps/order/abstract_models.py:29-1579]().

## Stock Management Integration

When an order is placed, `OrderCreator.update_stock_records(line)` is called ([src/oscar/apps/order/utils.py:125]()).

1.  **Allocation**: It triggers `stockrecord.allocate(quantity)` ([src/oscar/apps/partner/abstract_models.py:191-205]()).
2.  **Logic**: This increments `num_allocated` on the `StockRecord` ([src/oscar/apps/partner/abstract_models.py:202]()).
3.  **Fulfillment**: Later, when the order is shipped, `line.consume_allocation()` is called, which reduces both `num_allocated` and `num_in_stock` ([src/oscar/apps/order/abstract_models.py:882-901]()).

Sources: [src/oscar/apps/order/utils.py:125-125](), [src/oscar/apps/partner/abstract_models.py:190-229](), [src/oscar/apps/order/abstract_models.py:882-929]().

---

# Page: Order Status Management

# Order Status Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/customer/apps.py](src/oscar/apps/customer/apps.py)
- [src/oscar/apps/customer/forms.py](src/oscar/apps/customer/forms.py)
- [src/oscar/apps/customer/mixins.py](src/oscar/apps/customer/mixins.py)
- [src/oscar/apps/customer/views.py](src/oscar/apps/customer/views.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/order/migrations/0016_line_allocation_cancelled_line_num_allocated.py](src/oscar/apps/order/migrations/0016_line_allocation_cancelled_line_num_allocated.py)
- [src/oscar/apps/order/mixins.py](src/oscar/apps/order/mixins.py)
- [src/oscar/apps/order/processing.py](src/oscar/apps/order/processing.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [src/oscar/templates/oscar/customer/anon_order_form.html](src/oscar/templates/oscar/customer/anon_order_form.html)
- [tests/functional/customer/test_order_status.py](tests/functional/customer/test_order_status.py)
- [tests/integration/order/test_event_handler.py](tests/integration/order/test_event_handler.py)

</details>



This page explains how order statuses are managed in Django Oscar. The system uses a state-machine approach governed by settings-defined pipelines, enabling strict control over order and line item lifecycles.

## Overview

Order status management in Oscar is built around three core concepts:
1.  **Pipelines**: Dictionaries defining valid states and allowed transitions.
2.  **Cascades**: Automated propagation of status changes from an Order to its Lines.
3.  **Events**: Audit trails and triggers for business logic (Shipping, Payment, and Communication events).

Sources: [docs/source/ref/settings.rst:167-185](), [src/oscar/apps/order/processing.py:8-14]()

## Configuration and Pipelines

The order workflow is defined in `settings.py`. Oscar distinguishes between the status of the entire `Order` and the status of individual `Line` items.

### Key Settings

| Setting | Description |
| :--- | :--- |
| `OSCAR_INITIAL_ORDER_STATUS` | The status assigned to a new `Order` upon submission. |
| `OSCAR_INITIAL_LINE_STATUS` | The status assigned to new `Line` items. |
| `OSCAR_ORDER_STATUS_PIPELINE` | A dict defining allowed transitions for an `Order`. |
| `OSCAR_LINE_STATUS_PIPELINE` | A dict defining allowed transitions for a `Line`. |
| `OSCAR_ORDER_STATUS_CASCADE` | A mapping for automatic line status updates based on order status changes. |

Sources: [docs/source/ref/settings.rst:155-212](), [src/oscar/defaults.py:179-186]()

### Pipeline Logic Diagram

This diagram shows how the `OSCAR_ORDER_STATUS_PIPELINE` setting maps to the `Order` model's state transitions.

```mermaid
graph TD
    subgraph "Natural Language Workflow"
        Start("Customer places order")
        Process("Warehouse picks items")
        Ship("Carrier picks up")
        Cancel("Customer changes mind")
    end

    subgraph "Code Entity Space (Order Model)"
        Pending["'Pending' (Initial)"]
        BeingProcessed["'Being processed'"]
        Shipped["'Shipped'"]
        Cancelled["'Cancelled'"]

        Pending -- "transition" --> BeingProcessed
        Pending -- "transition" --> Cancelled
        BeingProcessed -- "transition" --> Shipped
    end

    Start -.-> Pending
    Process -.-> BeingProcessed
    Ship -.-> Shipped
    Cancel -.-> Cancelled
```

Sources: [docs/source/ref/settings.rst:177-185](), [src/oscar/defaults.py:155-160]()

## The EventHandler

The `EventHandler` class in `oscar.apps.order.processing` is the primary interface for advancing orders through the pipeline. It encapsulates validation and the creation of related event records.

### Core Functions

*   **`handle_order_status_change(order, new_status, note_msg)`**: The standard way to update an order's status. It calls `order.set_status(new_status)` and can record an optional `OrderNote`. [src/oscar/apps/order/processing.py:62-73]()
*   **`handle_shipping_event(order, event_type, lines, line_quantities)`**: Manages the movement of goods. This is the typical entry point for fulfillment logic. [src/oscar/apps/order/processing.py:23-42]()
*   **`handle_payment_event(order, event_type, amount, lines, line_quantities)`**: Records financial transactions (e.g., settling a pre-authorization). [src/oscar/apps/order/processing.py:44-60]()

Sources: [src/oscar/apps/order/processing.py:8-73](), [docs/source/howto/how_to_set_up_order_processing.rst:53-70]()

### Event Processing Flow

This diagram illustrates how the `EventHandler` interacts with models to process a shipping event.

```mermaid
sequenceDiagram
    participant Admin as Dashboard/Cron
    participant EH as EventHandler
    participant Order as Order Model
    participant Line as Line Model
    participant Stock as StockRecord

    Admin->>EH: handle_shipping_event(order, event_type, lines, qtys)
    EH->>EH: validate_shipping_event()
    loop For each Line
        EH->>Line: is_shipping_event_permitted(event_type, qty)
    end
    EH->>EH: create_shipping_event()
    EH->>EH: consume_stock_allocations(order, lines, qtys)
    EH->>Stock: Reduce num_allocated & num_in_stock
    EH->>Order: handle_order_status_change(order, 'Shipped')
```

Sources: [src/oscar/apps/order/processing.py:23-42](), [src/oscar/apps/order/processing.py:78-98](), [tests/integration/order/test_event_handler.py:100-129]()

## Status Cascading

The `OSCAR_ORDER_STATUS_CASCADE` setting allows developers to define "side effects" for order status changes. When an order transitions to a specific status, all lines within that order are automatically updated to a corresponding line status.

**Important**: Cascade updates bypass the restrictions defined in `OSCAR_LINE_STATUS_PIPELINE`.

Example configuration:
```python
OSCAR_ORDER_STATUS_CASCADE = {
    'Being processed': 'In progress',
    'Cancelled': 'Cancelled'
}
```
In this scenario, setting an Order to 'Being processed' forces every `Line` in that order to 'In progress'.

Sources: [docs/source/ref/settings.rst:187-205]()

## Customizing the Workflow

To implement a custom fulfillment process, developers typically follow these steps:

1.  **Define Pipeline**: Populate `OSCAR_ORDER_STATUS_PIPELINE` and `OSCAR_LINE_STATUS_PIPELINE` in settings. [docs/source/ref/settings.rst:167-185]()
2.  **Fork the Order App**: Create a local version of the `order` app to customize `processing.py`.
3.  **Override EventHandler**: Subclass `EventHandler` to add custom logic (e.g., calling a 3rd party shipping API or sending custom notifications). [docs/source/howto/how_to_set_up_order_processing.rst:75-85]()
4.  **Update Dashboard**: Customize dashboard views to trigger these events via the UI. [docs/source/howto/how_to_set_up_order_processing.rst:78-85]()

### Example: Stock Allocation Check
The `EventHandler` includes a helper `are_stock_allocations_available` which checks if the `StockRecord` for a line has sufficient `num_allocated` before proceeding with a shipping event.

Sources: [src/oscar/apps/order/processing.py:187-200](), [tests/integration/order/test_event_handler.py:64-84]()

## Dashboard Integration

The Dashboard (specifically the `order` sub-app) provides the administrative interface for these transitions. Staff users can search for orders and use the order detail view to trigger events handled by the `EventHandler`.

For marketplace scenarios, Oscar supports a **permission-based dashboard**. If a user is linked to a `Partner`, they can only see and process orders that contain lines fulfilled by that specific partner.

Sources: [docs/source/ref/apps/dashboard.rst:12-40](), [src/oscar/apps/dashboard/partners/views.py:91-126]()

---

# Page: Shipping and Payment Events

# Shipping and Payment Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_integrate_payment.rst](docs/source/howto/how_to_integrate_payment.rst)
- [docs/source/releases/v0.5.2.rst](docs/source/releases/v0.5.2.rst)
- [docs/source/releases/v0.7.1.rst](docs/source/releases/v0.7.1.rst)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0016_line_allocation_cancelled_line_num_allocated.py](src/oscar/apps/order/migrations/0016_line_allocation_cancelled_line_num_allocated.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/mixins.py](src/oscar/apps/order/mixins.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/order/processing.py](src/oscar/apps/order/processing.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [tests/integration/order/test_event_handler.py](tests/integration/order/test_event_handler.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)

</details>



## Purpose and Scope

This document describes Django Oscar's event tracking system for order processing, specifically focusing on shipping and payment events. These events provide a flexible mechanism for tracking the lifecycle of an order, from placed to fulfilled, with detailed tracking of both shipping status changes and payment transactions.

For information about general order status management and pipelines, see [Order Status Management](#6.2). For details about order data models, see [Order Models](#6.1).

## Overview

Django Oscar models order processing through events. There are two primary event types covered in this document:

1.  **Shipping events** - Track changes in the location or fulfillment status of order items (e.g., when items are shipped, returned, or canceled).
2.  **Payment events** - Track financial transactions related to an order (e.g., authorization, payment, refund).

These events form the backbone of Django Oscar's order processing pipeline, enabling detailed tracking of both physical product movement and financial transactions.

```mermaid
graph TD
    subgraph "Order Processing System"
        Order["Order"]
        Line["Line"]
        
        ShippingEvent["ShippingEvent"]
        ShippingEventType["ShippingEventType\n(e.g., Shipped, Returned)"]
        ShippingEventQuantity["ShippingEventQuantity"]
        
        PaymentEvent["PaymentEvent"]
        PaymentEventType["PaymentEventType\n(e.g., Authorize, Debit)"]
        PaymentEventQuantity["PaymentEventQuantity"]
        
        EventHandler["EventHandler"]
    end
    
    Order --> Line
    Line --> ShippingEventQuantity
    Line --> PaymentEventQuantity
    
    ShippingEvent --> ShippingEventType
    ShippingEvent --> ShippingEventQuantity
    
    PaymentEvent --> PaymentEventType
    PaymentEvent --> PaymentEventQuantity
    
    EventHandler --> ShippingEvent
    EventHandler --> PaymentEvent
```

Sources: [src/oscar/apps/order/abstract_models.py:29-32](), [src/oscar/apps/order/processing.py:8-14](), [src/oscar/apps/order/abstract_models.py:821-824](), [src/oscar/apps/order/abstract_models.py:935-938]()

## Event Models

### Shipping Events

Shipping events track the physical movement and status changes of items in an order. They allow recording various activities like shipping, delivery, return, or cancellation at the order line level.

```mermaid
classDiagram
    class AbstractOrder {
        +number: CharField
        +status: CharField
        +shipping_events: related_name
    }
    
    class AbstractLine {
        +product: Product
        +quantity: PositiveIntegerField
        +num_allocated: PositiveIntegerField
        +shipping_event_breakdown: property
        +is_shipping_event_permitted(event_type, quantity): boolean
    }
    
    class AbstractShippingEvent {
        +order: ForeignKey(Order)
        +event_type: ForeignKey(ShippingEventType)
        +date_created: DateTimeField
    }
    
    class AbstractShippingEventType {
        +name: CharField
        +code: CharField
    }
    
    class AbstractShippingEventQuantity {
        +event: ForeignKey(ShippingEvent)
        +line: ForeignKey(Line)
        +quantity: PositiveIntegerField
    }
    
    AbstractOrder "1" --> "*" AbstractLine : has
    AbstractOrder "1" --> "*" AbstractShippingEvent : has
    AbstractShippingEvent "1" --> "1" AbstractShippingEventType : has
    AbstractShippingEvent "1" --> "*" AbstractShippingEventQuantity : has
    AbstractLine "1" --> "*" AbstractShippingEventQuantity : has
```

Sources: [src/oscar/apps/order/abstract_models.py:821-831](), [src/oscar/apps/order/abstract_models.py:862-868](), [src/oscar/apps/order/abstract_models.py:875-881](), [src/oscar/apps/order/abstract_models.py:756-767]()

Key characteristics of shipping events:
*   Each shipping event relates to a specific order [src/oscar/apps/order/abstract_models.py:825-826]().
*   Each shipping event has a type (e.g., "Shipped", "Returned") [src/oscar/apps/order/abstract_models.py:827-828]().
*   Shipping events connect to order lines through the `ShippingEventQuantity` model, which records the quantity affected [src/oscar/apps/order/abstract_models.py:875-881]().
*   The system validates that shipping events make sense (e.g., you can't ship more items than were ordered) [src/oscar/apps/order/processing.py:78-98]().
*   Order lines have methods to check shipping status and validate shipping events [src/oscar/apps/order/abstract_models.py:756-767]().

### Payment Events

Payment events track financial transactions related to an order. They model activities like authorization, payment capture, and refunds.

```mermaid
classDiagram
    class AbstractOrder {
        +number: CharField
        +payment_events: related_name
    }
    
    class AbstractLine {
        +product: Product
        +quantity: PositiveIntegerField
        +payment_event_quantity(event_type): number
        +is_payment_event_permitted(event_type, quantity): boolean
    }
    
    class AbstractPaymentEvent {
        +order: ForeignKey(Order)
        +event_type: ForeignKey(PaymentEventType)
        +amount: DecimalField
        +reference: CharField
        +date_created: DateTimeField
    }
    
    class AbstractPaymentEventType {
        +name: CharField
        +code: CharField
    }
    
    class AbstractPaymentEventQuantity {
        +event: ForeignKey(PaymentEvent)
        +line: ForeignKey(Line)
        +quantity: PositiveIntegerField
    }
    
    AbstractOrder "1" --> "*" AbstractPaymentEvent : has
    AbstractPaymentEvent "1" --> "1" AbstractPaymentEventType : has
    AbstractPaymentEvent "1" --> "*" AbstractPaymentEventQuantity : has
    AbstractLine "1" --> "*" AbstractPaymentEventQuantity : has
```

Sources: [src/oscar/apps/order/abstract_models.py:935-950](), [src/oscar/apps/order/abstract_models.py:976-982](), [src/oscar/apps/order/abstract_models.py:989-995](), [src/oscar/apps/order/abstract_models.py:785-804]()

Key characteristics of payment events:
*   Each payment event relates to a specific order [src/oscar/apps/order/abstract_models.py:940-941]().
*   Payment events have a type (e.g., "Authorization", "Capture", "Refund") [src/oscar/apps/order/abstract_models.py:942-943]().
*   Payment events can apply to the entire order or to specific lines via `PaymentEventQuantity` [src/oscar/apps/order/abstract_models.py:989-995]().
*   The system validates payment events to ensure they're logical (e.g., you can't capture more than the line quantity) [src/oscar/apps/order/processing.py:100-112]().

## Event Handler

The `EventHandler` class is the primary interface for creating and managing shipping and payment events. It provides methods to validate and create events, ensuring data integrity throughout the order processing pipeline.

```mermaid
classDiagram
    class EventHandler {
        +handle_shipping_event(order, event_type, lines, line_quantities)
        +handle_payment_event(order, event_type, amount, lines, line_quantities)
        +validate_shipping_event(order, event_type, lines, line_quantities)
        +validate_payment_event(order, event_type, amount, lines, line_quantities)
        +have_lines_passed_shipping_event(order, lines, line_quantities, event_type)
        +calculate_payment_event_subtotal(event_type, lines, line_quantities)
        +consume_stock_allocations(order, lines, line_quantities)
    }
```

Sources: [src/oscar/apps/order/processing.py:8-182](), [src/oscar/apps/order/processing.py:202-230]()

### Handling Shipping Events

The `handle_shipping_event` method is the primary entry point for shipping events:

```python
def handle_shipping_event(self, order, event_type, lines, line_quantities, **kwargs):
    self.validate_shipping_event(
        order, event_type, lines, line_quantities, **kwargs
    )
    return self.create_shipping_event(
        order, event_type, lines, line_quantities, **kwargs
    )
```

When a shipping event is handled:
1.  The system validates the event is permitted via `validate_shipping_event` [src/oscar/apps/order/processing.py:78-98]().
2.  A new shipping event record is created [src/oscar/apps/order/processing.py:40-42]().
3.  Stock allocations may be updated (e.g., consuming allocations when items are shipped) [src/oscar/apps/order/processing.py:202-230]().

Sources: [src/oscar/apps/order/processing.py:23-42](), [tests/integration/order/test_event_handler.py:18-27]()

### Handling Payment Events

The `handle_payment_event` method manages payment events:

```python
def handle_payment_event(self, order, event_type, amount, lines=None, line_quantities=None, **kwargs):
    self.validate_payment_event(
        order, event_type, amount, lines, line_quantities, **kwargs
    )
    return self.create_payment_event(
        order, event_type, amount, lines, line_quantities, **kwargs
    )
```

Payment events are often triggered by shipping events (e.g., capturing payment when shipping) but can also be independent (e.g., refunds) [src/oscar/apps/order/processing.py:44-60]().

## Event Flow and Stock Management

Shipping events have a direct impact on stock allocation. When a shipping event occurs (like "Dispatched"), stock allocations are typically consumed, moving them from "Allocated" to "In Stock" deduction.

```mermaid
flowchart TD
    subgraph "Stock Management Lifecycle"
        OrderPlaced["Order Placed"] --> StockAllocated["Stock Allocated\n(StockRecord.allocate)"]
        StockAllocated --> ShippingEvent["Shipping Event\n(EventHandler.handle_shipping_event)"]
        ShippingEvent --> ConsumeAllocation["Consume Allocation\n(StockRecord.consume_allocation)"]
        StockAllocated --> CancelOrder["Cancel Order"]
        CancelOrder --> CancelAllocation["Cancel Allocation\n(StockRecord.cancel_allocation)"]
    end

    subgraph "Line Tracking"
        LineAlloc["Line.num_allocated"]
        LineAlloc --> |"Shipped"| LineConsume["Line.num_allocated decreased"]
    end
```

Sources: [src/oscar/apps/partner/abstract_models.py:191-227](), [src/oscar/apps/order/processing.py:202-230](), [src/oscar/apps/order/abstract_models.py:883-928]()

Key stock management methods:
*   `StockRecord.allocate(quantity)`: Increments `num_allocated` [src/oscar/apps/partner/abstract_models.py:191-209]().
*   `StockRecord.consume_allocation(quantity)`: Decrements both `num_in_stock` and `num_allocated` [src/oscar/apps/partner/abstract_models.py:211-227]().
*   `StockRecord.cancel_allocation(quantity)`: Decrements `num_allocated` without changing `num_in_stock` [src/oscar/apps/partner/abstract_models.py:229-242]().
*   `EventHandler.consume_stock_allocations(order, lines, line_quantities)`: High-level utility to trigger consumption across multiple lines [src/oscar/apps/order/processing.py:202-230]().

## Partial Fulfillment

Django Oscar natively supports partial fulfillment by allowing events to be associated with specific quantities of specific lines.

*   **Line-level tracking**: `ShippingEventQuantity` and `PaymentEventQuantity` store the exact quantity of a line affected by an event [src/oscar/apps/order/abstract_models.py:875-881](), [src/oscar/apps/order/abstract_models.py:989-995]().
*   **Validation**: The `EventHandler` checks that the requested quantity for an event does not exceed the remaining available quantity for that line [src/oscar/apps/order/processing.py:87-95]().
*   **History**: `Line.shipping_event_breakdown` provides a dictionary mapping event types to quantities for a specific line [src/oscar/apps/order/abstract_models.py:739-754]().

Sources: [src/oscar/apps/order/processing.py:78-112](), [src/oscar/apps/order/abstract_models.py:739-754]()

## Payment Integration during Checkout

While `PaymentEvent` models track events post-order, the checkout process uses `Source` and `Transaction` models to record the initial payment.

*   **Source**: Represents a payment source (e.g., a specific credit card or PayPal account) [docs/source/howto/how_to_integrate_payment.rst:21-24]().
*   **Transaction**: Records individual actions against a source (Authorize, Debit, Refund) [docs/source/howto/how_to_integrate_payment.rst:25-27]().
*   **Integration**: Custom `PaymentDetailsView` implementations call `self.add_payment_source(source)` and `self.add_payment_event(type, amount)` to link payment data to the order being created [docs/source/howto/how_to_integrate_payment.rst:96-114]().

Sources: [docs/source/howto/how_to_integrate_payment.rst:16-36](), [docs/source/howto/how_to_integrate_payment.rst:96-114]()

---

# Page: Partners and Fulfillment

# Partners and Fulfillment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)

</details>



This document describes Django Oscar's partner and fulfillment system, which manages product suppliers, stock records, pricing strategies, and availability determination. The partner system is designed to support both simple single-supplier stores and complex marketplace scenarios with multiple vendors offering the same products.

## Partner System Architecture

The partner app bridges the product catalog with fulfillment capabilities. It provides models to track which vendors supply which products, at what prices, and with what stock levels. A key structural feature introduced in Oscar 0.6 is the support for multiple stockrecords per product [docs/source/releases/v0.6.rst:83-84]().

### Code Entity Map: Partner Models

The following diagram maps the logical fulfillment entities to their corresponding classes in `oscar.apps.partner.abstract_models`.

```mermaid
classDiagram
    class "AbstractPartner" {
        +code: AutoSlugField
        +name: CharField
        +users: ManyToManyField
        +primary_address: Property
        +get_address_for_stockrecord()
    }
    
    class "AbstractStockRecord" {
        +product: ForeignKey(Product)
        +partner: ForeignKey(Partner)
        +partner_sku: CharField
        +price_currency: CharField
        +price: DecimalField
        +num_in_stock: PositiveIntegerField
        +num_allocated: IntegerField
        +allocate(quantity)
        +consume_allocation(quantity)
    }
    
    class "AbstractPartnerAddress" {
        +partner: ForeignKey(Partner)
        +title: CharField
        +first_name: CharField
        +last_name: CharField
        +line1: CharField
        +postcode: CharField
    }
    
    AbstractPartner "1" -- "*" AbstractStockRecord : provides stock
    AbstractPartner "1" -- "*" AbstractPartnerAddress : located at
```
Sources: [src/oscar/apps/partner/abstract_models.py:15-182]()

For a deep dive into the data model and dashboard access, see [Partner Model](#7.1).

## Pricing and Availability Strategy

Oscar distinguishes products from stockrecords and provides a swappable `strategy` component for selecting the appropriate stockrecord and calculating prices [docs/source/topics/prices_and_availability.rst:20-22]().

### Strategy Selection Flow

The `Selector` class determines which strategy is active for a given request, typically assigned by the basket middleware [docs/source/topics/prices_and_availability.rst:66-71]().

```mermaid
flowchart TD
    Request["HttpRequest"] --> Selector["Selector.strategy()"]
    Selector --> Strategy["Strategy Instance"]
    Strategy -- "fetch_for_product(product)" --> PurchaseInfo["PurchaseInfo (NamedTuple)"]
    
    subgraph PurchaseInfo_Entity ["PurchaseInfo Structure"]
        PI_Price["price: PricingPolicy"]
        PI_Avail["availability: AvailabilityPolicy"]
        PI_Stock["stockrecord: StockRecord"]
    end
```
Sources: [docs/source/topics/prices_and_availability.rst:26-88]()

### Policy Types
*   **Pricing Policies**: Handle logic for tax-inclusive vs tax-exclusive prices and multiple currencies [docs/source/topics/prices_and_availability.rst:127-130]().
*   **Availability Policies**: Determine if a product is buyable and provide messaging like "In stock (5 available)" [docs/source/topics/prices_and_availability.rst:31-38]().

For details on implementing custom strategies and tax logic, see [Pricing and Availability](#7.2).

## Fulfillment and Stock Management

Fulfillment in Oscar is managed through a two-stage stock model: **Allocation** and **Consumption** [src/oscar/apps/partner/abstract_models.py:189-191]().

1.  **Allocation**: When an order is placed, `StockRecord.allocate()` is called. This increments `num_allocated` but does not change `num_in_stock` [src/oscar/apps/partner/abstract_models.py:191-200]().
2.  **Consumption**: When the items are actually shipped, `StockRecord.consume_allocation()` is called, which reduces both `num_allocated` and `num_in_stock` [tests/integration/partner/test_models.py:73-78]().

### Fulfillment Logic Diagram

```mermaid
sequenceDiagram
    participant B as Basket/Checkout
    participant SR as StockRecord
    participant EH as EventHandler (Order App)
    
    B->>SR: allocate(quantity)
    Note right of SR: num_allocated increases
    
    Admin->>EH: handle_shipping_event()
    EH->>SR: consume_stock_allocations(lines)
    SR->>SR: consume_allocation(quantity)
    Note right of SR: num_in_stock decreases<br/>num_allocated decreases
```
Sources: [src/oscar/apps/partner/abstract_models.py:191-210](), [docs/source/howto/how_to_set_up_order_processing.rst:62-69]()

## Shipping Methods

Shipping is managed through a repository pattern where a `Repository` class returns a list of available `ShippingMethod` objects for a given basket and user.

| Method Type | Logic | Source |
| :--- | :--- | :--- |
| **Free Shipping** | Charges 0.00 if threshold met | [src/oscar/apps/shipping/abstract_models.py:83-90]() |
| **Order & Item** | Flat fee per order + fee per item | [src/oscar/apps/shipping/abstract_models.py:52-70]() |
| **Weight Based** | Calculates cost based on total basket weight | [src/oscar/apps/shipping/abstract_models.py:101-133]() |

For details on the shipping repository and weight bands, see [Shipping](#7.3).

## Partner Dashboard

Oscar provides a dashboard for managing partners. Staff users have full access, while non-staff users with the `partner.dashboard_access` permission are restricted to managing only the products and orders associated with their specific partner [docs/source/ref/apps/dashboard.rst:14-35]().

### Key Dashboard Views
*   `PartnerListView`: Lists all fulfillment partners [src/oscar/apps/dashboard/partners/views.py:37]().
*   `PartnerManageView`: Interface for editing partner details and linked users [src/oscar/apps/dashboard/partners/views.py:84]().
*   `PartnerUserLinkView`: Links a Django User to a Partner for dashboard access [src/oscar/apps/dashboard/partners/views.py:228]().

Sources: [src/oscar/apps/dashboard/partners/views.py:1-309](), [docs/source/ref/apps/dashboard.rst:12-40]()

---

# Page: Partner Model

# Partner Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [src/oscar/templates/oscar/dashboard/partners/partner_manage.html](src/oscar/templates/oscar/dashboard/partners/partner_manage.html)
- [src/oscar/templates/oscar/dashboard/partners/partner_user_form.html](src/oscar/templates/oscar/dashboard/partners/partner_user_form.html)
- [src/oscar/templates/oscar/dashboard/partners/partner_user_list.html](src/oscar/templates/oscar/dashboard/partners/partner_user_list.html)
- [src/oscar/templates/oscar/dashboard/partners/partner_user_select.html](src/oscar/templates/oscar/dashboard/partners/partner_user_select.html)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)

</details>



The Partner Model in Django Oscar is a central component of the e-commerce framework that represents entities responsible for fulfilling products. Partners can be individuals or companies with warehouses and means of delivery [src/oscar/apps/partner/abstract_models.py:15-23](). This document covers the Partner model's structure, functionality, permissions system, and its relationship with other components like stock records and order fulfillment.

For information about pricing and availability strategies that work with partners, see [Pricing and Availability](#7.2).

## Partner Model Overview

The Partner model serves several essential functions in the Oscar e-commerce system:
1. Associates product stock records with their respective suppliers/vendors [src/oscar/apps/partner/abstract_models.py:106-111]().
2. Enables marketplace functionality through partner-specific permissions [docs/source/ref/apps/dashboard.rst:12-18]().
3. Stores fulfillment information like addresses for shipping and tax calculations [src/oscar/apps/partner/abstract_models.py:46-55]().
4. Provides organizational structure for multi-vendor stores [docs/source/releases/v0.6.rst:40-44]().

### Data Model Structure

```mermaid
classDiagram
    class AbstractPartner {
        +code: AutoSlugField
        +name: CharField
        +users: ManyToManyField
        +display_name: Property
        +primary_address: Property
        +get_address_for_stockrecord()
    }
    
    class AbstractStockRecord {
        +product: ForeignKey
        +partner: ForeignKey
        +partner_sku: CharField
        +price_currency: CharField
        +price: DecimalField
        +num_in_stock: PositiveIntegerField
        +num_allocated: IntegerField
        +low_stock_threshold: PositiveIntegerField
        +net_stock_level: Property
        +allocate(quantity)
        +consume_allocation(quantity)
    }
    
    class AbstractPartnerAddress {
        +partner: ForeignKey
        +title: CharField
        +first_name: CharField
        +last_name: CharField
        +line1: CharField
        +postcode: CharField
    }
    
    AbstractPartner "1" -- "*" AbstractStockRecord: provides stock via
    AbstractPartner "1" -- "*" AbstractPartnerAddress: has
```
Sources: [src/oscar/apps/partner/abstract_models.py:15-168](), [src/oscar/apps/partner/abstract_models.py:41-75]()

## Partner Users and Permissions

Oscar supports marketplace scenarios through a permission-based dashboard. If a non-staff user is associated with a `Partner` and has the `dashboard_access` permission, they are granted scoped access to the dashboard [docs/source/ref/apps/dashboard.rst:12-18]().

### Permission-Based Dashboard Flow

```mermaid
flowchart TD
    User["User Object"]
    Partner["Partner Model"]
    Perm["partner.dashboard_access Permission"]
    
    User -- "linked via" --> Partner
    User -- "assigned" --> Perm
    
    subgraph "Dashboard Scoping Logic"
        CheckStaff{"is_staff?"}
        CheckPerm{"Has dashboard_access?"}
        FilterData["Filter by Partner.users"]
    end
    
    User --> CheckStaff
    CheckStaff -- "Yes" --> FullAccess["Full Dashboard Access"]
    CheckStaff -- "No" --> CheckPerm
    CheckPerm -- "Yes" --> FilterData
    FilterData --> ScopedAccess["Partner-Scoped Views"]
```
Sources: [docs/source/ref/apps/dashboard.rst:14-26](), [src/oscar/apps/partner/abstract_models.py:35-39]()

A non-staff user with the `partner.dashboard_access` permission (defined in `AbstractPartner.Meta.permissions` [src/oscar/apps/partner/abstract_models.py:81]()) can:
- **Manage Products:** Create, update, and delete products they supply. Oscar enforces that at least one stock record's partner has the current user in its `users` field [docs/source/ref/apps/dashboard.rst:28-32]().
- **Manage Orders:** Access orders where at least one line is associated with their partner [docs/source/ref/apps/dashboard.rst:33-35]().

## StockRecords (SKU, Price, Stock)

The `StockRecord` model represents the fulfillment data for a product from a specific partner. A single product can have multiple stock records, allowing for international pricing or multiple suppliers [docs/source/releases/v0.6.rst:83-97]().

| Field | Description | Code Reference |
|-------|-------------|----------------|
| `partner_sku` | The partner's unique identifier for the product. | [src/oscar/apps/partner/abstract_models.py:117]() |
| `price` | The base price (tax treatment depends on strategy). | [src/oscar/apps/partner/abstract_models.py:128-130]() |
| `num_in_stock` | Total physical items in the warehouse. | [src/oscar/apps/partner/abstract_models.py:133-135]() |
| `num_allocated` | Items sold but not yet shipped/deducted from master stock. | [src/oscar/apps/partner/abstract_models.py:141]() |
| `net_stock_level` | `num_in_stock` - `num_allocated` (available to buy). | [src/oscar/apps/partner/abstract_models.py:170-182]() |

Sources: [src/oscar/apps/partner/abstract_models.py:89-182]()

## Stock Allocation Lifecycle

Oscar uses a two-stage stock management system: allocation and consumption.

1.  **Allocation:** When an order is placed, `StockRecord.allocate(quantity)` is called. This increases `num_allocated` but does not change `num_in_stock` [src/oscar/apps/partner/abstract_models.py:191-208]().
2.  **Consumption:** When the order is shipped, `StockRecord.consume_allocation(quantity)` is called. This reduces both `num_allocated` and `num_in_stock` [src/oscar/apps/partner/abstract_models.py:210-227]().
3.  **Cancellation:** If an order is cancelled, `StockRecord.cancel_allocation(quantity)` reduces `num_allocated` without affecting physical stock [src/oscar/apps/partner/abstract_models.py:229-242]().

Sources: [src/oscar/apps/partner/abstract_models.py:189-242](), [tests/integration/partner/test_models.py:60-90]()

## Partner Addresses

Partners can have addresses, typically representing headquarters or warehouses. This is used for tax origin calculations and shipping logistics [src/oscar/apps/partner/abstract_models.py:46-75]().

- `primary_address`: A property that returns the partner's main address. The default implementation supports only one address and raises `NotImplementedError` if multiple exist [src/oscar/apps/partner/abstract_models.py:46-66]().
- `get_address_for_stockrecord(stockrecord)`: An overridable method to select a specific warehouse address based on the stock record [src/oscar/apps/partner/abstract_models.py:69-75]().

Sources: [src/oscar/apps/partner/abstract_models.py:46-75](), [tests/integration/partner/test_models.py:124-152]()

## Dashboard Management

The fulfillment section of the dashboard (`dashboard:partner-list`) provides views for:
- Listing and filtering partners [src/oscar/apps/dashboard/partners/views.py:37-70]().
- Managing partner details and addresses [src/oscar/apps/dashboard/partners/views.py:91-126]().
- Managing the `users` linked to a partner, which controls the permission-based access [src/oscar/apps/dashboard/partners/views.py:193-221]().

Sources: [src/oscar/defaults.py:146-170](), [src/oscar/apps/dashboard/partners/views.py:37-221]()

---

# Page: Pricing and Availability

# Pricing and Availability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_configure_stock_messaging.rst](docs/source/howto/how_to_configure_stock_messaging.rst)
- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/address.rst](docs/source/ref/apps/address.rst)
- [docs/source/ref/apps/catalogue.rst](docs/source/ref/apps/catalogue.rst)
- [docs/source/ref/apps/customer.rst](docs/source/ref/apps/customer.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/apps/partner.rst](docs/source/ref/apps/partner.rst)
- [docs/source/ref/apps/payment.rst](docs/source/ref/apps/payment.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/releases/v1.5.rst](docs/source/releases/v1.5.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/basket/forms.py](src/oscar/apps/basket/forms.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/partner/strategy.py](src/oscar/apps/partner/strategy.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [tests/integration/basket/test_forms.py](tests/integration/basket/test_forms.py)
- [tests/integration/partner/test_strategy.py](tests/integration/partner/test_strategy.py)

</details>



This page documents how product pricing and availability are determined in Django Oscar. It explains the strategy pattern used to dynamically select prices and availability for products, which is essential for marketplace scenarios with multiple fulfillment partners or international shops dealing with different currencies and tax regimes.

## Strategy Pattern Overview

Oscar distinguishes products from stockrecords and provides a swappable "strategy" component for selecting the appropriate stockrecord and calculating prices and availability information [docs/source/topics/prices_and_availability.rst:20-22]().

The strategy system is initialized via a `Selector` which determines the appropriate strategy for the current request or user [src/oscar/apps/partner/strategy.py:19-36]().

### Data Flow and Code Entities

The following diagram maps the natural language concept of "Getting a Price" to the specific code entities involved in the process.

```mermaid
graph TD
    subgraph "Request Lifecycle"
        Middleware["BasketMiddleware"] -- "Calls" --> Selector["partner.strategy.Selector"]
        Selector -- "Returns" --> Strategy["partner.strategy.Strategy"]
        Strategy -- "Assigned to" --> Basket["basket.models.Basket"]
    end

    subgraph "Pricing & Availability Resolution"
        Product["catalogue.models.Product"] -- "Passed to" --> Fetch["Strategy.fetch_for_product()"]
        Fetch -- "Returns" --> PurchaseInfo["partner.strategy.PurchaseInfo"]
    end

    subgraph "PurchaseInfo Components"
        PurchaseInfo -- "Contains" --> PricePolicy["partner.prices.Base"]
        PurchaseInfo -- "Contains" --> AvailPolicy["partner.availability.Base"]
        PurchaseInfo -- "Contains" --> StockRecord["partner.models.StockRecord"]
    end

    style PurchaseInfo stroke-width:4px
```
Sources: [src/oscar/apps/partner/strategy.py:15-16](), [docs/source/topics/prices_and_availability.rst:66-73]().

## Core Components

### The Selector
The `Selector` is responsible for returning an instantiated strategy class [src/oscar/apps/partner/strategy.py:19-22](). It can be called with a request and user, just a user (for offline processes), or nothing (for background tasks like search indexing) [src/oscar/apps/partner/strategy.py:24-36]().

### The Strategy
A strategy class must define methods to return a `PurchaseInfo` instance for products, parents, or basket lines [src/oscar/apps/partner/strategy.py:49-109](). Oscar provides a `Structured` strategy class that breaks this down into three distinct overridable methods:
1. `select_stockrecord(product)`: Selects the appropriate fulfillment record [src/oscar/apps/partner/strategy.py:144-150]().
2. `pricing_policy(product, stockrecord)`: Returns the pricing logic [src/oscar/apps/partner/strategy.py:170-176]().
3. `availability_policy(product, stockrecord)`: Returns the availability logic [src/oscar/apps/partner/strategy.py:188-191]().

### PurchaseInfo
A `namedtuple` container for the resolved policies and the selected stockrecord [src/oscar/apps/partner/strategy.py:16]().
- `price`: A pricing policy object.
- `availability`: An availability policy object.
- `stockrecord`: The `StockRecord` instance used.

## Availability Policies

Availability policies encapsulate logic regarding whether a product can be bought and what message to show the customer.

### Class Hierarchy

```mermaid
classDiagram
    class AvailabilityBase["partner.availability.Base"] {
        +is_available_to_buy: bool
        +is_purchase_permitted(quantity): tuple
        +message: str
        +short_message: str
    }
    
    class Unavailable["partner.availability.Unavailable"] {
        +code: "unavailable"
    }
    
    class Available["partner.availability.Available"] {
        +code: "available"
    }
    
    class StockRequired["partner.availability.StockRequired"] {
        +num_available: int
    }

    AvailabilityBase <|-- Unavailable
    AvailabilityBase <|-- Available
    AvailabilityBase <|-- StockRequired
```
Sources: [src/oscar/apps/partner/strategy.py:8-10]().

### StockRequired Policy
This policy is used for physical products where inventory tracking is enabled. It checks `num_available` against the requested quantity. If the quantity exceeds stock, `is_purchase_permitted` returns `False` with a reason [src/oscar/apps/basket/forms.py:150-154]().

## Pricing Policies

Pricing policies handle tax calculation and currency.

| Policy | Description |
| :--- | :--- |
| `FixedPrice` | A price where tax is not yet known or is calculated elsewhere [src/oscar/apps/partner/strategy.py:12](). |
| `TaxInclusiveFixedPrice` | A price that already includes tax [src/oscar/apps/partner/strategy.py:13](). |
| `Unavailable` | Used when a product cannot be priced [src/oscar/apps/partner/strategy.py:11](). |

### Currency Handling
Oscar stores a currency code for each `StockRecord`, defaulting to `OSCAR_DEFAULT_CURRENCY` [src/oscar/defaults.py:24](). Strategies are responsible for ensuring that all items in a basket share the same currency, as Oscar does not perform automatic currency conversion [docs/source/topics/prices_and_availability.rst:167-178]().

## Implementation in Forms

Pricing and availability are enforced at the UI level via basket forms.

- **BasketLineForm**: Evaluates the `max_allowed_quantity` by comparing the availability policy's `num_available` with the `OSCAR_MAX_BASKET_QUANTITY_THRESHOLD` [src/oscar/apps/basket/forms.py:105-116]().
- **Validation**: The `clean_quantity` method calls `check_permission`, which invokes the availability policy's `is_purchase_permitted` [src/oscar/apps/basket/forms.py:150-154]().

Sources: [src/oscar/apps/basket/forms.py:89-160](), [tests/integration/basket/test_forms.py:68-78]().

## Permission-Based Dashboard

The pricing and availability of products can be managed by fulfillment partners. If a non-staff user has the `partner.dashboard_access` permission and is associated with a `Partner` instance, they can manage stockrecords and pricing for products linked to that partner [docs/source/ref/apps/dashboard.rst:12-32]().

- **Create/Update**: Partners can only manage products if they are linked to the associated `StockRecord` [docs/source/ref/apps/dashboard.rst:28-31]().
- **Order Management**: Access is granted if any line in the order is associated with the partner [docs/source/ref/apps/dashboard.rst:33-36]().

Sources: [docs/source/ref/apps/dashboard.rst:12-42]().

## Key Settings

| Setting | Default | Purpose |
| :--- | :--- | :--- |
| `OSCAR_DEFAULT_CURRENCY` | `"GBP"` | Default currency for stockrecords [src/oscar/defaults.py:24](). |
| `OSCAR_MAX_BASKET_QUANTITY_THRESHOLD` | `10000` | Hard limit on the quantity of a single item in a basket [src/oscar/defaults.py:15](). |
| `OSCAR_OFFERS_INCL_TAX` | `False` | Whether offer discounts are calculated on tax-inclusive prices [src/oscar/defaults.py:93](). |

Sources: [src/oscar/defaults.py:1-230]().

---

# Page: Shipping

# Shipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_configure_shipping.rst](docs/source/howto/how_to_configure_shipping.rst)
- [docs/source/howto/how_to_configure_the_dashboard_navigation.rst](docs/source/howto/how_to_configure_the_dashboard_navigation.rst)
- [docs/source/ref/apps/analytics.rst](docs/source/ref/apps/analytics.rst)
- [docs/source/ref/apps/shipping.rst](docs/source/ref/apps/shipping.rst)
- [docs/source/ref/templatetags.rst](docs/source/ref/templatetags.rst)
- [src/oscar/apps/dashboard/shipping/forms.py](src/oscar/apps/dashboard/shipping/forms.py)
- [src/oscar/apps/dashboard/shipping/views.py](src/oscar/apps/dashboard/shipping/views.py)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/templatetags/image_tags.py](src/oscar/templatetags/image_tags.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)
- [tests/integration/templatetags/test_oscar_thumbnail.py](tests/integration/templatetags/test_oscar_thumbnail.py)

</details>



The shipping system in Django Oscar is responsible for calculating shipping costs, determining available shipping methods, and tracking the shipping events for orders. It provides a flexible framework for managing how products are delivered to customers based on factors such as destination, weight, and basket content.

## Overview of the Shipping System

Shipping in Oscar is driven by a repository pattern. The system determines available methods and their costs dynamically during the checkout process.

```mermaid
flowchart TD
    subgraph "Shipping System Entities"
        Repository["Repository [oscar.apps.shipping.repository]"]
        Method["Base Method [oscar.apps.shipping.methods.Base]"]
        WeightBased["WeightBased [oscar.apps.shipping.models.WeightBased]"]
        Scale["Scale [oscar.apps.shipping.scales]"]
    end
    
    subgraph "Data Flow"
        Basket["Basket [oscar.apps.basket.models.Basket]"]
        Address["ShippingAddress [oscar.apps.order.models.ShippingAddress]"]
    end
    
    Repository -- "queries" --> Method
    Method -- "calculate(basket)" --> Price["Price [oscar.core.prices.Price]"]
    WeightBased -- "uses" --> Scale
    Scale -- "weigh_basket(basket)" --> Weight["Total Weight"]
    
    Basket --> Repository
    Address --> Repository
```

Sources: [docs/source/howto/how_to_configure_shipping.rst:23-35](), [src/oscar/apps/shipping/abstract_models.py:101-133]()

## The Shipping Repository

The `Repository` class is the central coordinator. Its primary responsibility is to provide the available shipping methods for a specific scenario via the `get_shipping_methods` method.

### Key Responsibilities
- **Method Discovery**: Returning a list of applicable shipping methods for a given basket and address [docs/source/howto/how_to_configure_shipping.rst:30-34]().
- **Default Selection**: Providing a default method for initial cost estimation on the basket page via `get_default_shipping_method` [docs/source/howto/how_to_configure_shipping.rst:52-55]().
- **Validation**: Re-checking method availability during order submission [docs/source/howto/how_to_configure_shipping.rst:43-45]().

### Customization Example
If shipping logic depends on the destination country, the `get_available_shipping_methods` method is overridden:

```python
# Example from documentation
class Repository(repository.Repository):
    def get_available_shipping_methods(self, basket, user=None, shipping_addr=None, **kwargs):
        methods = (methods.Standard(),)
        if shipping_addr and shipping_addr.country.code == 'GB':
            methods = (methods.Standard(), methods.Express())
        return methods
```

Sources: [docs/source/howto/how_to_configure_shipping.rst:63-91]()

## Shipping Methods API

All shipping methods must implement a specific interface, typically by inheriting from `oscar.apps.shipping.methods.Base` or the model-based `AbstractBase`.

| Property/Method | Description |
| :--- | :--- |
| `code` | Unique identifier for the method [docs/source/howto/how_to_configure_shipping.rst:103-104](). |
| `name` | Human-readable name displayed to the customer [docs/source/howto/how_to_configure_shipping.rst:105-106](). |
| `calculate(basket)` | Returns a `Price` object representing the shipping cost [docs/source/howto/how_to_configure_shipping.rst:112-113](). |
| `discount(basket)` | Returns the discount amount applicable to this method [src/oscar/apps/shipping/abstract_models.py:44-49](). |

### Core Method Types
- **Free**: No shipping charges [docs/source/howto/how_to_configure_shipping.rst:139-139]().
- **FixedPrice**: Charges a constant amount regardless of basket content [docs/source/howto/how_to_configure_shipping.rst:141-142]().
- **OrderAndItemCharges**: A base charge per order plus a charge per individual item [src/oscar/apps/shipping/abstract_models.py:52-63]().
- **WeightBased**: Cost determined by the total weight of the basket against defined weight bands [src/oscar/apps/shipping/abstract_models.py:101-120]().

Sources: [docs/source/howto/how_to_configure_shipping.rst:97-116](), [src/oscar/apps/shipping/abstract_models.py:52-98]()

## Weight-Based Shipping

Weight-based shipping uses the `Scale` class to determine the total weight of a basket by inspecting product attributes (defaulting to the code `"weight"`) [src/oscar/apps/shipping/abstract_models.py:102-103]().

### Weight Bands Logic
The `WeightBased` method uses `WeightBand` models to map weight ranges to costs.
- If a basket weight matches a band's `upper_limit`, that band's charge is used [src/oscar/apps/shipping/abstract_models.py:158-160]().
- If the weight exceeds the highest band, Oscar calculates the cost by "stacking" the top band charge (modeling multiple large boxes) [src/oscar/apps/shipping/abstract_models.py:161-167]().

```mermaid
classDiagram
    class WeightBased {
        +weight_attribute: str
        +default_weight: Decimal
        +calculate(basket)
        +get_charge(weight)
    }
    class WeightBand {
        +upper_limit: Decimal
        +charge: Decimal
    }
    class Scale {
        +weigh_basket(basket)
    }
    WeightBased "1" *-- "many" WeightBand : bands
    WeightBased ..> Scale : uses
```

Sources: [src/oscar/apps/shipping/abstract_models.py:101-184](), [src/oscar/apps/dashboard/shipping/forms.py:6-20]()

## Order Integration

Once a shipping method is selected and the order is placed, the details are persisted in the `Order` model.

- `shipping_incl_tax`: Total shipping charge including tax [src/oscar/apps/order/abstract_models.py:85-87]().
- `shipping_excl_tax`: Total shipping charge excluding tax [src/oscar/apps/order/abstract_models.py:88-90]().
- `shipping_method`: The name of the selected method [src/oscar/apps/order/abstract_models.py:104-104]().
- `shipping_code`: The unique code of the selected method [src/oscar/apps/order/abstract_models.py:107-107]().

### Shipping Events
After an order is placed, fulfillment is tracked via `ShippingEvent` and `ShippingEventType` (e.g., "Dispatched", "Returned") [src/oscar/apps/order/models.py:84-105](). These events can be applied to specific quantities of lines within an order [src/oscar/apps/order/abstract_models.py:168-174]().

Sources: [src/oscar/apps/order/abstract_models.py:77-108](), [tests/integration/order/test_models.py:153-164]()

## Template Tags

Oscar provides template tags to display shipping information in the storefront. These are loaded via `{% load shipping_tags %}` [docs/source/ref/templatetags.rst:60-60]().

- `shipping_charge`: Injects the calculated charge for a method and basket [docs/source/ref/templatetags.rst:62-63]().
- `shipping_charge_discount`: Injects the discount amount [docs/source/ref/templatetags.rst:84-85]().
- `shipping_charge_excl_discount`: Injects the standard charge before discounts [docs/source/ref/templatetags.rst:106-107]().

Sources: [docs/source/ref/templatetags.rst:57-127]()

---

# Page: Customer and Address Management

# Customer and Address Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/analytics/abstract_models.py](src/oscar/apps/analytics/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/__init__.py](src/oscar/apps/catalogue/reviews/__init__.py)
- [src/oscar/apps/catalogue/reviews/abstract_models.py](src/oscar/apps/catalogue/reviews/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/admin.py](src/oscar/apps/catalogue/reviews/admin.py)
- [src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py](src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py)
- [src/oscar/apps/customer/abstract_models.py](src/oscar/apps/customer/abstract_models.py)
- [src/oscar/apps/customer/apps.py](src/oscar/apps/customer/apps.py)
- [src/oscar/apps/customer/forms.py](src/oscar/apps/customer/forms.py)
- [src/oscar/apps/customer/mixins.py](src/oscar/apps/customer/mixins.py)
- [src/oscar/apps/customer/views.py](src/oscar/apps/customer/views.py)
- [src/oscar/apps/payment/abstract_models.py](src/oscar/apps/payment/abstract_models.py)
- [src/oscar/apps/voucher/abstract_models.py](src/oscar/apps/voucher/abstract_models.py)
- [src/oscar/apps/wishlists/abstract_models.py](src/oscar/apps/wishlists/abstract_models.py)
- [src/oscar/templates/oscar/customer/anon_order_form.html](src/oscar/templates/oscar/customer/anon_order_form.html)
- [tests/functional/customer/test_order_status.py](tests/functional/customer/test_order_status.py)

</details>



## Purpose and Scope

This document describes Django Oscar's Customer and Address Management system, which handles user accounts, stores and validates customer shipping and billing addresses, and manages customer-related features like wishlists and browsing history. This system provides the foundation for personalized e-commerce experiences in Django Oscar.

For details on customer data and authentication, see [Customer Models](#8.1).
For details on address structures and validation, see [Address Models](#8.2).
For details on tracking customer behavior and wishlists, see [Customer History and Wishlists](#8.3).

## System Architecture

Django Oscar's customer system extends Django's built-in authentication framework while maintaining modularity through abstract models.

### Core Components

```mermaid
graph TD
    subgraph "Customer and Address Management"
        UserModel["User Model (AbstractUser)"]
        AddressModel["AbstractAddress"]
        UserAddressModel["UserAddress"]
        ProductAlert["ProductAlert"]
        WishlistModel["AbstractWishList"]
        ProductHistory["AbstractUserProductView"]
        
        UserModel --- ProductAlert
        UserModel --- UserAddressModel
        UserAddressModel --- AddressModel
        UserModel --- WishlistModel
        UserModel --- ProductHistory
    end
    
    subgraph "Integration Points"
        Checkout["Checkout (CheckoutSessionMixin)"]
        Order["Order (AbstractOrder)"]
        Basket["Basket (AbstractBasket)"]
        
        UserModel --- Checkout
        AddressModel --- Order
        UserModel --- Basket
    end
```

Sources: [src/oscar/apps/customer/abstract_models.py:45-51](), [src/oscar/apps/wishlists/abstract_models.py:10-23](), [src/oscar/apps/analytics/abstract_models.py:78-81]()

## Customer Models

The customer model architecture is built around extending Django's authentication system via `AbstractUser`. Oscar provides a default implementation that uses the email address as the primary identifier instead of a username.

### Customer Model Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAccount["Customer Account"]
        AuthBackend["Login Mechanism"]
        Alert["Stock Notification"]
    end

    subgraph "Code Entity Space"
        AbstractUser["AbstractUser (customer.abstract_models)"]
        EmailBackend["EmailBackend (customer.auth_backends)"]
        ProductAlert["AbstractProductAlert (customer.abstract_models)"]
        CustomerDispatcher["CustomerDispatcher (customer.utils)"]
        
        UserAccount <--> AbstractUser
        AuthBackend <--> EmailBackend
        Alert <--> ProductAlert
        AbstractUser -- "notifies via" --> CustomerDispatcher
    end
```

### Key Features
- **Authentication**: Oscar defaults to email-based authentication using `EmailBackend`. [src/oscar/apps/customer/abstract_models.py:73-73]()
- **Registration**: Managed via `AccountRegistrationView` and `RegisterUserMixin`, which handles user creation and optional registration emails. [src/oscar/apps/customer/views.py:65-69](), [src/oscar/apps/customer/mixins.py:41-47]()
- **Communication**: The `CustomerDispatcher` handles sending emails for registration, password resets, and notifications. [src/oscar/apps/customer/utils.py:28-28]()
- **Stock Alerts**: Customers (and anonymous users via email) can subscribe to `ProductAlert` instances to be notified when products return to stock. [src/oscar/apps/customer/abstract_models.py:124-142]()

For details, see [Customer Models](#8.1).

Sources: [src/oscar/apps/customer/abstract_models.py:45-73](), [src/oscar/apps/customer/views.py:65-96](), [src/oscar/apps/customer/mixins.py:41-55]()

## Address Models

Oscar provides a robust address management system that separates saved user addresses from the static addresses captured on orders.

### Address Hierarchy

| Model | Purpose | Source File |
| :--- | :--- | :--- |
| `AbstractAddress` | Base fields (name, lines, city, postcode) | `address.abstract_models` |
| `UserAddress` | A saved address in a customer's address book | `address.abstract_models` |
| `ShippingAddress` | The address used for a specific order's delivery | `order.abstract_models` |
| `BillingAddress` | The address used for a specific order's payment | `order.abstract_models` |
| `PartnerAddress` | The physical location of a partner/vendor | `partner.abstract_models` |

### Address Management Features
1. **Address Book**: Customers manage their saved addresses via `AddressListView` and `AddressCreateView`. [src/oscar/apps/customer/apps.py:33-36]()
2. **Verification**: Order addresses often include a verification hash to allow guest users to view order status securely. [src/oscar/apps/customer/mixins.py:106-107]()

For details, see [Address Models](#8.2).

Sources: [src/oscar/apps/customer/views.py:36-38](), [src/oscar/apps/customer/apps.py:159-178]()

## Customer History and Wishlists

Oscar tracks customer engagement through browsing history and explicit wishlists.

### History and Wishlist Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        History["Recently Viewed"]
        Wishlist["Shopping List"]
        Review["Product Feedback"]
    end

    subgraph "Code Entity Space"
        UserProductView["AbstractUserProductView (analytics.abstract_models)"]
        WishListModel["AbstractWishList (wishlists.abstract_models)"]
        ProductReview["AbstractProductReview (catalogue.reviews.abstract_models)"]
        
        History <--> UserProductView
        Wishlist <--> WishListModel
        Review <--> ProductReview
    end
```

### Key Features
- **Browsing History**: Tracked via `AbstractUserProductView` in the analytics app. [src/oscar/apps/analytics/abstract_models.py:78-85]()
- **Wishlists**: Supports multiple lists per user with visibility settings (Private, Shared, Public). [src/oscar/apps/wishlists/abstract_models.py:10-50]()
- **Product Reviews**: Allows both registered and anonymous users to leave scores and feedback. [src/oscar/apps/catalogue/reviews/abstract_models.py:17-54]()

For details, see [Customer History and Wishlists](#8.3).

Sources: [src/oscar/apps/analytics/abstract_models.py:78-85](), [src/oscar/apps/wishlists/abstract_models.py:10-50](), [src/oscar/apps/catalogue/reviews/abstract_models.py:17-54]()

## Common Workflows

### Anonymous Order Status Check
Guest users can view their order status by providing their email and order number. Oscar validates this using a hash in the URL and the email stored in the session.
- **Form**: `AnonymousOrderForm` [src/oscar/apps/customer/forms.py:22-22]()
- **Validation**: `AnonymousOrderMixin.get_object` checks the verification hash. [src/oscar/apps/customer/mixins.py:104-111]()

### User Registration
1. User submits `EmailUserCreationForm`. [src/oscar/apps/customer/forms.py:107-111]()
2. `RegisterUserMixin` saves the user and triggers the `user_registered` signal. [src/oscar/apps/customer/mixins.py:42-51]()
3. `AbstractUser.save()` migrates any existing anonymous stock alerts to the new account. [src/oscar/apps/customer/abstract_models.py:115-121]()

Sources: [src/oscar/apps/customer/mixins.py:41-55](), [src/oscar/apps/customer/abstract_models.py:103-121](), [tests/functional/customer/test_order_status.py:18-29]()

---

# Page: Customer Models

# Customer Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/source/howto/how_to_customise_oscar_communications.rst](docs/source/howto/how_to_customise_oscar_communications.rst)
- [src/oscar/apps/analytics/abstract_models.py](src/oscar/apps/analytics/abstract_models.py)
- [src/oscar/apps/basket/middleware.py](src/oscar/apps/basket/middleware.py)
- [src/oscar/apps/catalogue/reviews/__init__.py](src/oscar/apps/catalogue/reviews/__init__.py)
- [src/oscar/apps/catalogue/reviews/abstract_models.py](src/oscar/apps/catalogue/reviews/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/admin.py](src/oscar/apps/catalogue/reviews/admin.py)
- [src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py](src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py)
- [src/oscar/apps/customer/abstract_models.py](src/oscar/apps/customer/abstract_models.py)
- [src/oscar/apps/customer/apps.py](src/oscar/apps/customer/apps.py)
- [src/oscar/apps/customer/auth_backends.py](src/oscar/apps/customer/auth_backends.py)
- [src/oscar/apps/customer/forms.py](src/oscar/apps/customer/forms.py)
- [src/oscar/apps/customer/mixins.py](src/oscar/apps/customer/mixins.py)
- [src/oscar/apps/customer/views.py](src/oscar/apps/customer/views.py)
- [src/oscar/apps/dashboard/partners/forms.py](src/oscar/apps/dashboard/partners/forms.py)
- [src/oscar/apps/payment/abstract_models.py](src/oscar/apps/payment/abstract_models.py)
- [src/oscar/apps/voucher/abstract_models.py](src/oscar/apps/voucher/abstract_models.py)
- [src/oscar/apps/wishlists/abstract_models.py](src/oscar/apps/wishlists/abstract_models.py)
- [src/oscar/core/validators.py](src/oscar/core/validators.py)
- [src/oscar/templates/oscar/customer/anon_order_form.html](src/oscar/templates/oscar/customer/anon_order_form.html)
- [tests/_site/myauth/models.py](tests/_site/myauth/models.py)
- [tests/functional/customer/test_order_status.py](tests/functional/customer/test_order_status.py)
- [tests/integration/basket/test_middleware.py](tests/integration/basket/test_middleware.py)
- [tests/integration/catalogue/test_models.py](tests/integration/catalogue/test_models.py)
- [tests/integration/checkout/__init__.py](tests/integration/checkout/__init__.py)
- [tests/integration/core/test_validator.py](tests/integration/core/test_validator.py)
- [tests/integration/customer/test_auth_backend.py](tests/integration/customer/test_auth_backend.py)
- [tests/integration/customer/test_custom_user_model.py](tests/integration/customer/test_custom_user_model.py)

</details>



This page details the customer data models, authentication mechanisms, and the communication system in Django Oscar. The customer application provides a framework for managing user accounts, addresses, and automated notifications.

## Overview

Django Oscar's customer management is built around an email-centric authentication model. It supports custom user models and provides a robust communication system for dispatching notifications.

```mermaid
flowchart TD
    subgraph "Authentication & Identity"
        AbstractUser["AbstractUser (Email-based)"]
        EmailBackend["EmailBackend"]
        UserManager["UserManager"]
    end
    
    subgraph "Communication System"
        Dispatcher["Dispatcher"]
        CustomerDispatcher["CustomerDispatcher"]
        ProductAlert["AbstractProductAlert"]
    end

    subgraph "Forms & Views"
        EmailAuthForm["EmailAuthenticationForm"]
        ProfileForm["ProfileForm"]
        AccountAuthView["AccountAuthView"]
    end

    AbstractUser -- "Managed by" --> UserManager
    EmailBackend -- "Authenticates" --> AbstractUser
    CustomerDispatcher -- "Sends to" --> AbstractUser
    ProductAlert -- "Linked to" --> AbstractUser
    AccountAuthView -- "Uses" --> EmailAuthForm
    AccountAuthView -- "Uses" --> ProfileForm
```

Sources: [src/oscar/apps/customer/abstract_models.py:12-73](), [src/oscar/apps/customer/auth_backends.py:1-20](), [src/oscar/apps/customer/views.py:97-128]()

## Authentication & User Models

### AbstractUser
Oscar provides `AbstractUser`, which serves as a base for projects needing an email-based user model. Unlike Django's default `AbstractUser`, Oscar's version removes the `username` field and sets `email` as the `USERNAME_FIELD` [src/oscar/apps/customer/abstract_models.py:45-73]().

Key methods in `AbstractUser`:
* `get_full_name()`: Combines `first_name` and `last_name` [src/oscar/apps/customer/abstract_models.py:84-89]().
* `email_user()`: A wrapper around Django's `send_mail` [src/oscar/apps/customer/abstract_models.py:97-101]().
* `_migrate_alerts_to_user()`: Automatically transfers anonymous product alerts to the user's account upon registration/save [src/oscar/apps/customer/abstract_models.py:103-121]().

### UserManager
The `UserManager` extends `BaseUserManager` to support the email-based identity. It implements `create_user` and `create_superuser`, ensuring the `email` field is normalized and treated as the primary identifier [src/oscar/apps/customer/abstract_models.py:12-42]().

### EmailBackend
To support logging in with an email address even when using a custom user model that might still have a username field, Oscar uses `EmailBackend`. It allows authentication via the `email` field [src/oscar/apps/customer/auth_backends.py:1-20]().

Sources: [src/oscar/apps/customer/abstract_models.py:12-123](), [src/oscar/apps/customer/auth_backends.py:1-20]()

## Communication & Notifications

Oscar utilizes a "Dispatcher" pattern to handle all customer-facing communications (emails, SMS, etc.).

### Product Alerts
The `AbstractProductAlert` model tracks requests from users (authenticated or anonymous) to be notified when a product returns to stock [src/oscar/apps/customer/abstract_models.py:124-181]().

| Field | Description |
|-------|-------------|
| `user` | Optional FK to the User model [src/oscar/apps/customer/abstract_models.py:134-141](). |
| `email` | Used for anonymous users [src/oscar/apps/customer/abstract_models.py:142](). |
| `key` | A unique key for confirming or cancelling anonymous alerts [src/oscar/apps/customer/abstract_models.py:145](). |
| `status` | One of: `Unconfirmed`, `Active`, `Cancelled`, `Closed` [src/oscar/apps/customer/abstract_models.py:153-167](). |

### Dispatchers
* **`Dispatcher`**: The base class responsible for sending messages. It looks up `CommunicationEventType` templates and handles the actual delivery logic.
* **`CustomerDispatcher`**: A specialized utility used to send specific account-related emails, such as registration welcomes and password reset links [src/oscar/apps/customer/forms.py:64](), [src/oscar/apps/customer/mixins.py:88]().

```mermaid
classDiagram
    class Dispatcher {
        +dispatch_user_messages(user, messages)
        +dispatch_anonymous_messages(email, messages)
    }
    class CustomerDispatcher {
        +send_registration_email_for_user(user, extra_context)
        +send_password_reset_email_for_user(user, extra_context)
    }
    Dispatcher <|-- CustomerDispatcher
```

Sources: [src/oscar/apps/customer/abstract_models.py:124-219](), [src/oscar/apps/customer/mixins.py:86-89](), [src/oscar/apps/customer/forms.py:57-64]()

## Views and Forms

### Account Management Views
Oscar provides a suite of Class-Based Views (CBVs) for account lifecycle management:
* **`AccountAuthView`**: A combined view handling both login (via `EmailAuthenticationForm`) and registration (via `EmailUserCreationForm`) [src/oscar/apps/customer/views.py:97-128]().
* **`AccountRegistrationView`**: Dedicated registration logic using the `RegisterUserMixin` [src/oscar/apps/customer/views.py:65-94]().
* **`ProfileUpdateView`**: Allows users to update their personal details using `ProfileForm` [src/oscar/apps/customer/views.py:33-35]().

### Authentication Forms
* **`EmailAuthenticationForm`**: Extends Django's `AuthenticationForm` to use `email` as the username label and adds `redirect_url` support [src/oscar/apps/customer/forms.py:67-86]().
* **`EmailUserCreationForm`**: Handles user registration. If the underlying User model has a `username` field, it generates a random one automatically via `generate_username()` to satisfy Django's internal requirements while keeping the UX email-focused [src/oscar/apps/customer/forms.py:107-171]().

Sources: [src/oscar/apps/customer/views.py:49-195](), [src/oscar/apps/customer/forms.py:67-171](), [src/oscar/apps/customer/mixins.py:41-84]()

## Custom User Model Support

Oscar is designed to be compatible with custom user models. The `existing_user_fields` utility is used throughout forms to dynamically include fields that exist on the project's specific User model [src/oscar/apps/customer/forms.py:18]().

When a user is saved, Oscar checks if a `username` field exists on the model. If it does, and it's not the `USERNAME_FIELD`, Oscar populates it with a random string to avoid integrity errors while allowing the email to remain the primary login credential [src/oscar/apps/customer/forms.py:163-171]().

Sources: [src/oscar/apps/customer/forms.py:30-38](), [src/oscar/apps/customer/forms.py:163-171](), [tests/integration/customer/test_custom_user_model.py:8-31]()

---

# Page: Address Models

# Address Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_configure_stock_messaging.rst](docs/source/howto/how_to_configure_stock_messaging.rst)
- [docs/source/ref/apps/address.rst](docs/source/ref/apps/address.rst)
- [docs/source/ref/apps/catalogue.rst](docs/source/ref/apps/catalogue.rst)
- [docs/source/ref/apps/customer.rst](docs/source/ref/apps/customer.rst)
- [docs/source/ref/apps/partner.rst](docs/source/ref/apps/partner.rst)
- [docs/source/ref/apps/payment.rst](docs/source/ref/apps/payment.rst)
- [docs/source/releases/v1.5.rst](docs/source/releases/v1.5.rst)
- [pyproject.toml](pyproject.toml)
- [src/oscar/apps/address/abstract_models.py](src/oscar/apps/address/abstract_models.py)
- [src/oscar/apps/address/admin.py](src/oscar/apps/address/admin.py)
- [src/oscar/apps/address/forms.py](src/oscar/apps/address/forms.py)
- [src/oscar/apps/address/migrations/0007_useraddress_code.py](src/oscar/apps/address/migrations/0007_useraddress_code.py)
- [src/oscar/apps/catalogue/models.py](src/oscar/apps/catalogue/models.py)
- [src/oscar/apps/checkout/forms.py](src/oscar/apps/checkout/forms.py)
- [src/oscar/apps/dashboard/orders/forms.py](src/oscar/apps/dashboard/orders/forms.py)
- [src/oscar/apps/dashboard/reports/forms.py](src/oscar/apps/dashboard/reports/forms.py)
- [src/oscar/apps/order/admin.py](src/oscar/apps/order/admin.py)
- [src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py](src/oscar/apps/order/migrations/0021_billingaddress_code_shippingaddress_code.py)
- [src/oscar/apps/partner/migrations/0007_partneraddress_code.py](src/oscar/apps/partner/migrations/0007_partneraddress_code.py)
- [src/oscar/apps/payment/forms.py](src/oscar/apps/payment/forms.py)
- [tests/functional/checkout/test_guest_checkout.py](tests/functional/checkout/test_guest_checkout.py)
- [tests/integration/address/test_models.py](tests/integration/address/test_models.py)

</details>



## Purpose and Scope

This document details the address models in Django Oscar, explaining how customer, order, and partner addresses are structured, stored, and managed. The address system is built on a hierarchy of abstract models to ensure consistency across the storefront, dashboard, and fulfillment modules.

## Overview of Address System

Django Oscar uses a domain-driven approach where specific address types inherit from a common base. This allows for unified validation logic (such as postcode regex) while maintaining separate database tables for different business contexts.

### Code Entity Mapping

| Concept | Code Entity | File Path |
|:---|:---|:---|
| Base Address Logic | `AbstractAddress` | [src/oscar/apps/address/abstract_models.py:15-223]() |
| Customer Address Book | `UserAddress` | [src/oscar/apps/address/models.py]() |
| Order Fulfillment | `ShippingAddress` | [src/oscar/apps/order/models.py:166-167]() |
| Order Payment | `BillingAddress` | [src/oscar/apps/order/models.py:176-177]() |
| Partner Location | `PartnerAddress` | [src/oscar/apps/partner/models.py]() |

Sources: [src/oscar/apps/address/abstract_models.py:15-223](), [src/oscar/apps/order/admin.py:9-10](), [src/oscar/apps/order/admin.py:166-177]().

## Core Address Models

### AbstractAddress
The `AbstractAddress` model is the foundation for all address-related entities. It provides standard fields and a robust postcode validation mechanism using country-specific regular expressions.

**Key Features:**
*   **Postcode Validation**: Contains a `POSTCODES_REGEX` dictionary covering over 150 countries [src/oscar/apps/address/abstract_models.py:36-215]().
*   **Title Choices**: Standardized salutations (Mr, Miss, Mrs, Ms, Dr) [src/oscar/apps/address/abstract_models.py:23-30]().
*   **Address Lines**: Provides four generic lines (`line1` through `line4`) to accommodate international address formats [src/oscar/apps/checkout/forms.py:37-40]().
*   **Code Field**: A `NullCharField` used for external system integration or unique identifiers [src/oscar/apps/address/abstract_models.py:217-223]().

### UserAddress
Stored in `oscar.apps.address`, this model represents a customer's saved address book entry.
*   **Deduplication**: Uses a `generate_hash()` method to create a unique signature of the address fields, preventing duplicate entries in the user's profile [tests/integration/address/test_models.py:95-97]().
*   **Usage Tracking**: Tracks how often an address is used for shipping vs. billing via `num_orders_as_shipping_address` and `num_orders_as_billing_address` [src/oscar/apps/address/admin.py:7-10](), [docs/source/releases/v1.5.rst:66-70]().
*   **Salutation Logic**: Provides a `salutation` property that combines title, first name, and last name [tests/integration/address/test_models.py:33-41]().

### ShippingAddress and BillingAddress
These models reside in `oscar.apps.order`. Unlike `UserAddress`, these are "snapshots" of an address at the time an order was placed.
*   **ShippingAddress**: Includes a `notes` field for delivery instructions [src/oscar/apps/checkout/forms.py:45]().
*   **BillingAddress**: Often used for payment gateway verification [src/oscar/apps/payment/forms.py:16]().

### PartnerAddress
Resides in `oscar.apps.partner` and represents the physical location of a fulfillment partner. It is used for calculating shipping origins or tax jurisdictions.

```mermaid
classDiagram
    class AbstractAddress {
        <<abstract>>
        +title: CharField
        +first_name: CharField
        +last_name: CharField
        +line1: CharField
        +line4: CharField
        +postcode: UppercaseCharField
        +country: ForeignKey
        +phone_number: PhoneNumberField
        +code: NullCharField
        +clean()
        +generate_hash()
    }
    
    class UserAddress {
        +user: ForeignKey
        +num_orders_as_shipping: int
        +num_orders_as_billing: int
        +hash: CharField
    }
    
    class ShippingAddress {
        +notes: TextField
    }
    
    class BillingAddress {
    }

    class PartnerAddress {
        +partner: ForeignKey
    }
    
    AbstractAddress <|-- UserAddress
    AbstractAddress <|-- ShippingAddress
    AbstractAddress <|-- BillingAddress
    AbstractAddress <|-- PartnerAddress
```
Sources: [src/oscar/apps/address/abstract_models.py:15-223](), [src/oscar/apps/order/admin.py:166-177](), [src/oscar/apps/address/admin.py:6-10](), [src/oscar/apps/checkout/forms.py:16-46]().

## Address Management and Forms

### Address Forms
Oscar provides specialized forms for different stages of the lifecycle:
*   **AbstractAddressForm**: The base form logic located in `oscar.apps.address.forms` [src/oscar/apps/checkout/forms.py:12]().
*   **ShippingAddressForm**: Used during checkout. It includes logic to `adjust_country_field`, which hides the country dropdown if only one shipping country is configured [src/oscar/apps/checkout/forms.py:16-31]().
*   **PhoneNumberMixin**: Integrated into address forms to handle international phone number formatting via `django-phonenumber-field` [src/oscar/apps/checkout/forms.py:16](), [docs/source/releases/v1.5.rst:35-36]().

### Data Flow: Checkout to Order
When an order is placed, address data flows from the session/form into the order models:

```mermaid
sequenceDiagram
    participant U as User/Browser
    participant F as ShippingAddressForm
    participant UA as UserAddress (Address Book)
    participant SA as ShippingAddress (Order Snapshot)
    
    U->>F: Submits Address Data
    F->>F: clean() & Uppercase Postcode
    Note over F: [src/oscar/apps/address/abstract_models.py:140-145]
    F->>UA: populate_alternative_model(SA)
    Note over UA: Copies fields without ID
    UA-->>SA: Create new instance
    Note over SA: [tests/integration/address/test_models.py:188-193]
```
Sources: [src/oscar/apps/checkout/forms.py:16-46](), [tests/integration/address/test_models.py:140-145](), [tests/integration/address/test_models.py:188-193]().

## Country Model
The `Country` model ([src/oscar/apps/address/admin.py:26-29]()) manages the list of valid nations.
*   **ISO Codes**: Stores `iso_3166_1_a2` (2-letter) and `iso_3166_1_a3` (3-letter) codes [src/oscar/apps/address/admin.py:29]().
*   **Shipping Flag**: `is_shipping_country` determines if a country appears in the checkout shipping destination list [src/oscar/apps/address/admin.py:28](), [src/oscar/apps/checkout/forms.py:22]().

## Customization and Validation
*   **Postcode Cleaning**: The `clean()` method automatically converts postcodes to uppercase and strips surrounding whitespace [tests/integration/address/test_models.py:140-157]().
*   **Required Fields**: The `POSTCODE_REQUIRED` attribute is determined by the `OSCAR_REQUIRED_ADDRESS_FIELDS` setting [src/oscar/apps/address/abstract_models.py:32]().
*   **Search Support**: Address models include a `search_text` field, which is often a concatenated string of address components used for admin dashboard searches [src/oscar/apps/order/admin.py:139]().

Sources: [src/oscar/apps/address/abstract_models.py:32](), [src/oscar/apps/order/admin.py:139](), [tests/integration/address/test_models.py:140-157]().

---

# Page: Customer History and Wishlists

# Customer History and Wishlists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [docs/source/internals/getting_help.rst](docs/source/internals/getting_help.rst)
- [docs/source/ref/apps/index.rst](docs/source/ref/apps/index.rst)
- [docs/source/ref/apps/wishlists.rst](docs/source/ref/apps/wishlists.rst)
- [src/oscar/apps/analytics/abstract_models.py](src/oscar/apps/analytics/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/__init__.py](src/oscar/apps/catalogue/reviews/__init__.py)
- [src/oscar/apps/catalogue/reviews/abstract_models.py](src/oscar/apps/catalogue/reviews/abstract_models.py)
- [src/oscar/apps/catalogue/reviews/admin.py](src/oscar/apps/catalogue/reviews/admin.py)
- [src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py](src/oscar/apps/catalogue/reviews/migrations/0005_productreview_code.py)
- [src/oscar/apps/customer/abstract_models.py](src/oscar/apps/customer/abstract_models.py)
- [src/oscar/apps/customer/alerts/receivers.py](src/oscar/apps/customer/alerts/receivers.py)
- [src/oscar/apps/customer/alerts/utils.py](src/oscar/apps/customer/alerts/utils.py)
- [src/oscar/apps/customer/alerts/views.py](src/oscar/apps/customer/alerts/views.py)
- [src/oscar/apps/customer/history.py](src/oscar/apps/customer/history.py)
- [src/oscar/apps/customer/receivers.py](src/oscar/apps/customer/receivers.py)
- [src/oscar/apps/customer/wishlists/views.py](src/oscar/apps/customer/wishlists/views.py)
- [src/oscar/apps/payment/abstract_models.py](src/oscar/apps/payment/abstract_models.py)
- [src/oscar/apps/voucher/abstract_models.py](src/oscar/apps/voucher/abstract_models.py)
- [src/oscar/apps/wishlists/abstract_models.py](src/oscar/apps/wishlists/abstract_models.py)
- [src/oscar/apps/wishlists/apps.py](src/oscar/apps/wishlists/apps.py)
- [src/oscar/apps/wishlists/forms.py](src/oscar/apps/wishlists/forms.py)
- [src/oscar/apps/wishlists/formsets.py](src/oscar/apps/wishlists/formsets.py)
- [src/oscar/apps/wishlists/models.py](src/oscar/apps/wishlists/models.py)
- [src/oscar/apps/wishlists/views.py](src/oscar/apps/wishlists/views.py)
- [src/oscar/config.py](src/oscar/config.py)
- [src/oscar/management/commands/oscar_send_alerts.py](src/oscar/management/commands/oscar_send_alerts.py)
- [src/oscar/templates/oscar/customer/alerts/message_subject.html](src/oscar/templates/oscar/customer/alerts/message_subject.html)
- [src/oscar/test/basket.py](src/oscar/test/basket.py)
- [src/oscar/test/utils.py](src/oscar/test/utils.py)
- [tests/functional/customer/test_alert.py](tests/functional/customer/test_alert.py)
- [tests/functional/customer/test_history.py](tests/functional/customer/test_history.py)
- [tests/functional/customer/test_wishlists.py](tests/functional/customer/test_wishlists.py)
- [tests/functional/test_basket.py](tests/functional/test_basket.py)
- [tests/integration/customer/test_history.py](tests/integration/customer/test_history.py)

</details>



This document details the technical implementation of customer browsing history, wishlists, and product stock alerts in Django Oscar. These features provide persistent tracking of customer interests across sessions and allow for proactive re-engagement through stock notifications.

## Customer History Tracking

Oscar tracks product browsing history using client-side cookies. This approach allows recently viewed products to be tracked for both anonymous and authenticated users without database overhead for every page view.

### CustomerHistoryManager
The core logic resides in `CustomerHistoryManager`. It manages the serialization of product IDs into a JSON-formatted cookie.

- **Storage**: Product IDs are stored in a cookie named by `settings.OSCAR_RECENTLY_VIEWED_COOKIE_NAME` [src/oscar/apps/customer/history.py:11-11]().
- **Cookie Security**: The manager applies `httponly=True` and security settings defined in `OSCAR_RECENTLY_VIEWED_COOKIE_SECURE` [src/oscar/apps/customer/history.py:12-17]().
- **Capacity**: The number of tracked products is limited by `OSCAR_RECENTLY_VIEWED_PRODUCTS` [src/oscar/apps/customer/history.py:18-18]().

### Data Flow: Product Viewing
When a product detail page is visited, the `product_viewed` signal is typically dispatched, leading to a call to `update()`.

```mermaid
sequenceDiagram
    participant U as User Agent
    participant V as ProductView
    participant M as CustomerHistoryManager
    participant DB as Database (Catalogue)

    U->>V: GET /catalogue/detail/slug_pk/
    V->>M: update(product, request, response)
    M->>M: extract(request)
    M->>M: add(ids, new_id)
    M->>U: set_cookie(OSCAR_RECENTLY_VIEWED_COOKIE_NAME, json_ids)
    
    Note over U, DB: On subsequent page load
    U->>V: GET /
    V->>M: get(request)
    M->>M: extract(request)
    M->>DB: Product.objects.browsable().in_bulk(ids)
    DB-->>M: product_dict
    M-->>V: List of Product objects (ordered)
```
Sources: [src/oscar/apps/customer/history.py:10-76]()

## Wishlists

The `wishlists` app allows authenticated users to maintain multiple lists of products. Unlike "Saved Baskets" which are part of the `basket` app's state management, wishlists are standalone entities designed for long-term storage and potential sharing.

### Wishlist Models
Wishlists are built on three primary abstract models:

1.  **`AbstractWishList`**: The container for a user's list. It uses a unique 6-character `key` for obfuscated URLs [src/oscar/apps/wishlists/abstract_models.py:30-32]().
2.  **`AbstractLine`**: Represents a specific product within a wishlist. It stores the product `title` denormalized to preserve information if the product is deleted [src/oscar/apps/wishlists/abstract_models.py:148-148]().
3.  **`AbstractWishListSharedEmail`**: Stores email addresses allowed to view "Shared" wishlists [src/oscar/apps/wishlists/abstract_models.py:168-183]().

### Visibility Levels
Oscar supports three visibility levels for wishlists:
- **Private**: Only the owner can see the list [src/oscar/apps/wishlists/abstract_models.py:38-38]().
- **Shared**: Accessible to the owner and specific users invited via email [src/oscar/apps/wishlists/abstract_models.py:40-44]().
- **Public**: Accessible to anyone with the link [src/oscar/apps/wishlists/abstract_models.py:46-46]().

Sources: [src/oscar/apps/wishlists/abstract_models.py:10-189](), [docs/source/ref/apps/wishlists.rst:5-11]()

### Wishlist Views and Permissions
Wishlist management is integrated into the customer account section.

- **`WishListDetailView`**: A `FormView` using `LineFormset` to allow quantity updates and removals [src/oscar/apps/customer/wishlists/views.py:43-91]().
- **`WishListCreateView`**: Handles creation, optionally adding a product immediately via `product_pk` [src/oscar/apps/customer/wishlists/views.py:154-176]().
- **Permission Logic**: `is_allowed_to_see(user)` checks owner status, public visibility, or email-based sharing [src/oscar/apps/wishlists/abstract_models.py:82-89]().

Sources: [src/oscar/apps/customer/wishlists/views.py:30-196]()

## Product Stock Alerts

Stock alerts allow users (anonymous or registered) to be notified when an out-of-stock product becomes available.

### ProductAlert Model
The `AbstractProductAlert` model tracks the request:
- **Statuses**: `UNCONFIRMED` (for anonymous), `ACTIVE`, `CANCELLED`, and `CLOSED` [src/oscar/apps/customer/abstract_models.py:153-158]().
- **User Association**: Links to `AUTH_USER_MODEL` or stores an `email` and a validation `key` for anonymous users [src/oscar/apps/customer/abstract_models.py:134-145]().

### The Alerts Dispatcher
The `AlertsDispatcher` handles the logic for checking stock and sending notifications.

- **Hurry Mode**: If the number of active alerts exceeds the `num_in_stock`, the dispatcher sets a `hurry` flag in the email context to encourage immediate purchase [src/oscar/apps/customer/alerts/utils.py:79-87]().
- **Notification Types**: Registered users receive both a site notification (via `Dispatcher.notify_user`) and an email. Anonymous users receive only an email [src/oscar/apps/customer/alerts/utils.py:101-122]().

### Management Command: `oscar_send_alerts`
While Oscar can trigger alerts on stock record updates via signals, the `oscar_send_alerts` command is the standard way to process alerts in bulk. It instantiates `AlertsDispatcher` and calls `send_alerts()` [src/oscar/apps/customer/alerts/utils.py:39-50]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMD["oscar_send_alerts"]
        AD["AlertsDispatcher"]
        PA["ProductAlert Model"]
        DS["Dispatcher"]
        STR["Strategy/Selector"]
    end

    subgraph "Logic Flow"
        CMD -->|calls| AD_SA["AD.send_alerts()"]
        AD_SA -->|queries| PA_ACT["ProductAlert.objects.filter(status=ACTIVE)"]
        AD_SA -->|loops products| STR_CH["STR.fetch_for_product()"]
        STR_CH -->|checks| AVAIL["availability.is_available_to_buy"]
        AVAIL -->|True| DS_SEND["DS.dispatch_user_messages()"]
        DS_SEND -->|updates| PA_CLOSE["PA.close()"]
    end
```
Sources: [src/oscar/apps/customer/alerts/utils.py:16-147](), [src/oscar/apps/customer/abstract_models.py:124-219](), [tests/functional/customer/test_alert.py:77-124]()

## Comparison of Persistence Mechanisms

| Feature | Entity | Storage | Scope | Authenticated Required? |
| :--- | :--- | :--- | :--- | :--- |
| **Browsing History** | Product IDs | Cookie | Session/Browser | No |
| **Stock Alerts** | `ProductAlert` | Database | Product specific | No (uses Email/Key) |
| **Wishlists** | `WishList` | Database | User account | Yes |
| **Saved Baskets** | `Basket` (status='Saved') | Database | Basket specific | Usually Yes |

Sources: [src/oscar/apps/customer/history.py:10-18](), [src/oscar/apps/wishlists/abstract_models.py:18-23](), [src/oscar/apps/customer/abstract_models.py:134-142](), [tests/functional/test_basket.py:28-34]()

---

# Page: Versioning and Releases

# Versioning and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.rst](CHANGELOG.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/releases/index.rst](docs/source/releases/index.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
- [docs/source/releases/v2.1.rst](docs/source/releases/v2.1.rst)
- [docs/source/releases/v3.1.rst](docs/source/releases/v3.1.rst)
- [docs/source/releases/v3.2.2.rst](docs/source/releases/v3.2.2.rst)
- [docs/source/releases/v3.2.3.rst](docs/source/releases/v3.2.3.rst)
- [docs/source/releases/v3.2.4.rst](docs/source/releases/v3.2.4.rst)
- [docs/source/releases/v3.2.rst](docs/source/releases/v3.2.rst)
- [docs/source/releases/v4.0.rst](docs/source/releases/v4.0.rst)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This page provides technical information about Django Oscar's versioning system, release cycle, and compatibility with Django and Python versions. Django Oscar follows a structured release cadence, including Long-term support (LTS) versions.

## Version Numbering Schema

Django Oscar follows a semantic versioning approach with the format `MAJOR.MINOR.PATCH` followed by an optional prerelease identifier.

```mermaid
graph TD
    ["Version Components"] --> V4["4.1.0-final"]
    V4 --> VM["Major (4): Breaking API changes"]
    V4 --> VMIN["Minor (1): New features, non-breaking"]
    V4 --> VP["Patch (0): Bug fixes only"]
    V4 --> VR["Release Type (final/alpha/beta/rc)"]
```

The version number is defined in the core `__init__.py` file:

```python
# Use 'alpha', 'beta', 'rc' or 'final' as the 4th element to indicate release type.
VERSION = (4, 1, 0, "final")
```

Sources: [src/oscar/__init__.py:1-2]()

### Version Functions

Oscar provides two utility functions to programmatically retrieve version information:

*   `get_short_version()`: Returns the `MAJOR.MINOR` string. [src/oscar/__init__.py:5-7]()
*   `get_version()`: Returns the full version string, including patch levels and prerelease tags (e.g., "4.1.0" or "4.1.0a1"). [src/oscar/__init__.py:9-21]()

## Release History

Django Oscar has evolved through several major versions. The project maintains a detailed history of release notes for every version published to PyPI.

```mermaid
timeline
    title "Django Oscar Release Timeline"
    "v1.x" : "Django 1.7-1.11 support" : "Initial stable architecture"
    "v2.x" : "Django 2.2 support" : "Python 2.7 dropped" : "AppConfig refactor"
    "v3.x" : "Django 3.2-4.2 support" : "LTS Strategy" : "JSONField migration"
    "v4.x" : "Django 4.2-6.0 support" : "Current major branch" : "Modernized CI"
```

Sources: [docs/source/releases/index.rst:7-213](), [README.rst:94-113]()

## Version Compatibility

### Django & Python Support Matrix

Compatibility is strictly enforced via the CI test matrix. Production environments are officially supported only on **PostgreSQL**.

| Oscar Version | Django Versions | Python Versions | Support Status |
| :--- | :--- | :--- | :--- |
| **4.1 (Current)** | 4.2, 5.2, 6.0 | 3.10, 3.11, 3.12, 3.13 | Active |
| **3.2 LTS** | 3.2, 4.0, 4.1, 4.2 | 3.8, 3.9, 3.10, 3.11 | Until Jan 2026 |
| **2.2 LTS** | 2.2 | 3.5, 3.6, 3.7, 3.8 | EOL (Aug 2023) |

For detailed platform constraints and the full test matrix, see [Version Compatibility](#9.1).

Sources: [README.rst:99-110](), [.github/workflows/test.yml:16-34](), [tox.ini:1-14]()

### Code-to-Environment Association

The following diagram bridges the CI configuration to the supported runtime entities:

```mermaid
graph TD
    subgraph "CI Entity Space (tox.ini / test.yml)"
        TOX["tox.ini [envlist]"]
        GHA["test.yml [matrix]"]
    end

    subgraph "Code Entity Space (src/oscar/)"
        INIT["__init__.py [VERSION]"]
        REQ["setup.py [install_requires]"]
    end

    subgraph "Runtime Space"
        PY312["Python 3.12"]
        DJ42["Django 4.2"]
        DJ52["Django 5.2"]
        PSQL["PostgreSQL 14"]
    end

    TOX --> PY312
    GHA --> DJ42
    GHA --> DJ52
    GHA --> PSQL
    INIT -.-> TOX
    REQ -.-> GHA
```

Sources: [tox.ini:1-5](), [.github/workflows/test.yml:16-44](), [src/oscar/__init__.py:2](), [setup.py:22-28]()

## Release Cycle and Maintenance

### Support Policy
Oscar designates specific releases as **Long-term support (LTS)**. These versions receive security updates and data loss bug fixes for **3 years** from their release date. [README.rst:111-113]()

### Maintenance Tools
The codebase includes a `Makefile` to streamline the release process, including translation compilation and package bundling.

```bash
# Common release commands
make compile_translations  # Generate .mo files
make package               # Build sdist and bdist_wheel
make release               # Upload to PyPI via twine
```

Sources: [Makefile:98-128]()

## Major Changes Between Versions

Each major version transition involves architectural shifts. Key milestones include:
*   **v2.0**: Significant refactor of app configuration and migration of forked apps. [docs/source/releases/v2.0.rst:11-14]()
*   **v3.1**: Decoupling of offers and vouchers.
*   **v3.2**: Migration of attribute values to `JSONField`.
*   **v4.0**: Modernization for Django 4.2+ and removal of older compatibility shims.

For a comprehensive summary of shifts in logic and model structures, see [Major Changes Between Versions](#9.2).

## Package Metadata

The project identity and version are synchronized across multiple metadata files to ensure consistency in the Node.js and Python ecosystems.

| File | Entity | Purpose |
| :--- | :--- | :--- |
| `package.json` | `"version": "4.1.0"` | Static asset versioning. [package.json:3]() |
| `setup.py` | `get_version()` | PyPI distribution versioning. [setup.py:27]() |
| `src/oscar/__init__.py` | `VERSION` | Runtime version identification. [src/oscar/__init__.py:2]() |

Sources: [package.json:1-5](), [setup.py:12-28](), [src/oscar/__init__.py:1-2]()

---

# Page: Version Compatibility

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.rst](CONTRIBUTING.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/requirements.txt](docs/requirements.txt)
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
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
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
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [src/oscar/static_src/oscar/img/ui/black.png](src/oscar/static_src/oscar/img/ui/black.png)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This document details the compatibility between Django Oscar versions and their corresponding Django and Python version requirements. Understanding these compatibility requirements is essential for maintaining your Oscar-based e-commerce project and planning upgrades.

## Overview

Django Oscar follows a versioning scheme that aligns with Django's release cycle. Each Oscar version is designed to be compatible with specific Django and Python versions. As Django and Python evolve, Oscar adapts its codebase to maintain compatibility with supported versions while dropping support for end-of-life versions.

## Current Compatibility Matrix

As of Oscar 4.1, the following compatibility matrix applies:

| Oscar Version | Django Versions | Python Versions |
|---------------|-----------------|-----------------|
| 4.1.x         | 4.2, 5.2, 6.0   | 3.10, 3.11, 3.12, 3.13 |
| 4.0.x         | 4.2, 5.2        | 3.8, 3.9, 3.10, 3.11, 3.12, 3.13 |
| 3.2.x         | 3.2, 4.0, 4.1, 4.2 | 3.8, 3.9, 3.10, 3.11 |
| 3.1.x         | 2.2, 3.1, 3.2   | 3.6, 3.7, 3.8, 3.9 |
| 2.x           | 1.11, 2.1, 2.2  | 3.5, 3.6, 3.7 |

Sources: [tox.ini:1-15](), [.github/workflows/test.yml:15-34](), [src/oscar/__init__.py:1-3]()

## Version Compatibility Diagram

```mermaid
gantt
    title Django Oscar Version Compatibility Timeline
    dateFormat  YYYY-MM
    axisFormat %Y
    
    section Oscar 4.1
    Python 3.10-3.13  :2024-10, 2026-12
    Django 4.2 LTS    :2024-10, 2026-04
    Django 5.2 LTS    :2024-10, 2027-04
    Django 6.0        :2024-12, 2027-12
    
    section Oscar 4.0
    Python 3.8-3.13  :2023-12, 2025-12
    Django 4.2 LTS   :2023-12, 2026-04
    Django 5.2 LTS   :2024-04, 2027-04
    
    section Oscar 3.2
    Python 3.8-3.11  :2022-12, 2023-12
    Django 3.2 LTS   :2022-12, 2024-04
    Django 4.0-4.2   :2022-12, 2023-12
    
    section Oscar 2.0
    Python 3.5-3.7   :2019-07, 2021-07
    Django 1.11 LTS  :2019-07, 2021-07
    Django 2.1-2.2   :2019-07, 2021-07
```

Sources: [docs/source/releases/v2.0.rst:23-28](), [docs/source/releases/v3.1.rst:14-19](), [docs/source/releases/v3.2.rst:14-20](), [tox.ini:1-7](), [.github/workflows/test.yml:21-34]()

## Testing Infrastructure

Django Oscar uses a comprehensive testing infrastructure to ensure compatibility across its supported matrix. This is managed via `tox` for local execution and GitHub Actions for CI.

### CI Test Matrix Implementation

The GitHub Actions workflow dynamically constructs a test matrix to verify combinations of Python and Django versions.

```mermaid
flowchart TD
    subgraph "CI_Environment [.github/workflows/test.yml]"
        workflow["GitHub Actions Workflow"]
        matrix["Strategy Matrix"]
        postgres["PostgreSQL Service (v14)"]
    end

    subgraph "Python_Versions"
        py10["3.10"]
        py11["3.11"]
        py12["3.12"]
        py13["3.13"]
    end

    subgraph "Django_Versions"
        dj42["Django 4.2"]
        dj52["Django 5.2"]
        dj60["Django 6.0"]
    end

    workflow --> matrix
    matrix --> py10 & py11 & py12 & py13
    matrix --> dj42 & dj52 & dj60
    
    py12 --> lint["make lint"]
    py12 --> sandbox["make sandbox"]
    
    matrix -.-> exclude["Exclusions (e.g. DJ 6.0 < PY 3.12)"]
```

Sources: [.github/workflows/test.yml:14-45](), [tox.ini:1-15](), [Makefile:69-82]()

## Platform and Database Support

While Oscar is tested on multiple platforms, there are specific constraints for production environments.

### Database Constraints
* **Production**: PostgreSQL is the only officially supported and recommended database for production use. The CI suite runs against `postgres:14` [.github/workflows/test.yml:36-37]().
* **Development/Testing**: SQLite is supported for local development and is the default for the sandbox environment [sandbox/settings.py:18-22]().

### Static Assets & Frontend
Oscar's frontend depends on specific Node.js versions for building assets.
* **Node.js**: The build pipeline uses `gulp` and `sass` [package.json:13-25]().
* **CI Target**: GitHub Actions currently targets Node `20` [.github/workflows/test.yml:90]().

## Versioning Implementation

Oscar's version is defined as a tuple in the core package, which is then formatted for `setuptools` and documentation.

```mermaid
flowchart LR
    init["oscar/__init__.py"] -- "VERSION = (4, 1, 0, 'final')" --> get_v["get_version()"]
    get_v -- "Returns '4.1.0'" --> setup["setup.py"]
    setup -- "version=get_version()" --> pypi["PyPI Release"]
    
    init -- "INSTALLED_APPS" --> shop_config["oscar.config.Shop"]
```

Sources: [src/oscar/__init__.py:1-22](), [setup.py:12-28]()

### How to Check Version
In any Oscar environment, the version can be retrieved via the `get_version` utility:
```python
import oscar
print(oscar.get_version())
```
[src/oscar/__init__.py:9-21]()

## Historical Compatibility Milestones

* **Oscar 4.0**: Required Django 4.2+ and introduced support for Django 5.2.
* **Oscar 2.0**: Dropped support for Python 2.7 and 3.4. Required Python 3.5+ [docs/source/releases/v2.0.rst:25-29]().
* **Oscar 1.6**: The last version to support Python 2.7 and Django 1.8-1.11 [docs/source/releases/index.rst:79-93]().

## Dependencies Compatibility

Oscar relies on several third-party libraries that must remain compatible with the chosen Django version:

| Library | Version/Requirement | Purpose |
|---------|---------------------|---------|
| `django-treebeard` | Required | Category tree management [src/oscar/__init__.py:66]() |
| `django-haystack` | Required | Search abstraction [src/oscar/__init__.py:65]() |
| `django-tables2` | Required | Dashboard table rendering [src/oscar/__init__.py:67]() |
| `sorl-thumbnail` | Optional | Default image processing [docs/source/internals/getting_started.rst:41-45]() |
| `bootstrap` | `^4.6.2` | Dashboard UI components [package.json:10]() |
| `jquery` | `^3.7.1` | Dashboard interactions [package.json:19]() |

Sources: [src/oscar/__init__.py:63-68](), [package.json:8-31](), [docs/source/internals/getting_started.rst:125-131]()

---

# Page: Major Changes Between Versions

# Major Changes Between Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/howto/use_a_custom_user_model.rst](docs/source/howto/use_a_custom_user_model.rst)
- [docs/source/internals/contributing/coding-style.rst](docs/source/internals/contributing/coding-style.rst)
- [docs/source/internals/contributing/running-tests.rst](docs/source/internals/contributing/running-tests.rst)
- [docs/source/internals/contributing/writing-documentation.rst](docs/source/internals/contributing/writing-documentation.rst)
- [docs/source/releases/index.rst](docs/source/releases/index.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v0.5.rst](docs/source/releases/v0.5.rst)
- [docs/source/releases/v1.0.1.rst](docs/source/releases/v1.0.1.rst)
- [docs/source/releases/v1.0.2.rst](docs/source/releases/v1.0.2.rst)
- [docs/source/releases/v1.0.rst](docs/source/releases/v1.0.rst)
- [docs/source/releases/v1.1.rst](docs/source/releases/v1.1.rst)
- [docs/source/releases/v1.2.1.rst](docs/source/releases/v1.2.1.rst)
- [docs/source/releases/v1.2.2.rst](docs/source/releases/v1.2.2.rst)
- [docs/source/releases/v1.2.rst](docs/source/releases/v1.2.rst)
- [docs/source/releases/v1.3.rst](docs/source/releases/v1.3.rst)
- [docs/source/releases/v2.0.rst](docs/source/releases/v2.0.rst)
- [docs/source/releases/v2.1.rst](docs/source/releases/v2.1.rst)
- [docs/source/releases/v3.1.rst](docs/source/releases/v3.1.rst)
- [docs/source/releases/v3.2.2.rst](docs/source/releases/v3.2.2.rst)
- [docs/source/releases/v3.2.3.rst](docs/source/releases/v3.2.3.rst)
- [docs/source/releases/v3.2.4.rst](docs/source/releases/v3.2.4.rst)
- [docs/source/releases/v3.2.rst](docs/source/releases/v3.2.rst)
- [docs/source/releases/v4.0.rst](docs/source/releases/v4.0.rst)
- [docs/source/topics/deploying.rst](docs/source/topics/deploying.rst)
- [docs/source/topics/upgrading.rst](docs/source/topics/upgrading.rst)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sandbox/settings.py](sandbox/settings.py)
- [sandbox/urls.py](sandbox/urls.py)
- [setup.py](setup.py)
- [src/oscar/__init__.py](src/oscar/__init__.py)
- [src/oscar/templates/oscar/dashboard/ranges/range_product_list.html](src/oscar/templates/oscar/dashboard/ranges/range_product_list.html)
- [tests/settings.py](tests/settings.py)
- [tox.ini](tox.ini)

</details>



This document summarizes the significant architectural and feature changes between different Django Oscar versions. It serves as a reference when planning upgrades from one version to another. For specific installation instructions, see [Installation and Setup](#1.1).

## Version Timeline and Compatibility

The following diagram shows the progression of Oscar versions and their compatibility with Django and Python versions. Note that recent versions have moved to a modern Django 4.2+ requirement.

```mermaid
graph LR
    v21["Oscar 2.1
    Django 2.2, 3.0
    Python 3.5-3.8"] --> v31["Oscar 3.1
    Django 3.2, 4.0
    Python 3.7-3.10"]
    v31 --> v32["Oscar 3.2 (LTS)
    Django 3.2, 4.0
    Python 3.7-3.10"]
    v32 --> v40["Oscar 4.0
    Django 4.2
    Python 3.8-3.11"]
    v40 --> v41["Oscar 4.1
    Django 4.2, 5.2
    Python 3.10-3.13"]
```

Sources: [docs/source/releases/v2.1.rst:14-22](), [docs/source/releases/v3.1.rst:15-25](), [docs/source/releases/v3.2.rst:18-28](), [docs/source/releases/v4.0.rst:16-26](), [src/oscar/__init__.py:2-2](), [tox.ini:1-3]()

## Core Architecture Evolution

This diagram illustrates how key architectural components have evolved across recent versions, highlighting the shift toward JSON storage and offer decoupling:

```mermaid
graph TD
    subgraph "Core Architecture Evolution"
        customerComm["Customer-based Communications (pre-2.1)"] --> commApp["Dedicated Communication App (2.1)"]
        offerVoucher["Offer-Voucher Coupling (pre-3.1)"] --> decoupledOffers["Offer/Voucher Decoupling (3.1)"]
        pickledData["Pickled Metadata (pre-3.2)"] --> jsonField["JSONField Migration (3.2)"]
        legacyDjango["Django < 4.2 (pre-4.0)"] --> modernDjango["Django 4.2+ Requirement (4.0)"]
    end
```

Sources: [docs/source/releases/v2.1.rst:57-101](), [docs/source/releases/v3.1.rst:38-45](), [docs/source/releases/v3.2.rst:44-52](), [docs/source/releases/v4.0.rst:16-26]()

## Oscar 2.1 (July 2020)

### Major Changes

#### New communication app
A new `communication` app was introduced to provide a centralized point for all communications, replacing the legacy notification system in the `customer` app.

```mermaid
graph TD
    subgraph "Communication Architecture"
        commApp["oscar.apps.communication.apps.CommunicationConfig"]
        dispatcher["oscar.apps.communication.utils.Dispatcher"]
        customerDisp["oscar.apps.customer.utils.CustomerDispatcher"]
        
        dispatcher --> email["Email"]
        dispatcher --> notification["oscar.apps.communication.models.Notification"]
        
        customerDisp --> dispatcher
    end
```

Sources: [src/oscar/__init__.py:40-40](), [docs/source/releases/v2.1.rst:57-101]()

## Oscar 3.1 (March 2022)

### Major Changes

#### Offer and Voucher Decoupling
Previously, `ConditionalOffer` and `Voucher` were tightly coupled. In 3.1, the relationship was refactored to allow more flexible offer application. The `Applicator` class was updated to handle these decoupled entities separately during the basket pricing process.

#### Support for Django 4.0
This version introduced support for Django 4.0 and Python 3.10, while maintaining compatibility with Django 3.2 LTS.

Sources: [docs/source/releases/v3.1.rst:15-45]()

## Oscar 3.2 (LTS) (June 2022)

### Major Changes

#### JSONField Migration
A significant architectural shift occurred in how metadata and attribute values are stored. Oscar migrated from using `PickledObjectField` (which posed security and portability risks) to standard Django `JSONField`. This affected:
- `catalogue.ProductAttributeValue`
- `basket.Line` (attributes/metadata)
- `order.Line` (attributes/metadata)

#### Performance Improvements
Optimizations were made to the `Applicator` to reduce database queries when checking offer availability for large baskets.

Sources: [docs/source/releases/v3.2.rst:18-60]()

## Oscar 4.0 (May 2023)

### Major Changes

#### Django 4.2+ Requirement
Oscar 4.0 dropped support for all Django versions prior to 4.2 LTS. This allowed the codebase to adopt modern Django features, including improved `STORAGES` settings and `BigAutoField` as the default for primary keys.

#### Removal of Deprecated Code
Legacy code deprecated in the 3.x series, including old `get_class` paths and legacy communication utilities, was removed to streamline the framework.

Sources: [docs/source/releases/v4.0.rst:16-50](), [sandbox/settings.py:106-117]()

## Oscar 4.1 (Current)

### Major Changes

#### Django 5.2 and Python 3.13 Support
Oscar 4.1 focuses on compatibility with the latest ecosystem, supporting Python 3.13 and the upcoming Django 5.2.

#### Static Asset Pipeline
The static asset build process was modernized, using `gulp` and `npm` to manage Bootstrap 4 and FontAwesome assets. The `BuildNPM` class in `setup.py` ensures assets are built during package installation.

```mermaid
graph LR
    subgraph "Asset Build Pipeline"
        npm["npm install"] --> gulp["gulp build"]
        gulp --> sass["gulp-sass"]
        gulp --> concat["gulp-concat"]
        sass --> static["src/oscar/static/"]
    end
```

Sources: [package.json:8-36](), [setup.py:15-25](), [tox.ini:1-3]()

## Compatibility Matrix (Recent Versions)

| Oscar Version | Django Versions | Python Versions | End of Support |
|---------------|-----------------|-----------------|----------------|
| 3.2 LTS       | 3.2, 4.0        | 3.7 - 3.10      | Jan 2026       |
| 4.0           | 4.2             | 3.8 - 3.11      | -              |
| 4.1           | 4.2, 5.2, 6.0   | 3.10 - 3.14     | -              |

Sources: [README.rst:94-114](), [.github/workflows/test.yml:18-34](), [tox.ini:1-3]()

## Domain Model Evolution

### Communication & Surcharges

```mermaid
graph LR
    subgraph "v2.1 to v4.1 Evolution"
        order["oscar.apps.order.models.Order"]
        surcharge["oscar.apps.order.models.Surcharge"]
        comm["oscar.apps.communication.models.CommunicationEventType"]
        
        order --- surcharge
        order --- comm
    end
```

Sources: [src/oscar/__init__.py:40-45](), [docs/source/releases/v2.1.rst:25-32]()

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gulpfile.js/subtasks/copy.js](gulpfile.js/subtasks/copy.js)
- [src/oscar/apps/dashboard/apps.py](src/oscar/apps/dashboard/apps.py)
- [src/oscar/apps/dashboard/nav.py](src/oscar/apps/dashboard/nav.py)
- [src/oscar/apps/dashboard/views.py](src/oscar/apps/dashboard/views.py)
- [src/oscar/templates/oscar/base.html](src/oscar/templates/oscar/base.html)
- [src/oscar/templates/oscar/customer/order/order_list.html](src/oscar/templates/oscar/customer/order/order_list.html)
- [src/oscar/templates/oscar/dashboard/layout.html](src/oscar/templates/oscar/dashboard/layout.html)
- [src/oscar/templates/oscar/dashboard/login.html](src/oscar/templates/oscar/dashboard/login.html)
- [src/oscar/templates/oscar/layout.html](src/oscar/templates/oscar/layout.html)
- [tests/functional/dashboard/test_dashboard.py](tests/functional/dashboard/test_dashboard.py)
- [tests/integration/dashboard/test_nav.py](tests/integration/dashboard/test_nav.py)

</details>



The Oscar dashboard is the primary administrative interface for managing the e-commerce platform. Unlike the standard Django Admin, the Oscar dashboard is a custom-built, feature-rich management suite designed for both staff members and fulfillment partners. It provides specialized interfaces for catalogue management, order fulfillment, marketing promotions, and reporting.

The dashboard is built using a modular architecture where the main `dashboard` app acts as a container for several sub-apps, each responsible for a specific domain (e.g., `catalogue_dashboard`, `orders_dashboard`).

### Dashboard Structure and Permissions

The dashboard employs a tiered permission model. Access is generally controlled via the `dashboard_access` permission, which distinguishes between global staff and partner-linked users [src/oscar/apps/dashboard/apps.py:16-24]().

*   **Staff Users:** Have full access to all dashboard modules including reports, user management, and global site settings [src/oscar/apps/dashboard/views.py:39-42]().
*   **Partner Users:** Access is restricted to data associated with their specific `Partner` record. For example, a partner user only sees orders containing their products and stock alerts for their own stock records [src/oscar/apps/dashboard/views.py:122-133]().

#### Navigation and Routing
Navigation is dynamically generated based on the `OSCAR_DASHBOARD_NAVIGATION` setting and the `nav.py` menu system. Each node in the navigation tree can have an `access_fn` to determine visibility based on the current user's permissions [src/oscar/apps/dashboard/nav.py:14-50]().

**Dashboard Component Mapping**

| Code Entity | Role |
| :--- | :--- |
| `OscarDashboardConfig` | Base configuration class for dashboard sub-apps [src/oscar/core/application.py:1-20](). |
| `IndexView` | Provides the main dashboard landing page with statistical reports [src/oscar/apps/dashboard/views.py:29-49](). |
| `DashboardPermission` | Utility for defining and checking dashboard-specific permissions [src/oscar/apps/dashboard/apps.py:17-17](). |
| `nav.py` | Defines the `Node` class used to build the sidebar/top-nav hierarchy [src/oscar/apps/dashboard/nav.py:14-14](). |

For a deep dive into the underlying mechanics, see [Dashboard Architecture and Navigation](#10.1).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:9-67]()
- [src/oscar/apps/dashboard/views.py:29-178]()
- [src/oscar/apps/dashboard/nav.py:14-118]()

---

### Catalogue and Offer Management

The catalogue dashboard is the interface for the product information management (PIM) system. It allows administrators to manage the complex relationships between products, their classes, attributes, and categories.

The Offer dashboard provides a wizard-based interface for creating `ConditionalOffer` objects, managing `Range` definitions (sets of products eligible for discounts), and uploading bulk product files for offer targeting.

**Catalogue and Offer Entities**
```mermaid
graph TD
    subgraph "Catalogue Dashboard"
        ProductView["ProductListView"] --> ProductForm["ProductForm"]
        ProductForm --> Attr["ProductAttributes"]
        CatView["CategoryListView"] --> CatForm["CategoryForm"]
    end

    subgraph "Offer Dashboard"
        OfferWizard["OfferCreateWizard"] --> Cond["Condition"]
        OfferWizard --> Ben["Benefit"]
        RangeView["RangeListView"] --> RangeForm["RangeForm"]
    end

    ProductView -.->|Manages| Product["catalogue.Product"]
    OfferWizard -.->|Creates| Offer["offer.ConditionalOffer"]
```

For details on managing products and discounts, see [Catalogue and Offer Dashboard](#10.2).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:31-38]()
- [src/oscar/apps/dashboard/views.py:19-23]()

---

### Orders, Vouchers, and Users

The fulfillment and customer service aspects of the dashboard focus on order processing and user interaction. The `orders_dashboard` provides a comprehensive search and detail view for every order placed on the system, allowing staff to trigger status changes and shipping events.

*   **Orders:** Management of the `Order` lifecycle, including status updates (e.g., from "Ordered" to "Shipped") and address corrections [src/oscar/apps/dashboard/views.py:114-115]().
*   **Vouchers:** Creation of `Voucher` and `VoucherSet` instances, which are essentially "keys" that activate specific `ConditionalOffers`.
*   **Users:** View and manage customer accounts, including their order history and active alerts.
*   **Reports:** A reporting engine that generates CSV or HTML reports for sales, stock levels, and voucher usage.

**Order Fulfillment Flow**
```mermaid
sequenceDiagram
    participant U as Dashboard User
    participant OV as OrderListView
    participant OD as OrderDetailView
    participant OM as Order Model

    U->>OV: Search for Order
    OV->>U: Display Results
    U->>OD: Select Order
    OD->>OM: Fetch status_pipeline
    U->>OD: Trigger Status Change
    OD->>OM: set_status()
```

For details on fulfillment, customer management, and reporting, see [Orders, Vouchers, and Users Dashboard](#10.3).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:33-40]()
- [src/oscar/apps/dashboard/views.py:162-172]()
- [src/oscar/templates/oscar/dashboard/layout.html:23-53]()

---

# Page: Dashboard Architecture and Navigation

# Dashboard Architecture and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/dashboard/apps.py](src/oscar/apps/dashboard/apps.py)
- [src/oscar/apps/dashboard/nav.py](src/oscar/apps/dashboard/nav.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/dashboard/views.py](src/oscar/apps/dashboard/views.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [src/oscar/static_src/oscar/js/oscar/dashboard.js](src/oscar/static_src/oscar/js/oscar/dashboard.js)
- [src/oscar/static_src/oscar/scss/dashboard/base.scss](src/oscar/static_src/oscar/scss/dashboard/base.scss)
- [src/oscar/static_src/oscar/scss/page/plugins.scss](src/oscar/static_src/oscar/scss/page/plugins.scss)
- [src/oscar/static_src/oscar/scss/page/product_lists.scss](src/oscar/static_src/oscar/scss/page/product_lists.scss)
- [src/oscar/templates/oscar/catalogue/partials/add_to_wishlist.html](src/oscar/templates/oscar/catalogue/partials/add_to_wishlist.html)
- [src/oscar/templates/oscar/customer/address/address_delete.html](src/oscar/templates/oscar/customer/address/address_delete.html)
- [src/oscar/templates/oscar/customer/address/address_form.html](src/oscar/templates/oscar/customer/address/address_form.html)
- [src/oscar/templates/oscar/customer/profile/profile_form.html](src/oscar/templates/oscar/customer/profile/profile_form.html)
- [src/oscar/templates/oscar/dashboard/catalogue/product_class_list.html](src/oscar/templates/oscar/dashboard/catalogue/product_class_list.html)
- [src/oscar/templates/oscar/dashboard/index.html](src/oscar/templates/oscar/dashboard/index.html)
- [src/oscar/templates/oscar/dashboard/login.html](src/oscar/templates/oscar/dashboard/login.html)
- [src/oscar/templates/oscar/dashboard/orders/order_list.html](src/oscar/templates/oscar/dashboard/orders/order_list.html)
- [src/oscar/templates/oscar/dashboard/partials/bulk_actions.html](src/oscar/templates/oscar/dashboard/partials/bulk_actions.html)
- [src/oscar/views/generic.py](src/oscar/views/generic.py)
- [tests/functional/dashboard/test_dashboard.py](tests/functional/dashboard/test_dashboard.py)
- [tests/functional/dashboard/test_order.py](tests/functional/dashboard/test_order.py)
- [tests/integration/dashboard/test_nav.py](tests/integration/dashboard/test_nav.py)

</details>



The Oscar dashboard is a comprehensive administrative interface designed to replace the standard Django admin for store management. It provides a structured environment for managing the product catalogue, orders, stock, fulfillment partners, and promotions. The architecture is modular, relying on a central navigation system and a permission model that supports both staff and partner-level access.

## Core Architecture

The dashboard is organized as a collection of sub-apps, orchestrated by the main dashboard app. The configuration and URL routing are handled by `OscarDashboardConfig`.

### OscarDashboardConfig
The `OscarDashboardConfig` class in `src/oscar/apps/dashboard/apps.py` serves as the entry point for the dashboard application. It defines the URL patterns for the dashboard and its sub-apps (catalogue, orders, partners, etc.).

### Navigation System
The dashboard navigation is dynamically generated based on the `OSCAR_DASHBOARD_NAVIGATION` setting.

*   **Setting:** `OSCAR_DASHBOARD_NAVIGATION` is a list of dictionaries defining labels, icons, URL names, and child nodes [src/oscar/defaults.py:105-226]().
*   **Menu Creation:** The function `create_menu` in `src/oscar/apps/dashboard/nav.py` processes this setting to build the navigation tree.
*   **Access Control:** Each node in the navigation can have an `access_fn`. If not provided, it defaults to the function defined in `OSCAR_DASHBOARD_DEFAULT_ACCESS_FUNCTION`, which is `oscar.apps.dashboard.nav.default_access_fn` [src/oscar/defaults.py:227-227](). This function ensures that users only see menu items they have permission to access [docs/source/ref/settings.rst:143-150]().

### Permission Model
Oscar supports two primary levels of dashboard access:
1.  **Staff Access:** Users with `is_staff=True` have full access to all dashboard views [docs/source/ref/apps/dashboard.rst:14-14]().
2.  **Partner Access:** Non-staff users can be granted access via the `partner.dashboard_access` permission. This limits their view to data associated with the `Partner` instances they are linked to via the `Partner.users` field [docs/source/ref/apps/dashboard.rst:15-23]().

**Sources:**
*   [src/oscar/apps/dashboard/apps.py]()
*   [src/oscar/apps/dashboard/nav.py]()
*   [src/oscar/defaults.py:105-227]()
*   [docs/source/ref/settings.rst:132-150]()
*   [docs/source/ref/apps/dashboard.rst:12-42]()

---

## Dashboard Navigation Logic

The following diagram illustrates how the navigation menu is constructed and filtered based on user permissions.

### Logic: Navigation Menu Generation
```mermaid
graph TD
    A["Request to Dashboard"] --> B["oscar.apps.dashboard.nav.create_menu(user)"]
    B --> C["Load OSCAR_DASHBOARD_NAVIGATION Setting"]
    C --> D{{"Iterate Nodes"}}
    D --> E{{"Check node['access_fn'](user)"}}
    E -- "True" --> F["Include in Menu"]
    E -- "False" --> G["Exclude from Menu"]
    F --> H["Render Template oscar/dashboard/layout.html"]
```
**Sources:**
*   [src/oscar/apps/dashboard/nav.py]()
*   [src/oscar/defaults.py:105-226]()
*   [docs/source/ref/settings.rst:143-150]()

---

## Key Components and Views

### Dashboard Index and Login
*   **IndexView:** Located at `oscar.apps.dashboard.views.IndexView`. It provides a summary of store performance, including order statistics, revenue reports, and stock alerts [src/oscar/apps/dashboard/views.py:29-173]().
    *   It differentiates between staff and partners: partners only see stats for their own products and orders [src/oscar/apps/dashboard/views.py:122-133]().
    *   It utilizes `get_hourly_report` to generate revenue data for the last 24 hours [src/oscar/apps/dashboard/views.py:58-109]().
*   **Login View:** The dashboard uses a specific login view (often a subclass of Django's `LoginView`) to ensure administrative users are directed to the correct interface [src/oscar/apps/dashboard/views.py:7-8]().

### Base Classes and Mixins
To maintain consistency across various sub-dashboards, Oscar provides several generic utilities:

| Class/Mixin | File Path | Purpose |
| :--- | :--- | :--- |
| `PostActionMixin` | `src/oscar/views/generic.py` | Forwards POST requests with an `action` key to `do_{action}` methods [src/oscar/views/generic.py:11-39](). |
| `BulkEditMixin` | `src/oscar/views/generic.py` | Handles operations on multiple objects selected via checkboxes in a table [src/oscar/views/generic.py:41-100](). |
| `ObjectLookupView` | `src/oscar/views/generic.py` | Provides a JSON API for searching and selecting objects, used by Select2 widgets [src/oscar/views/generic.py:101-160](). |

### Dashboard Tables
The dashboard heavily utilizes `django-tables2` for displaying data. The `DashboardTable` base class (found in sub-apps like `catalogue` or `orders`) typically includes standard styling and pagination consistent with `OSCAR_DASHBOARD_ITEMS_PER_PAGE` [src/oscar/defaults.py:54-54]().

**Sources:**
*   [src/oscar/apps/dashboard/views.py:29-173]()
*   [src/oscar/views/generic.py:11-160]()
*   [src/oscar/defaults.py:54-54]()

---

## Code-to-Entity Mapping

This diagram bridges the conceptual dashboard areas to the specific code entities that implement them.

### Mapping: Dashboard Domains to Code Entities
```mermaid
graph LR
    subgraph "Navigation Concepts"
        NAV["OSCAR_DASHBOARD_NAVIGATION"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "Dashboard App"
            Config["oscar.apps.dashboard.apps.OscarDashboardConfig"]
            Index["oscar.apps.dashboard.views.IndexView"]
            NavLogic["oscar.apps.dashboard.nav.create_menu"]
        end
        
        subgraph "Common Utilities"
            Bulk["oscar.views.generic.BulkEditMixin"]
            Post["oscar.views.generic.PostActionMixin"]
        end
        
        subgraph "Permissions"
            Perm["partner.dashboard_access"]
        end
    end

    NAV --> NavLogic
    NavLogic --> Index
    Index --> Perm
    Bulk -.-> "OrderListView"
    Post -.-> "OrderDetailView"
```
**Sources:**
*   [src/oscar/apps/dashboard/apps.py]()
*   [src/oscar/apps/dashboard/views.py]()
*   [src/oscar/apps/dashboard/nav.py]()
*   [src/oscar/views/generic.py]()
*   [docs/source/ref/apps/dashboard.rst]()

---

## Partner-Scoped Data Flow

When a non-staff user with `dashboard_access` logs in, the system filters data at the queryset level to ensure multi-tenancy.

### Logic: Data Filtering for Partners
```mermaid
sequenceDiagram
    participant U as Partner User
    participant V as IndexView.get_stats()
    participant P as Partner Model
    participant O as Order QuerySet

    U->>V: Access Dashboard Index
    V->>P: user.partners.values_list('id')
    P-->>V: List of Partner IDs
    V->>O: orders.filter(lines__partner_id__in=ids)
    O-->>V: Filtered Orders
    V-->>U: Render Statistics for specific Partner
```
**Sources:**
*   [src/oscar/apps/dashboard/views.py:122-133]()
*   [docs/source/ref/apps/dashboard.rst:25-40]()

## Frontend and Assets
The dashboard uses a specific set of styles and scripts distinct from the storefront:
*   **Javascript:** `src/oscar/static_src/oscar/js/oscar/dashboard.js` handles widgets like date pickers, Select2 initializations, and dynamic formsets for product images [src/oscar/static_src/oscar/js/oscar/dashboard.js:73-149]().
*   **Styles:** Dashboard-specific SCSS is located in `src/oscar/static_src/oscar/scss/dashboard/`, providing the layout for the sidebar and administrative tables.

**Sources:**
*   [src/oscar/static_src/oscar/js/oscar/dashboard.js]()
*   [src/oscar/static_src/oscar/scss/dashboard/base.scss]()

---

# Page: Catalogue and Offer Dashboard

# Catalogue and Offer Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/oscar/apps/dashboard/catalogue/forms.py](src/oscar/apps/dashboard/catalogue/forms.py)
- [src/oscar/apps/dashboard/catalogue/mixins.py](src/oscar/apps/dashboard/catalogue/mixins.py)
- [src/oscar/apps/dashboard/catalogue/tables.py](src/oscar/apps/dashboard/catalogue/tables.py)
- [src/oscar/apps/dashboard/catalogue/views.py](src/oscar/apps/dashboard/catalogue/views.py)
- [src/oscar/apps/dashboard/offers/forms.py](src/oscar/apps/dashboard/offers/forms.py)
- [src/oscar/apps/dashboard/offers/views.py](src/oscar/apps/dashboard/offers/views.py)
- [src/oscar/apps/dashboard/offers/wizard_views.py](src/oscar/apps/dashboard/offers/wizard_views.py)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [src/oscar/templates/oscar/dashboard/catalogue/category_list.html](src/oscar/templates/oscar/dashboard/catalogue/category_list.html)
- [src/oscar/templates/oscar/dashboard/catalogue/category_row_checkbox.html](src/oscar/templates/oscar/dashboard/catalogue/category_row_checkbox.html)
- [src/oscar/templates/oscar/dashboard/catalogue/category_table.html](src/oscar/templates/oscar/dashboard/catalogue/category_table.html)
- [src/oscar/templates/oscar/dashboard/catalogue/product_list.html](src/oscar/templates/oscar/dashboard/catalogue/product_list.html)
- [src/oscar/templates/oscar/dashboard/catalogue/product_row_checkbox.html](src/oscar/templates/oscar/dashboard/catalogue/product_row_checkbox.html)
- [src/oscar/templates/oscar/dashboard/catalogue/product_table.html](src/oscar/templates/oscar/dashboard/catalogue/product_table.html)
- [src/oscar/templates/oscar/dashboard/offers/offer_list.html](src/oscar/templates/oscar/dashboard/offers/offer_list.html)
- [src/oscar/templates/oscar/dashboard/vouchers/voucher_delete.html](src/oscar/templates/oscar/dashboard/vouchers/voucher_delete.html)
- [src/oscar/test/testcases.py](src/oscar/test/testcases.py)
- [tests/functional/dashboard/test_catalogue.py](tests/functional/dashboard/test_catalogue.py)
- [tests/functional/dashboard/test_catalogue_option.py](tests/functional/dashboard/test_catalogue_option.py)
- [tests/functional/dashboard/test_catalogue_option_group.py](tests/functional/dashboard/test_catalogue_option_group.py)
- [tests/functional/dashboard/test_category.py](tests/functional/dashboard/test_category.py)
- [tests/functional/dashboard/test_offer.py](tests/functional/dashboard/test_offer.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/dashboard/test_offer_forms.py](tests/integration/dashboard/test_offer_forms.py)
- [tests/integration/dashboard/test_offer_views.py](tests/integration/dashboard/test_offer_views.py)
- [tests/integration/dashboard/test_permissions.py](tests/integration/dashboard/test_permissions.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)

</details>



The Catalogue and Offer dashboards provide administrative interfaces for managing the core commercial entities of a Django Oscar project. These include products, categories, and attributes, as well as the promotional engine consisting of conditional offers and product ranges.

## Catalogue Management

Catalogue management is centered in `oscar.apps.dashboard.catalogue.views`. It utilizes `django-tables2` for list views and complex formsets for handling the EAV (Entity-Attribute-Value) product attribute system.

### Product Management
The `ProductListView` [src/oscar/apps/dashboard/catalogue/views.py:82-84]() serves as the primary entry point. It supports filtering by UPC and Title [src/oscar/apps/dashboard/catalogue/views.py:129-181]() and integrates with `PartnerProductFilterMixin` to restrict visibility for partner-specific users [src/oscar/apps/dashboard/catalogue/views.py:66-69]().

Creating a product is a two-step process:
1.  **Selection**: `ProductCreateRedirectView` uses `ProductClassSelectForm` to determine the `ProductClass` [src/oscar/apps/dashboard/catalogue/views.py:184-204]().
2.  **Creation**: `ProductCreateUpdateView` dynamically builds the form based on the selected `ProductClass` [src/oscar/apps/dashboard/catalogue/views.py:221-221]().

### Attribute and EAV Handling
The `ProductForm` [src/oscar/apps/dashboard/catalogue/forms.py:204-204]() dynamically generates fields for attributes defined on the `ProductClass`. It uses a mapping of attribute types to field factories [src/oscar/apps/dashboard/catalogue/forms.py:205-217]():

| Attribute Type | Form Field Factory |
| :--- | :--- |
| `text` | `_attr_text_field` |
| `richtext` | `_attr_textarea_field` |
| `integer` | `_attr_integer_field` |
| `boolean` | `_attr_boolean_field` |
| `date` | `_attr_date_field` |
| `option` | `_attr_option_field` |
| `multi_option` | `_attr_multi_option_field` |

### Code-to-Entity Mapping: Catalogue Dashboard
Title: Catalogue Dashboard View Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        P_List["Product List"]
        P_Edit["Product Editor"]
        C_List["Category Tree"]
    end

    subgraph "Code Entity Space"
        ProductListView["ProductListView (views.py:82)"]
        ProductCreateUpdateView["ProductCreateUpdateView (views.py:221)"]
        CategoryListView["CategoryListView (views.py:603)"]
        
        ProductForm["ProductForm (forms.py:204)"]
        ProductTable["ProductTable (tables.py:18)"]
        CategoryForm["CategoryForm (forms.py:62)"]
    end

    P_List --> ProductListView
    ProductListView --> ProductTable
    P_Edit --> ProductCreateUpdateView
    ProductCreateUpdateView --> ProductForm
    C_List --> CategoryListView
    CategoryListView --> CategoryForm
```
**Sources:** [src/oscar/apps/dashboard/catalogue/views.py:82-221](), [src/oscar/apps/dashboard/catalogue/forms.py:62-204](), [src/oscar/apps/dashboard/catalogue/tables.py:18-18]().

---

## Offer Management

The Offer Dashboard manages `ConditionalOffer` objects. Because offers involve complex relations between Benefits, Conditions, and Restrictions, Oscar uses a Wizard-style multi-step form.

### The Offer Wizard
The wizard is implemented via `OfferWizardStepView` [src/oscar/apps/dashboard/offers/views.py:36-36](). It breaks offer creation into four distinct steps:

1.  **Metadata**: Name, description, and `offer_type` (Site, Voucher, User, or Session) [src/oscar/apps/dashboard/offers/views.py:125-137]().
2.  **Benefit**: The incentive (e.g., 10% discount) [src/oscar/apps/dashboard/offers/views.py:139-153]().
3.  **Condition**: What the customer must do (e.g., spend £50) [src/oscar/apps/dashboard/offers/views.py:155-166]().
4.  **Restrictions**: Dates, usage limits, and priority [src/oscar/apps/dashboard/offers/views.py:167-184]().

### Conditional Offer Types
The `MetaDataForm` [src/oscar/apps/dashboard/offers/forms.py:26-26]() allows selecting the offer type. Types are limited by the `OSCAR_OFFERS_IMPLEMENTED_TYPES` setting [src/oscar/apps/dashboard/offers/forms.py:21-21]().

**Sources:** [src/oscar/apps/dashboard/offers/views.py:125-184](), [src/oscar/apps/dashboard/offers/forms.py:21-31]().

---

## Range Management

Ranges define the set of products a condition or benefit applies to. The dashboard supports complex inclusion and exclusion logic.

### Range Product Selection
`RangeProductListView` [src/oscar/apps/dashboard/ranges/views.py:97-97]() allows administrators to manage products within a range through:
*   **Manual Assignment**: Adding products via a search query [src/oscar/apps/dashboard/ranges/views.py:177-188]().
*   **Bulk Upload**: Uploading a CSV/text file of UPCs to include or exclude products [src/oscar/apps/dashboard/ranges/views.py:112-118]().
*   **Category/Class Inclusion**: Ranges can also be defined by including entire categories or product classes [src/oscar/apps/offer/abstract_models.py:23-28]().

### Data Flow: Offer and Range Interaction
Title: Offer Creation and Range Assignment Data Flow
```mermaid
sequenceDiagram
    participant User as Admin User
    participant Wizard as OfferWizardStepView
    participant RangeView as RangeProductListView
    participant DB as Database (Range/Offer Models)

    User->>Wizard: Step 1: Set Metadata (Name, Type)
    User->>Wizard: Step 2: Set Benefit (Value, Range)
    Wizard->>DB: Fetch Available Ranges
    User->>Wizard: Step 3: Set Condition (Value, Range)
    User->>Wizard: Step 4: Set Restrictions
    Wizard->>DB: Save ConditionalOffer
    
    User->>RangeView: Manage Products in Range
    RangeView->>DB: Save RangeProduct (Link Product to Range)
```
**Sources:** [src/oscar/apps/dashboard/offers/views.py:125-184](), [src/oscar/apps/dashboard/ranges/views.py:97-134]().

---

## Technical Implementation Details

### Data Models
*   **`ConditionalOffer`**: The top-level container linking a `Condition` and a `Benefit` [src/oscar/apps/offer/abstract_models.py:91-91]().
*   **`Range`**: A collection of products, categories, or classes [src/oscar/apps/offer/abstract_models.py:26-26]().
*   **`RangeProduct`**: A through-model for manual product inclusion in a range [src/oscar/apps/dashboard/ranges/views.py:18-18]().
*   **`RangeProductFileUpload`**: Tracks history of bulk UPC uploads for ranges [src/oscar/apps/dashboard/ranges/views.py:19-19]().

### Permissions
Dashboard views utilize the `dashboard_access` permission and specific model-level permissions (e.g., `view_product`, `change_conditionaloffer`). Partner users are restricted via `PartnerProductFilterMixin`, which filters querysets based on the user's linked partners [src/oscar/apps/dashboard/catalogue/views.py:66-69]().

**Sources:** [src/oscar/apps/offer/abstract_models.py:91-175](), [src/oscar/apps/dashboard/catalogue/views.py:66-83](), [src/oscar/apps/dashboard/ranges/views.py:17-19]().

---

# Page: Orders, Vouchers, and Users Dashboard

# Orders, Vouchers, and Users Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/releases/v1.4.rst](docs/source/releases/v1.4.rst)
- [src/oscar/apps/analytics/reports.py](src/oscar/apps/analytics/reports.py)
- [src/oscar/apps/basket/reports.py](src/oscar/apps/basket/reports.py)
- [src/oscar/apps/dashboard/catalogue/apps.py](src/oscar/apps/dashboard/catalogue/apps.py)
- [src/oscar/apps/dashboard/communications/apps.py](src/oscar/apps/dashboard/communications/apps.py)
- [src/oscar/apps/dashboard/offers/apps.py](src/oscar/apps/dashboard/offers/apps.py)
- [src/oscar/apps/dashboard/orders/apps.py](src/oscar/apps/dashboard/orders/apps.py)
- [src/oscar/apps/dashboard/orders/views.py](src/oscar/apps/dashboard/orders/views.py)
- [src/oscar/apps/dashboard/pages/apps.py](src/oscar/apps/dashboard/pages/apps.py)
- [src/oscar/apps/dashboard/pages/forms.py](src/oscar/apps/dashboard/pages/forms.py)
- [src/oscar/apps/dashboard/pages/views.py](src/oscar/apps/dashboard/pages/views.py)
- [src/oscar/apps/dashboard/partners/apps.py](src/oscar/apps/dashboard/partners/apps.py)
- [src/oscar/apps/dashboard/ranges/apps.py](src/oscar/apps/dashboard/ranges/apps.py)
- [src/oscar/apps/dashboard/reports/apps.py](src/oscar/apps/dashboard/reports/apps.py)
- [src/oscar/apps/dashboard/reports/reports.py](src/oscar/apps/dashboard/reports/reports.py)
- [src/oscar/apps/dashboard/reports/views.py](src/oscar/apps/dashboard/reports/views.py)
- [src/oscar/apps/dashboard/reviews/apps.py](src/oscar/apps/dashboard/reviews/apps.py)
- [src/oscar/apps/dashboard/reviews/views.py](src/oscar/apps/dashboard/reviews/views.py)
- [src/oscar/apps/dashboard/shipping/apps.py](src/oscar/apps/dashboard/shipping/apps.py)
- [src/oscar/apps/dashboard/users/apps.py](src/oscar/apps/dashboard/users/apps.py)
- [src/oscar/apps/dashboard/users/views.py](src/oscar/apps/dashboard/users/views.py)
- [src/oscar/apps/dashboard/vouchers/apps.py](src/oscar/apps/dashboard/vouchers/apps.py)
- [src/oscar/apps/dashboard/vouchers/views.py](src/oscar/apps/dashboard/vouchers/views.py)
- [src/oscar/apps/offer/reports.py](src/oscar/apps/offer/reports.py)
- [src/oscar/apps/order/reports.py](src/oscar/apps/order/reports.py)
- [src/oscar/apps/voucher/reports.py](src/oscar/apps/voucher/reports.py)
- [src/oscar/templates/oscar/dashboard/reports/partials/offer_report.html](src/oscar/templates/oscar/dashboard/reports/partials/offer_report.html)
- [src/oscar/test/factories/address.py](src/oscar/test/factories/address.py)
- [src/oscar/test/factories/basket.py](src/oscar/test/factories/basket.py)
- [src/oscar/test/factories/catalogue.py](src/oscar/test/factories/catalogue.py)
- [src/oscar/test/factories/contrib.py](src/oscar/test/factories/contrib.py)
- [src/oscar/test/factories/customer.py](src/oscar/test/factories/customer.py)
- [src/oscar/test/factories/offer.py](src/oscar/test/factories/offer.py)
- [src/oscar/test/factories/order.py](src/oscar/test/factories/order.py)
- [src/oscar/test/factories/partner.py](src/oscar/test/factories/partner.py)
- [src/oscar/test/factories/payment.py](src/oscar/test/factories/payment.py)
- [src/oscar/test/factories/voucher.py](src/oscar/test/factories/voucher.py)
- [tests/functional/dashboard/test_communication.py](tests/functional/dashboard/test_communication.py)
- [tests/functional/dashboard/test_page.py](tests/functional/dashboard/test_page.py)
- [tests/functional/dashboard/test_partner.py](tests/functional/dashboard/test_partner.py)
- [tests/functional/dashboard/test_product.py](tests/functional/dashboard/test_product.py)
- [tests/functional/dashboard/test_reports.py](tests/functional/dashboard/test_reports.py)
- [tests/functional/dashboard/test_review.py](tests/functional/dashboard/test_review.py)
- [tests/functional/dashboard/test_shipping.py](tests/functional/dashboard/test_shipping.py)
- [tests/functional/dashboard/test_user.py](tests/functional/dashboard/test_user.py)
- [tests/functional/dashboard/test_voucher.py](tests/functional/dashboard/test_voucher.py)
- [tests/integration/basket/test_report.py](tests/integration/basket/test_report.py)
- [tests/integration/dashboard/test_reviews.py](tests/integration/dashboard/test_reviews.py)
- [tests/integration/dashboard/test_voucher_views.py](tests/integration/dashboard/test_voucher_views.py)
- [tests/unit/offer/__init__.py](tests/unit/offer/__init__.py)
- [tests/unit/offer/test_reports.py](tests/unit/offer/test_reports.py)

</details>



This section details the administrative dashboard components responsible for managing the post-purchase lifecycle, promotional vouchers, and customer relationships. These modules provide staff and partners with tools for order fulfillment, customer support, and performance reporting.

## Order Management

The order dashboard provides a comprehensive interface for tracking and managing customer orders. It supports multi-user permissions, allowing staff to see all orders while restricting partners to orders containing their products [[src/oscar/apps/dashboard/orders/views.py:41-59]]().

### Order List and Search
The `OrderListView` serves as the primary entry point, implementing `BulkEditMixin` for batch operations like status updates and CSV exports [[src/oscar/apps/dashboard/orders/views.py:113-134]]().

*   **Search Filters**: Supports filtering by order number, customer name, email, status, and date range [[src/oscar/apps/dashboard/orders/views.py:171-210]]().
*   **Permission Logic**: The `queryset_orders_for_user` function ensures that non-staff users (partners) only see orders linked to their specific `Partner` records [[src/oscar/apps/dashboard/orders/views.py:41-59]]().

### Order Detail and Fulfillment
The `OrderDetailView` provides a granular view of an order, including lines, payment sources, and shipping addresses.

*   **Status Updates**: Staff can trigger status changes for the entire order or individual lines via the `OrderStatusForm` [[src/oscar/apps/dashboard/orders/views.py:38-38]]().
*   **Address Editing**: Shipping addresses can be modified post-purchase using `ShippingAddressUpdateView` [[src/oscar/apps/dashboard/orders/views.py:37-37]]().
*   **Order Notes**: Internal notes can be attached to orders for audit trails using `OrderNoteForm` [[src/oscar/apps/dashboard/orders/views.py:36-36]]().

### Order Statistics
The `OrderStatsView` aggregates order data to provide high-level metrics, including total revenue, total orders, and status breakdowns [[src/oscar/apps/dashboard/orders/views.py:97-110]]().

**Sources**: [[src/oscar/apps/dashboard/orders/views.py:41-210]]()

## Voucher Management

The voucher dashboard manages promotional codes that customers apply to baskets. Oscar distinguishes between individual `Voucher` objects and `VoucherSet` objects for bulk generation.

### Vouchers and Voucher Sets
*   **VoucherListView**: Displays vouchers with metrics such as `num_basket_additions` and `num_orders` [[src/oscar/apps/dashboard/vouchers/views.py:28-44]]().
*   **VoucherSetView**: Handles the creation of sets of vouchers (e.g., 1000 unique codes for a campaign). Vouchers belonging to a set cannot be edited individually; they must be managed through the `VoucherSetUpdateView` [[src/oscar/apps/dashboard/vouchers/views.py:156-162]]().

### Voucher Workflow
| Action | Class | Description |
| :--- | :--- | :--- |
| Create | `VoucherCreateView` | Defines code, date range, and associated `ConditionalOffer` [[src/oscar/apps/dashboard/vouchers/views.py:109-129]]() |
| Update | `VoucherUpdateView` | Modifies existing voucher details [[src/oscar/apps/dashboard/vouchers/views.py:149-179]]() |
| Stats | `VoucherStatsView` | Shows all `OrderDiscount` records where the voucher was used [[src/oscar/apps/dashboard/vouchers/views.py:136-146]]() |

**Sources**: [[src/oscar/apps/dashboard/vouchers/views.py:1-179]]()

## User and Customer Management

The users dashboard manages the `User` model and related customer data like product alerts.

### User Index and Search
The `IndexView` uses `django-tables2` to render a searchable list of users [[src/oscar/apps/dashboard/users/views.py:27-38]]().
*   **Bulk Actions**: Supports activating or deactivating multiple users simultaneously [[src/oscar/apps/dashboard/users/views.py:114-126]]().
*   **Search**: Filters by email and name (supporting multi-part name searches) [[src/oscar/apps/dashboard/users/views.py:85-101]]().

### Customer Details and Support
*   **UserDetailView**: Displays a customer's full order history and profile details [[src/oscar/apps/dashboard/users/views.py:129-138]]().
*   **Password Reset**: Staff can trigger a password reset email for a user via `PasswordResetView`, which utilizes the `customer.forms.PasswordResetForm` [[src/oscar/apps/dashboard/users/views.py:141-162]]().

### Product Alerts
Management of `ProductAlert` records (e.g., "notify me when back in stock") is handled via `ProductAlertListView`, allowing staff to filter by status or customer name [[src/oscar/apps/dashboard/users/views.py:165-201]]().

**Sources**: [[src/oscar/apps/dashboard/users/views.py:27-201]](), [[tests/functional/dashboard/test_user.py:16-120]]()

## Product Reviews Dashboard

The reviews dashboard allows staff to moderate customer-submitted content.

*   **Moderation**: The `ReviewListView` supports bulk status updates (e.g., "Approved", "Rejected") using `update_selected_review_status` [[src/oscar/apps/dashboard/reviews/views.py:22-34, 154-164]]().
*   **Filtering**: Reviews can be filtered by status, keyword (title/body), customer name, and date range [[src/oscar/apps/dashboard/reviews/views.py:92-145]]().

**Sources**: [[src/oscar/apps/dashboard/reviews/views.py:22-164]]()

## Reports System

The reports dashboard is a framework for generating CSV and HTML data exports. It uses a generator-formatter pattern.

### Architecture
1.  **ReportGenerator**: Responsible for fetching the `QuerySet` and applying date filters [[src/oscar/apps/dashboard/reports/reports.py:11-51]]().
2.  **ReportFormatter**: Handles the presentation of the data (CSV or HTML) [[src/oscar/apps/dashboard/reports/reports.py:95-130]]().

### Example: Offer Performance Report
The `OfferReportGenerator` calculates the total discount provided by each `ConditionalOffer` by aggregating `OrderDiscount` records [[src/oscar/apps/offer/reports.py:32-66]]().

**Data Flow: Dashboard Report Generation**

```mermaid
graph TD
    subgraph "Request Space"
        R["Dashboard Report View"]
    end

    subgraph "Code Entity Space"
        RG["ReportGenerator"]
        RF_CSV["ReportCSVFormatter"]
        RF_HTML["ReportHTMLFormatter"]
        UCV["UnicodeCSVWriter"]
    end

    subgraph "Data Space"
        DB[("Database (OrderDiscount, etc.)")]
    end

    R -->|"init(start_date, end_date)"| RG
    RG -->|"get_queryset()"| DB
    RG -->|"filter_with_date_range()"| RG
    RG -->|"generate()"| RF_CSV
    RG -->|"generate()"| RF_HTML
    RF_CSV -->|"get_csv_writer()"| UCV
    UCV -->|"writerow()"| R
```

**Sources**: [[src/oscar/apps/dashboard/reports/reports.py:11-130]](), [[src/oscar/apps/offer/reports.py:14-66]]()

## Dashboard Entity Mapping

This diagram bridges the functional dashboard names to their underlying implementation classes.

**Code Entity Mapping: Dashboard Components**

```mermaid
graph LR
    subgraph "Natural Language Space"
        O_MGMT["Order Management"]
        V_MGMT["Voucher Management"]
        U_MGMT["User Management"]
        R_MGMT["Review Moderation"]
    end

    subgraph "Code Entity Space"
        O_MGMT --- OLV["OrderListView"]
        O_MGMT --- ODV["OrderDetailView"]
        V_MGMT --- VLV["VoucherListView"]
        V_MGMT --- VSV["VoucherSetView"]
        U_MGMT --- UIV["IndexView (Users)"]
        U_MGMT --- PALV["ProductAlertListView"]
        R_MGMT --- RLV["ReviewListView"]
    end

    subgraph "File Path"
        OLV -.-> F1["dashboard/orders/views.py"]
        VLV -.-> F2["dashboard/vouchers/views.py"]
        UIV -.-> F3["dashboard/users/views.py"]
        RLV -.-> F4["dashboard/reviews/views.py"]
    end
```

**Sources**: [[src/oscar/apps/dashboard/orders/views.py:113]](), [[src/oscar/apps/dashboard/vouchers/views.py:28]](), [[src/oscar/apps/dashboard/users/views.py:27]](), [[src/oscar/apps/dashboard/reviews/views.py:22]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.rst](CHANGELOG.rst)
- [README.rst](README.rst)
- [docs/source/howto/how_to_set_up_order_processing.rst](docs/source/howto/how_to_set_up_order_processing.rst)
- [docs/source/ref/apps/dashboard.rst](docs/source/ref/apps/dashboard.rst)
- [docs/source/ref/glossary.rst](docs/source/ref/glossary.rst)
- [docs/source/ref/settings.rst](docs/source/ref/settings.rst)
- [docs/source/ref/signals.rst](docs/source/ref/signals.rst)
- [docs/source/releases/v0.1.x.rst](docs/source/releases/v0.1.x.rst)
- [docs/source/releases/v0.2.x.rst](docs/source/releases/v0.2.x.rst)
- [docs/source/releases/v0.3.x.rst](docs/source/releases/v0.3.x.rst)
- [docs/source/releases/v0.4.x.rst](docs/source/releases/v0.4.x.rst)
- [docs/source/releases/v0.6.rst](docs/source/releases/v0.6.rst)
- [docs/source/releases/v0.7.rst](docs/source/releases/v0.7.rst)
- [docs/source/topics/modelling_your_catalogue.rst](docs/source/topics/modelling_your_catalogue.rst)
- [docs/source/topics/prices_and_availability.rst](docs/source/topics/prices_and_availability.rst)
- [src/oscar/apps/basket/abstract_models.py](src/oscar/apps/basket/abstract_models.py)
- [src/oscar/apps/basket/utils.py](src/oscar/apps/basket/utils.py)
- [src/oscar/apps/catalogue/abstract_models.py](src/oscar/apps/catalogue/abstract_models.py)
- [src/oscar/apps/catalogue/managers.py](src/oscar/apps/catalogue/managers.py)
- [src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py](src/oscar/apps/catalogue/migrations/0012_auto_20170609_1902.py)
- [src/oscar/apps/catalogue/product_attributes.py](src/oscar/apps/catalogue/product_attributes.py)
- [src/oscar/apps/dashboard/partners/views.py](src/oscar/apps/dashboard/partners/views.py)
- [src/oscar/apps/dashboard/ranges/forms.py](src/oscar/apps/dashboard/ranges/forms.py)
- [src/oscar/apps/dashboard/ranges/views.py](src/oscar/apps/dashboard/ranges/views.py)
- [src/oscar/apps/offer/abstract_models.py](src/oscar/apps/offer/abstract_models.py)
- [src/oscar/apps/offer/conditions.py](src/oscar/apps/offer/conditions.py)
- [src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py](src/oscar/apps/offer/migrations/0010_conditionaloffer_combinations.py)
- [src/oscar/apps/offer/migrations/0013_range_excluded_categories.py](src/oscar/apps/offer/migrations/0013_range_excluded_categories.py)
- [src/oscar/apps/offer/queryset.py](src/oscar/apps/offer/queryset.py)
- [src/oscar/apps/order/abstract_models.py](src/oscar/apps/order/abstract_models.py)
- [src/oscar/apps/order/migrations/0015_orderlinediscount.py](src/oscar/apps/order/migrations/0015_orderlinediscount.py)
- [src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py](src/oscar/apps/order/migrations/0018_alter_line_num_allocated.py)
- [src/oscar/apps/order/models.py](src/oscar/apps/order/models.py)
- [src/oscar/apps/partner/abstract_models.py](src/oscar/apps/partner/abstract_models.py)
- [src/oscar/apps/shipping/abstract_models.py](src/oscar/apps/shipping/abstract_models.py)
- [src/oscar/core/exceptions.py](src/oscar/core/exceptions.py)
- [src/oscar/defaults.py](src/oscar/defaults.py)
- [src/oscar/templates/oscar/catalogue/detail.html](src/oscar/templates/oscar/catalogue/detail.html)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/functional/dashboard/test_range.py](tests/functional/dashboard/test_range.py)
- [tests/integration/basket/test_models.py](tests/integration/basket/test_models.py)
- [tests/integration/basket/test_utils.py](tests/integration/basket/test_utils.py)
- [tests/integration/catalogue/test_attributes.py](tests/integration/catalogue/test_attributes.py)
- [tests/integration/catalogue/test_product.py](tests/integration/catalogue/test_product.py)
- [tests/integration/offer/test_condition.py](tests/integration/offer/test_condition.py)
- [tests/integration/offer/test_range.py](tests/integration/offer/test_range.py)
- [tests/integration/offer/test_upsell_messages.py](tests/integration/offer/test_upsell_messages.py)
- [tests/integration/order/test_models.py](tests/integration/order/test_models.py)
- [tests/integration/partner/test_models.py](tests/integration/partner/test_models.py)
- [tests/unit/catalogue/test_managers.py](tests/unit/catalogue/test_managers.py)
- [tests/unit/catalogue/test_product_attributes.py](tests/unit/catalogue/test_product_attributes.py)
- [tests/unit/fixtures/productattributes.json](tests/unit/fixtures/productattributes.json)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the Django Oscar codebase. It serves as a reference for engineers to map business logic to specific code entities.

---

## Core Framework Concepts

### Dynamic Class Loading
The mechanism Oscar uses to allow overriding core classes without forking the entire app. It relies on the `get_class` and `get_classes` functions to fetch the correct implementation at runtime based on the `OSCAR_DYNAMIC_CLASS_LOADER` setting.

*   **Implementation:** [src/oscar/core/loading.py]()
*   **Setting:** `OSCAR_DYNAMIC_CLASS_LOADER` [src/oscar/defaults.py:9-9]()
*   **Usage:** `get_class("offer.applicator", "Applicator")` [src/oscar/apps/basket/utils.py:9-9]()

### Abstract Models
Most models in Oscar are defined as `AbstractModel` classes. This allows developers to inherit from them in local apps and add fields while maintaining compatibility with Oscar's core logic.

*   **Catalogue Example:** `AbstractProduct` [src/oscar/apps/catalogue/abstract_models.py:382-382]()
*   **Order Example:** `AbstractOrder` [src/oscar/apps/order/abstract_models.py:29-29]()

---

## Catalogue Domain

### Product Class
A template for products that defines whether they require shipping, track stock, and what attributes they possess. Every product must belong to exactly one Product Class.

*   **Class:** `AbstractProductClass` [src/oscar/apps/catalogue/abstract_models.py:82-82]()
*   **Key Fields:** `requires_shipping`, `track_stock`, `options` [src/oscar/apps/catalogue/abstract_models.py:98-108]()

### Product Attribute (EAV)
Oscar uses an Entity-Attribute-Value (EAV) pattern to support flexible product data. `ProductAttribute` defines the field (e.g., "Color"), and `ProductAttributeValue` stores the specific value for a product.

*   **Container:** `ProductAttributesContainer` provides the `product.attr.weight` syntax [src/oscar/apps/catalogue/product_attributes.py:61-61]()
*   **Validation:** `attribute.validate_value(value)` [src/oscar/apps/catalogue/product_attributes.py:214-214]()
*   **Sources:** [src/oscar/apps/catalogue/abstract_models.py](), [src/oscar/apps/catalogue/product_attributes.py]()

### Category
Navigational groups for products, implemented using a Modified Preorder Tree Traversal (MPTT) via `django-treebeard`.

*   **Class:** `AbstractCategory` [src/oscar/apps/catalogue/abstract_models.py:127-127]()
*   **Path Logic:** Uses `path` and `depth` for tree operations [src/oscar/apps/catalogue/abstract_models.py:138-138]()

---

## Offer & Discount Domain

### Conditional Offer
The top-level entity representing a discount. It links a **Condition** (the "if") to a **Benefit** (the "then").

*   **Class:** `AbstractConditionalOffer` [src/oscar/apps/offer/abstract_models.py:91-91]()
*   **Types:** `SITE`, `VOUCHER`, `USER`, `SESSION` [src/oscar/apps/offer/abstract_models.py:121-121]()

### Applicator
The service class responsible for identifying which offers apply to a given basket and applying them in priority order.

*   **Class:** `Applicator` [src/oscar/apps/offer/applicator.py]() (referenced in [src/oscar/apps/basket/utils.py:9-9]())
*   **Execution:** `Applicator().apply(request.basket, request.user, request)` [src/oscar/apps/basket/utils.py:70-70]()

### Range
A set of products that an offer or voucher can apply to. Ranges can be defined by including/excluding specific products or categories.

*   **Class:** `AbstractRange` [src/oscar/apps/offer/abstract_models.py:532-532]()
*   **Logic:** `contains_product(product)` [src/oscar/apps/offer/abstract_models.py:656-656]()

---

## Fulfillment & Pricing

### Strategy
A class responsible for determining the price and availability of a product for a specific user. It acts as a "Selector" that picks a `StockRecord`.

*   **Concepts:** `PurchaseInfo`, `Pricing Policy`, `Availability Policy` [docs/source/releases/v0.6.rst:114-118]()
*   **Basket Integration:** `basket.strategy` [src/oscar/apps/basket/abstract_models.py:133-133]()

### StockRecord
The link between a product and a **Partner**. It contains the SKU, cost price, retail price, and current stock level.

*   **Class:** `AbstractStockRecord` [src/oscar/apps/partner/abstract_models.py]() (referenced in [src/oscar/apps/basket/abstract_models.py:147-147]())

---

## Order Processing

### Status Pipeline
A configurable state machine for orders and lines. It defines valid transitions (e.g., from `Pending` to `Shipped`).

*   **Order Setting:** `OSCAR_ORDER_STATUS_PIPELINE` [src/oscar/apps/order/abstract_models.py:122-122]()
*   **Line Setting:** `OSCAR_LINE_STATUS_PIPELINE` [docs/source/ref/settings.rst:206-206]()
*   **Transition Logic:** `set_status(new_status)` [src/oscar/apps/order/abstract_models.py:143-143]()

### Status Cascade
A mechanism where changing an order's status automatically triggers status changes for all lines within that order.

*   **Setting:** `OSCAR_ORDER_STATUS_CASCADE` [src/oscar/apps/order/abstract_models.py:128-128]()
*   **Logic:** [src/oscar/apps/order/abstract_models.py:168-174]()

---

## Technical Diagrams

### Natural Language to Catalogue Entities
This diagram maps common business terms to the specific classes and files that implement them in the Catalogue app.

```mermaid
graph TD
    subgraph "Natural Language"
        A["'Product Type'"]
        B["'Product Field'"]
        C["'Inventory Item'"]
        D["'Menu Group'"]
    end

    subgraph "Code Entity Space (Catalogue)"
        A --> PC["AbstractProductClass [catalogue/abstract_models.py]"]
        B --> PA["ProductAttribute [catalogue/abstract_models.py]"]
        C --> PR["AbstractProduct [catalogue/abstract_models.py]"]
        D --> CA["AbstractCategory [catalogue/abstract_models.py]"]
    end
```
**Sources:** [src/oscar/apps/catalogue/abstract_models.py:82](), [src/oscar/apps/catalogue/abstract_models.py:127](), [src/oscar/apps/catalogue/abstract_models.py:382]()

### Order Lifecycle Data Flow
The transition from a shopping basket to a fulfilled order, mapping the internal names of the processes to their code identifiers.

```mermaid
graph LR
    subgraph "Basket Phase"
        B["AbstractBasket"]
        AM["BasketMiddleware"]
    end

    subgraph "Checkout Phase"
        AP["Applicator.apply()"]
        OC["OrderCreator.place_order()"]
    end

    subgraph "Order Phase"
        ORD["AbstractOrder"]
        OSP["OSCAR_ORDER_STATUS_PIPELINE"]
        EVT["EventHandler"]
    end

    B --> AM
    AM --> AP
    AP --> OC
    OC --> ORD
    ORD --> OSP
    OSP --> EVT
```
**Sources:** [src/oscar/apps/basket/abstract_models.py:33](), [src/oscar/apps/basket/utils.py:70](), [src/oscar/apps/order/abstract_models.py:29](), [src/oscar/apps/order/abstract_models.py:122]()

---

## Key Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **UPC** | Universal Product Code; a unique identifier for products. | `Product.upc` [src/oscar/apps/catalogue/abstract_models.py:410-410]() |
| **SKU** | Stock Keeping Unit; the partner's unique identifier for an item. | `StockRecord.partner_sku` [src/oscar/apps/partner/abstract_models.py]() |
| **EAV** | Entity-Attribute-Value; the pattern used for dynamic attributes. | `ProductAttributesContainer` [src/oscar/apps/catalogue/product_attributes.py:61-61]() |
| **LTS** | Long Term Support; versions supported for 3 years. | `README.rst:112-112]() |
| **Sandbox** | A reference Django project included in the repo for testing. | `README.rst:118-118]() |

**Sources:** [src/oscar/apps/catalogue/abstract_models.py](), [src/oscar/apps/catalogue/product_attributes.py](), [README.rst]()