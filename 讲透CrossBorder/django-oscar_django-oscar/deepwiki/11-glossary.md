<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 11 Glossary · fetched 2026-11-17 -->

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