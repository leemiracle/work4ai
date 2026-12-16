<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 4 Checkout and Order Processing · fetched 2026-11-17 -->

# Checkout and Order Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [saleor/account/i18n.py](saleor/account/i18n.py)
- [saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py](saleor/account/migrations/0100_remove_digital_link_from_customerevent_type.py)
- [saleor/account/tests/test_account.py](saleor/account/tests/test_account.py)
- [saleor/account/validators.py](saleor/account/validators.py)
- [saleor/account/widgets.py](saleor/account/widgets.py)
- [saleor/checkout/complete_checkout.py](saleor/checkout/complete_checkout.py)
- [saleor/checkout/models.py](saleor/checkout/models.py)
- [saleor/checkout/tests/test_checkout_complete.py](saleor/checkout/tests/test_checkout_complete.py)
- [saleor/checkout/tests/test_order_from_checkout.py](saleor/checkout/tests/test_order_from_checkout.py)
- [saleor/checkout/utils.py](saleor/checkout/utils.py)
- [saleor/core/management/commands/populatedb.py](saleor/core/management/commands/populatedb.py)
- [saleor/core/tests/test_core.py](saleor/core/tests/test_core.py)
- [saleor/core/utils/__init__.py](saleor/core/utils/__init__.py)
- [saleor/core/utils/random_data.py](saleor/core/utils/random_data.py)
- [saleor/graphql/account/i18n.py](saleor/graphql/account/i18n.py)
- [saleor/graphql/account/tests/mutations/staff/test_address_create.py](saleor/graphql/account/tests/mutations/staff/test_address_create.py)
- [saleor/graphql/account/tests/test_i18n.py](saleor/graphql/account/tests/test_i18n.py)
- [saleor/graphql/checkout/mutations/checkout_complete.py](saleor/graphql/checkout/mutations/checkout_complete.py)
- [saleor/graphql/checkout/mutations/order_create_from_checkout.py](saleor/graphql/checkout/mutations/order_create_from_checkout.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_payment.py)
- [saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py](saleor/graphql/checkout/tests/mutations/test_checkout_complete_with_transactions.py)
- [saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py](saleor/graphql/checkout/tests/mutations/test_order_create_from_checkout.py)
- [saleor/graphql/order/tests/queries/test_order.py](saleor/graphql/order/tests/queries/test_order.py)
- [saleor/graphql/order/tests/queries/test_order_line.py](saleor/graphql/order/tests/queries/test_order_line.py)
- [saleor/graphql/product/enums.py](saleor/graphql/product/enums.py)
- [saleor/graphql/product/tests/queries/test_product_types_query.py](saleor/graphql/product/tests/queries/test_product_types_query.py)
- [saleor/graphql/product/tests/test_product_pagination.py](saleor/graphql/product/tests/test_product_pagination.py)
- [saleor/order/actions.py](saleor/order/actions.py)
- [saleor/order/models.py](saleor/order/models.py)
- [saleor/order/tests/test_order.py](saleor/order/tests/test_order.py)
- [saleor/order/tests/test_order_actions.py](saleor/order/tests/test_order_actions.py)
- [saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py](saleor/order/tests/test_order_actions_create_fulfillments_for_returned_products.py)
- [saleor/order/tests/test_order_actions_refund_products.py](saleor/order/tests/test_order_actions_refund_products.py)
- [saleor/order/tests/test_order_utils.py](saleor/order/tests/test_order_utils.py)
- [saleor/order/utils.py](saleor/order/utils.py)
- [saleor/product/migrations/0206_drop_digitalcontent_tables.py](saleor/product/migrations/0206_drop_digitalcontent_tables.py)
- [saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py](saleor/site/migrations/0044_sitesettings_preserve_all_address_fields.py)
- [saleor/static/populatedb_data.json](saleor/static/populatedb_data.json)

</details>



This document covers the complete checkout and order processing workflow in Saleor, from cart management through order creation and fulfillment. It describes the core business logic for converting shopping cart data into completed orders, including payment processing, inventory allocation, and order lifecycle management.

