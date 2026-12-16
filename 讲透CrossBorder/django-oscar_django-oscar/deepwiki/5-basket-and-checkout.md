<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 5 Basket and Checkout · fetched 2026-11-17 -->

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

