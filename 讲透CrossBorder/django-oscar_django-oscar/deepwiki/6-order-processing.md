<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 6 Order Processing · fetched 2026-11-17 -->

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