For details on specific stages, see the child pages:
- [Checkout Process](#4.1) — Shopping cart management, validation, and price calculations.
- [Checkout Completion and Order Creation](#4.2) — Converting checkouts into orders and payment processing.
- [Order Management](#4.3) — Post-order processing, fulfillment, and refunds.

## Overview

The checkout and order processing system handles the critical transition from temporary `Checkout` data to permanent `Order` records. The system ensures data consistency across inventory, payments, and tax systems while managing complex state transitions.

The workflow begins with a `Checkout` object [saleor/checkout/models.py:110-111](), which acts as a temporary container for items, addresses, and shipping methods. Upon completion, this is transformed into an `Order` [saleor/order/models.py:109-111]() and its associated `OrderLine` items [saleor/order/models.py:534-536]().

## Core Workflow and Architecture

```mermaid
graph TB
    subgraph "Checkout Stage"
        C["Checkout Model"]
        CV["Validation & Calculations"]
    end
    
    subgraph "Completion Pipeline"
        CC["complete_checkout()"]
        OP["Order Preparation"]
        SA["Stock Allocation"]
        PY["Payment Processing"]
    end
    
    subgraph "Order Stage"
        O["Order Model"]
        FL["Fulfillment"]
        RF["Refunds/Returns"]
    end
    
    C --> CV
    CV --> CC
    CC --> OP
    OP --> SA
    OP --> PY
    SA --> O
    PY --> O
    O --> FL
    FL --> RF
```

Sources: [saleor/checkout/complete_checkout.py:1204-1205](), [saleor/order/models.py:109-111](), [saleor/checkout/models.py:110-111]()

## Checkout Processing

The checkout process manages the pre-purchase state, including cart contents, shipping/billing addresses, and delivery method selection. Saleor performs real-time price calculations and tax applications during this phase.

- **Validation**: Ensures all required data (email, addresses, shipping method) is present and valid before allowing completion.
- **Price Calculation**: Handles complex discounting from vouchers and promotions.
- **Inventory**: Manages stock reservations to prevent overselling during the checkout window.

For details, see [Checkout Process](#4.1).

Sources: [saleor/checkout/utils.py:1-50](), [saleor/checkout/complete_checkout.py:78-83]()

## Checkout Completion and Order Creation

This stage is the "bridge" where the system converts a `Checkout` into a permanent `Order`. This is primarily handled by the `complete_checkout` pipeline [saleor/checkout/complete_checkout.py:1204-1205]().

### System Entity Mapping

```mermaid
graph LR
    subgraph "Checkout Entities"
        CK["Checkout"]
        CL["CheckoutLine"]
        CD["CheckoutDiscount"]
    end

    subgraph "Order Entities"
        ORD["Order"]
        OL["OrderLine"]
        OD["OrderDiscount"]
    end

    subgraph "Process Entities"
        POC["complete_checkout()"]
        COFC["create_order_from_checkout()"]
    end

    CK -- "Transformed by" --> POC
    POC --> ORD
    CL -- "Converted to" --> OL
    CD -- "Persisted as" --> OD
    POC --> COFC
```

Sources: [saleor/checkout/complete_checkout.py:756-760](), [saleor/order/models.py:109-111](), [saleor/checkout/models.py:110-111]()

Key operations during this phase:
- **Payment Processing**: Validating existing `Payment` [saleor/payment/models.py:1-20]() or `TransactionItem` [saleor/payment/models.py:1-20]() records.
- **Stock Allocation**: Moving items from "available" to "allocated" using `allocate_stocks` [saleor/checkout/complete_checkout.py:666-667]().
- **Voucher Usage**: Incrementing usage counts for promo codes [saleor/checkout/complete_checkout.py:150-152]().

For details, see [Checkout Completion and Order Creation](#4.2).

## Order Management

Once an order is created, it enters the post-purchase lifecycle. This phase is governed by the `OrderStatus` [saleor/order/__init__.py:1-50]() state machine.

- **Fulfillment**: Managing the physical shipping of goods via `Fulfillment` and `FulfillmentLine` models [saleor/order/models.py:1062-1065]().
- **Payment Lifecycle**: Handling captures, refunds, and voiding of transactions.
- **Returns and Refunds**: Managing `OrderGrantedRefund` [saleor/order/models.py:1455-1457]() and product returns.

### Order State Transitions

```mermaid
stateDiagram-v2
    [*] --> Unconfirmed: Order Created
    Unconfirmed --> Unfulfilled: Payment Authorized/Charged
    Unfulfilled --> PartiallyFulfilled: First Fulfillment Created
    PartiallyFulfilled --> Fulfilled: All Items Shipped
    Unfulfilled --> Canceled: Order Voided
    Fulfilled --> Returned: Items Sent Back
    Fulfilled --> [*]
```

For details, see [Order Management](#4.3).

Sources: [saleor/order/models.py:117-119](), [saleor/order/utils.py:159-165](), [saleor/order/actions.py:41-47]()

## Data Consistency and Performance

Saleor uses several strategies to ensure order integrity:
- **Atomic Transactions**: The entire completion process is wrapped in `traced_atomic_transaction` [saleor/checkout/complete_checkout.py:137-138]() to prevent partial order creation.
- **Concurrency Control**: Voucher usage is protected by database-level locks [saleor/checkout/complete_checkout.py:147-152]() to prevent over-redemption.
- **Bulk Operations**: Order lines and discounts are created using bulk database operations [saleor/checkout/complete_checkout.py:819-820]() to optimize performance for large carts.

Sources: [saleor/checkout/complete_checkout.py:137-153](), [saleor/checkout/complete_checkout.py:819-820]()

---

