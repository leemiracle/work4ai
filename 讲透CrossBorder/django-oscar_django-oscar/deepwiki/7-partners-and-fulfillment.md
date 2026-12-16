<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 7 Partners and Fulfillment · fetched 2026-11-17 -->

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

